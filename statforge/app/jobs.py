import json
import os
import subprocess
import sys
import time

from . import store as s
from .analytics import Analysis, calculate, clean


def execute(key):
    r = s.sql("select * from runs where id=:k", k=key)[0]
    q = Analysis.model_validate_json(r["params"])
    f = s.frame(s.resolve(q))
    s.sql("update runs set progress=50 where id=:k", k=key)
    result = clean(calculate(f, q))
    return json.dumps(result, allow_nan=False)


def work(stop):
    while not stop.wait(0.25):
        rows = s.sql("select * from runs where status='queued' order by rowid limit 1")
        if not rows:
            continue
        r = rows[0]
        key = r["id"]
        if not s.sql(
            "update runs set status='running',progress=10,attempts=attempts+1 where id=:k and status='queued'",
            k=key,
        ):
            continue
        start = time.monotonic()
        error = None
        result = None
        status = "failed"
        try:
            user = s.sql("select name,role from accounts where name=:u", u=r["actor"])[
                0
            ]
            if not s.allowed(user, r["dataset"]):
                raise ValueError("Access revoked")
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "app.jobs",
                    key,
                    str(s.HOME),
                    str(s.data.SOURCE),
                ],
                cwd=s.data.ROOT,
                capture_output=True,
                timeout=int(os.getenv("JOB_TIMEOUT", "120")),
            )
            if proc.returncode == 0:
                result = proc.stdout.decode()
                json.loads(result)
                status = "completed"
            elif proc.returncode == 2:
                error = proc.stdout.decode()[:400]
            elif proc.returncode == 3:
                raise OSError()
            else:
                error = "Computation failed"
        except subprocess.TimeoutExpired:
            error = "Timeout"
        except OSError:
            error = "Temporary I/O failure"
            if r["attempts"] < 1:
                status = "queued"
        except ValueError as exc:
            error = str(exc)
        s.sql(
            "update runs set status=:st,progress=:p,duration=:elapsed,result=:res,error=:err where id=:k",
            st=status,
            p=0 if status == "queued" else 100,
            elapsed=time.monotonic() - start,
            res=result,
            err=error,
            k=key,
        )
        s.audit(r["actor"], "analysis", key, status)


if __name__ == "__main__":
    from pathlib import Path

    from sqlalchemy.exc import OperationalError

    s.HOME = Path(sys.argv[2])
    s.data.SOURCE = Path(sys.argv[3])
    s.engine = s.create_engine("sqlite:///" + (s.HOME / "state.sqlite").as_posix())
    try:
        print(execute(sys.argv[1]))
    except (OSError, OperationalError):
        sys.exit(3)
    except (ValueError, TypeError, KeyError) as exc:
        print(str(exc).encode("ascii", "replace").decode())
        sys.exit(2)
