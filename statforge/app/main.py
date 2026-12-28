import os
import threading
import time
from contextlib import asynccontextmanager, closing
from typing import Literal

import jwt
from argon2.exceptions import VerificationError
from fastapi import Depends, FastAPI, Form, HTTPException, Response, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from pydantic import BaseModel, Field

from . import data, jobs, reporting
from . import store as s
from .analytics import Analysis


@asynccontextmanager
async def lifespan(app):
    global secret
    secret = os.getenv("JWT_SECRET", "")
    if len(secret) < 32:
        raise RuntimeError("Set JWT_SECRET with at least 32 random characters")
    s.setup()
    stop = threading.Event()
    worker = threading.Thread(target=jobs.work, args=(stop,), daemon=True)
    worker.start()
    yield
    stop.set()
    worker.join()
    s.engine.dispose()


app = FastAPI(title="StatForge", lifespan=lifespan)


@app.exception_handler(Exception)
@app.exception_handler(RequestValidationError)
@app.exception_handler(ValueError)
@app.exception_handler(HTTPException)
async def failure(request, exc):
    code = (
        exc.status_code
        if isinstance(exc, HTTPException)
        else 422
        if isinstance(exc, (ValueError, RequestValidationError))
        else 500
    )
    message = (
        exc.detail
        if isinstance(exc, HTTPException)
        else "Invalid request"
        if isinstance(exc, RequestValidationError)
        else str(exc)
        if code == 422
        else "Internal service error"
    )
    return JSONResponse(
        {"status": "failed", "error": {"code": code, "message": message}},
        status_code=code,
    )


class Login(BaseModel):
    name: str = Field(pattern="^[a-zA-Z0-9_.-]{1,50}$")
    password: str = Field(max_length=256)


class Account(Login):
    role: Literal["Administrator", "Scientist", "Analyst", "Viewer"]


class Grant(BaseModel):
    name: str
    dataset: str
    allowed: bool


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    with closing(data.source()) as db:
        data.tables(db)
    s.sql("select 1")
    return health()


@app.post("/login")
def login(body: Login):
    rows = s.sql("select * from accounts where name=:n", n=body.name)
    try:
        if rows and s.hasher.verify(rows[0]["hash"], body.password):
            s.audit(body.name, "login")
            return dict(
                token=jwt.encode(
                    dict(sub=body.name, exp=int(time.time()) + 3600),
                    secret,
                    algorithm="HS256",
                ),
                role=rows[0]["role"],
            )
    except VerificationError:
        pass
    s.audit(body.name if rows else "unknown", "login", "", "denied")
    raise HTTPException(401, "Invalid credentials")


def current(token=Depends(HTTPBearer(auto_error=False))):
    if token:
        try:
            name = jwt.decode(
                token.credentials,
                secret,
                algorithms=["HS256"],
                options={"require": ["exp", "sub"]},
            )["sub"]
            return s.sql("select name,role from accounts where name=:n", n=name)[0]
        except (jwt.InvalidTokenError, IndexError):
            pass
    s.audit("unknown", "authentication", "", "denied")
    raise HTTPException(401, "Sign in again")


def guard(u, d="", roles=None):
    if (roles and u["role"] not in roles) or (d and not s.allowed(u, d)):
        s.audit(u["name"], "authorization", d, "denied")
        raise HTTPException(403, "Access denied")


def admin(u=Depends(current)):
    guard(u, roles=["Administrator"])
    return u


@app.get("/admin")
def administration(u=Depends(admin)):
    s.audit(u["name"], "admin.read")
    return dict(
        users=s.sql("select name,role from accounts"),
        permissions=s.sql("select * from permissions"),
        audit=s.sql("select * from audit order by rowid desc limit 250"),
    )


@app.post("/users")
def create(body: Account, u=Depends(admin)):
    if len(body.password) < 12:
        raise ValueError("Minimum 12 characters")
    if not s.sql(
        "insert or ignore into accounts values (:n,:h,:r)",
        n=body.name,
        h=s.hasher.hash(body.password),
        r=body.role,
    ):
        raise ValueError("Username taken")
    s.audit(u["name"], "user.create", body.name)
    return health()


@app.post("/permissions")
def grant(body: Grant, u=Depends(admin)):
    if not s.versions(body.dataset) or not s.sql(
        "select name from accounts where name=:n and role!='Administrator'", n=body.name
    ):
        raise ValueError("Select existing dataset and non-admin user")
    s.sql(
        "insert or replace into permissions values (:name,:dataset,:allowed)",
        **body.model_dump(),
    )
    s.audit(
        u["name"], "grant" if body.allowed else "revoke", body.name + "/" + body.dataset
    )
    return health()


@app.get("/datasets")
def catalog(search: str = "", u=Depends(current)):
    return [
        v
        for v in s.sql(
            "select * from versions where rowid in (select max(rowid) from versions group by dataset) order by dataset"
        )
        if search.lower() in v["dataset"].lower() and s.allowed(u, v["dataset"])
    ]


@app.get("/datasets/{dataset}")
def schema(dataset: str, version: str = "", u=Depends(current)):
    guard(u, dataset)
    v = s.resolve(data.Query(dataset=dataset, version=version))
    f = s.frame(v)
    return dict(
        metadata=v,
        versions=s.versions(dataset),
        columns=[
            dict(name=k, type=str(f[k].dtype), missing=int(f[k].isna().sum()))
            for k in f
        ],
    )


@app.post("/upload")
def upload(
    file: UploadFile,
    dataset: str = Form(pattern="^[a-zA-Z0-9_-]{1,64}$"),
    u=Depends(current),
):
    guard(u, roles=["Administrator", "Scientist"])
    d = "upload_" + dataset
    versions = s.versions(d)
    if versions:
        guard(u, d)
        if versions[0]["owner"] != u["name"]:
            guard(u, roles=["Administrator"])
    return s.save(
        file.file.read(data.LIMIT + 1),
        data.Path(file.filename or "").name,
        u["name"],
        d,
    )


@app.post("/query")
def query(q: data.Query, u=Depends(current)):
    guard(u, q.dataset)
    v = s.resolve(q)
    return dict(
        status="completed",
        source=v,
        params=q.model_dump(),
        result=data.preview(s.frame(v), q),
        warnings=[],
    )


@app.post("/runs", status_code=202)
def submit(q: Analysis, u=Depends(current)):
    guard(u, q.dataset, ["Administrator", "Scientist", "Analyst"])
    s.resolve(q)
    key = s.uid()
    s.sql(
        "insert into runs values (:id,:a,:d,:v,:p,:at,'queued',0,0,null,null,null)",
        id=key,
        a=u["name"],
        d=q.dataset,
        v=q.version,
        p=q.model_dump_json(),
        at=s.now(),
    )
    s.audit(u["name"], "queued", key)
    return detail(key, u)


@app.get("/runs")
def history(u=Depends(current)):
    permitted = {v["dataset"] for v in catalog("", u)}
    return [
        s.run_info(r)
        for r in s.sql(
            "select id,actor,dataset,version,params,created,status,progress,attempts,duration,error from runs order by rowid desc"
        )
        if r["dataset"] in permitted
        and (u["role"] == "Administrator" or r["actor"] == u["name"])
    ][:250]


@app.get("/runs/{key}")
def detail(key: str, u=Depends(current)):
    rows = s.sql("select * from runs where id=:k", k=key)
    if not rows:
        raise HTTPException(404, "Unknown execution")
    r = rows[0]
    guard(u, r["dataset"], None if r["actor"] == u["name"] else ["Administrator"])
    return dict(
        **s.run_info(r),
        source=s.resolve(data.Query(dataset=r["dataset"], version=r["version"])),
    )


@app.post("/runs/{key}/rerun")
def rerun(key: str, u=Depends(current)):
    return submit(Analysis(**detail(key, u)["params"]), u)


@app.post("/runs/{key}/cancel")
def cancel(key: str, u=Depends(current)):
    detail(key, u)
    if not s.sql(
        "update runs set status='cancelled' where id=:k and status='queued'", k=key
    ):
        raise HTTPException(409, "Only queued jobs can be cancelled")
    s.audit(u["name"], "cancel", key)
    return detail(key, u)


@app.get("/reports")
def reports(u=Depends(current)):
    return s.sql(
        "select * from reports where actor=:a order by rowid desc limit 250",
        a=u["name"],
    )


@app.post("/reports/{key}/{fmt}")
def report(key: str, fmt: Literal["csv", "xlsx", "pdf"], u=Depends(current)):
    r = detail(key, u)
    if r["status"] != "completed":
        raise ValueError("Completed run required")
    raw = reporting.generate(r, fmt)
    rid = s.uid()
    (s.HOME / rid).write_bytes(raw)
    s.sql(
        "insert into reports values (:id,:a,:r,:f,:at)",
        id=rid,
        a=u["name"],
        r=key,
        f=fmt,
        at=s.now(),
    )
    s.audit(u["name"], "report." + fmt, rid)
    return download(rid, u)


@app.get("/reports/{rid}")
def download(rid: str, u=Depends(current)):
    rows = s.sql("select * from reports where id=:r and actor=:a", r=rid, a=u["name"])
    if not rows:
        raise HTTPException(404, "Unknown report")
    r = rows[0]
    detail(r["run"], u)
    return Response(
        (s.HOME / rid).read_bytes(),
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f'attachment; filename="StatForge-{rid}.{r["format"]}"'
        },
    )
