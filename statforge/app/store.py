import json
import logging
import os
from contextlib import closing
from datetime import UTC, datetime
from uuid import uuid4

from argon2 import PasswordHasher
from sqlalchemy import create_engine, text

from . import data

HOME = data.ROOT / "data"
hasher = PasswordHasher()


def now():
    return datetime.now(UTC).isoformat()


def uid():
    return uuid4().hex


def sql(statement, **params):
    with engine.begin() as conn:
        r = conn.execute(text(statement), params)
        return [dict(x) for x in r.mappings()] if r.returns_rows else r.rowcount


def audit(user, action, resource="", outcome="ok"):
    event = dict(
        at=now(), actor=user, action=action, resource=resource, outcome=outcome
    )
    sql("insert into audit values (:at,:actor,:action,:resource,:outcome)", **event)
    logging.getLogger("uvicorn.error").info(json.dumps(event))


def setup():
    global engine
    HOME.mkdir(exist_ok=True, parents=True)
    if (HOME / "state.sqlite").resolve() == data.SOURCE:
        raise RuntimeError("Invalid database configuration")
    engine = create_engine(
        "sqlite:///" + (HOME / "state.sqlite").as_posix(), connect_args={"timeout": 15}
    )
    for schema in [
        "accounts(name text primary key,hash text,role text)",
        "versions(dataset text,version text primary key,source text,checksum text,created text,owner text,rows integer)",
        "permissions(name text,dataset text,allowed integer,primary key(name,dataset))",
        "runs(id text primary key,actor text,dataset text,version text,params text,created text,status text,progress integer,attempts integer,duration real,result text,error text)",
        "audit(at text,actor text,action text,resource text,outcome text)",
        "reports(id text primary key,actor text,run text,format text,created text)",
    ]:
        sql("create table if not exists " + schema)
    if not sql("select name from accounts"):
        password = os.environ.get("ADMIN_PASSWORD", "")
        if len(password) < 12:
            raise RuntimeError("Set ADMIN_PASSWORD (12+ characters)")
        sql(
            "insert into accounts values ('admin',:h,'Administrator')",
            h=hasher.hash(password),
        )
        audit("admin", "bootstrap")
    sql(
        "update runs set status='failed',error='Service interrupted' where status='running'"
    )
    with closing(data.source()) as db:
        fingerprint = data.digest(data.SOURCE.read_bytes())
        for t in data.tables(db):
            count = db.execute(f'select count(*) from "{t}"').fetchone()[0]
            sql(
                "insert or ignore into versions values (:t,:v,'research',:h,:at,'system',:n)",
                t=t,
                v=t + "-" + fingerprint,
                h=fingerprint,
                at=now(),
                n=count,
            )


def allowed(user, dataset):
    if user["role"] == "Administrator":
        return True
    grant = sql(
        "select allowed from permissions where name=:name and dataset=:d",
        name=user["name"],
        d=dataset,
    )
    if grant:
        return bool(grant[0]["allowed"])
    return bool(
        sql(
            "select 1 from versions where dataset=:d and (owner=:name or (source='research' and dataset in ('experiments','campaigns','analytical_results','training_observations','prediction_history','deviations','samples')))",
            name=user["name"],
            d=dataset,
        )
    )


def versions(d):
    return sql("select * from versions where dataset=:d order by rowid desc", d=d)


def resolve(q):
    matches = [
        v for v in versions(q.dataset) if not q.version or v["version"] == q.version
    ]
    if not matches:
        raise ValueError("Unknown dataset version")
    q.version = matches[0]["version"]
    return matches[0]


def frame(v):
    if v["source"] == "research":
        if data.digest(data.SOURCE.read_bytes()) != v["checksum"]:
            raise ValueError("Source changed. Restore original externally to rerun")
        return data.research(v["dataset"])
    raw = (HOME / v["version"]).read_bytes()
    if data.digest(raw) != v["checksum"]:
        raise ValueError("Checksum mismatch")
    return data.parse(raw, v["source"])


def save(raw, name, user, d):
    f = data.parse(raw, name)
    v = uid()
    (HOME / v).write_bytes(raw)
    sql(
        "insert into versions values (:d,:v,:s,:h,:at,:u,:n)",
        d=d,
        v=v,
        s=name,
        h=data.digest(raw),
        at=now(),
        u=user,
        n=len(f),
    )
    audit(user, "upload", v)
    return versions(d)[0]


def run_info(r):
    r = dict(r)
    r["params"] = json.loads(r["params"])
    r["location"] = "/runs/" + r["id"]
    if r.get("result"):
        r["result"] = json.loads(r["result"])
    return r
