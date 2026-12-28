import hashlib
import io
import json
import os
import sqlite3
import zipfile
from pathlib import Path
from typing import Literal

import pandas as pd
from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
SOURCE = (
    ROOT / os.getenv("RESEARCH_DB", "../datasets/sql/research_demo.sqlite")
).resolve()
LIMIT = int(os.getenv("UPLOAD_MB", "8")) * 1024**2


class Condition(BaseModel):
    column: str
    op: Literal["eq", "ne", "gt", "ge", "lt", "le", "contains", "missing", "present"]
    value: str = ""
    kind: Literal["auto", "number", "date", "text"] = "auto"


class Query(BaseModel):
    model_config = ConfigDict(extra="forbid")
    dataset: str
    version: str = ""
    columns: list[str] = Field(default_factory=list, max_length=100)
    filters: list[Condition] = Field(default_factory=list, max_length=30)
    search: str = ""
    group: list[str] = []
    aggregate: Literal["mean", "sum", "min", "max", "count", "median"] = "mean"
    sort: str = ""
    descending: bool = False
    page: int = Field(1, ge=1)
    size: int = Field(50, ge=1, le=500)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def source():
    db = sqlite3.connect(SOURCE.as_uri() + "?mode=ro", uri=True)
    db.execute("pragma query_only=on")
    return db


def tables(db):
    return [
        r[0]
        for r in db.execute(
            "select name from sqlite_master where type='table' and name not like 'sqlite_%'"
        )
        if r[0].isidentifier()
    ]


def research(name):
    from contextlib import closing

    with closing(source()) as db:
        if name not in tables(db):
            raise ValueError("Unknown source")
        return pd.read_sql_query(f'SELECT * FROM "{name}"', db)


def parse(raw, name):
    if not raw or len(raw) > LIMIT:
        raise ValueError("Empty or oversized upload")
    try:
        if name.lower().endswith(".xlsx"):
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                if sum(e.file_size for e in z.infolist()) > LIMIT * 8:
                    raise ValueError()
            from openpyxl import load_workbook

            sheet = load_workbook(
                io.BytesIO(raw), read_only=True, data_only=True
            ).worksheets[0]
            if (sheet.max_column or 0) > 100 or (sheet.max_row or 0) > 50001:
                raise ValueError()
            f = pd.read_excel(io.BytesIO(raw), engine="openpyxl")
        elif name.lower().endswith(".csv") and b"\0" not in raw:
            f = pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig", nrows=50001)
        else:
            raise ValueError()
    except Exception as exc:
        raise ValueError("Expected readable UTF-8 CSV or XLSX within limits") from exc
    f.columns = f.columns.astype(str)
    if f.empty or len(f) > 50000 or len(f.columns) > 100 or not f.columns.is_unique:
        raise ValueError("Require 1–50000 rows and 1–100 distinct columns")
    return f


def records(df):
    return json.loads(
        df.to_json(orient="records", date_format="iso", double_precision=14)
    )


def select(f, q):
    keys = (
        q.columns
        + q.group
        + ([q.sort] if q.sort else [])
        + [c.column for c in q.filters]
    )
    if set(keys) - set(f) or len(set(q.columns + q.group)) != len(q.columns + q.group):
        raise ValueError("Check columns and exclude group keys from measures")
    if q.search:
        f = f[
            f.astype("string")
            .apply(
                lambda s: s.str.contains(q.search, regex=False, case=False, na=False)
            )
            .any(axis=1)
        ]
    for c in q.filters:
        s = f[c.column]
        v = c.value
        if c.op == "missing":
            mask = s.isna()
        elif c.op == "present":
            mask = s.notna()
        elif c.op == "contains":
            mask = s.astype("string").str.contains(v, regex=False, case=False, na=False)
        else:
            if c.kind == "number" or (
                c.kind == "auto" and pd.api.types.is_numeric_dtype(s)
            ):
                s, v = pd.to_numeric(s, errors="coerce"), float(v)
            elif c.kind == "date":
                s, v = (
                    pd.to_datetime(s, errors="coerce", utc=True),
                    pd.to_datetime(v, utc=True),
                )
            else:
                s = s.astype("string")
            mask = s.notna() & getattr(s, c.op)(v)
        f = f[mask]
    if q.sort:
        f = f.sort_values(q.sort, ascending=not q.descending, kind="stable")
    return f


def preview(f, q):
    f = select(f, q)
    if q.group:
        g = f.groupby(q.group, dropna=False)
        if q.columns:
            if q.aggregate != "count" and any(
                not pd.api.types.is_numeric_dtype(f[k]) for k in q.columns
            ):
                raise ValueError("Choose numeric measures")
            f = g[q.columns].agg(q.aggregate).reset_index()
        else:
            f = g.size().reset_index(name="rows")
    elif q.columns:
        f = f[q.columns]
    return dict(
        total=len(f),
        rows=records(f.iloc[(q.page - 1) * q.size : q.page * q.size]),
        columns=list(f),
    )
