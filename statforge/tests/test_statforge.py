import sqlite3, time, io
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from app import data, store
from app.main import app
from app.analytics import calculate, Analysis


@pytest.fixture
def client(tmp_path, monkeypatch):
    src = tmp_path / "fixture.sqlite"
    with sqlite3.connect(src) as db:
        db.executescript(
            "create table experiments(x real,y real,g text);insert into experiments values(1,2,'a'),(2,4,'b'),(3,6,'a');"
        )
    before = src.read_bytes()
    monkeypatch.setattr(data, "SOURCE", src)
    monkeypatch.setattr(store, "HOME", tmp_path / "state")
    monkeypatch.setenv("JWT_SECRET", "a" * 40)
    monkeypatch.setenv("ADMIN_PASSWORD", "temporary-secret")
    with TestClient(app) as c:
        assert c.get("/datasets").status_code == 401
        assert (
            c.post("/login", json={"name": "admin", "password": "bad"}).status_code
            == 401
        )
        login(c, "admin")
        yield c
    assert src.read_bytes() == before


def login(c, name):
    token = c.post(
        "/login", json={"name": name, "password": "temporary-secret"}
    ).json()["token"]
    c.headers["Authorization"] = "Bearer " + token


def test_catalog(client):
    c = client
    assert c.get("/ready").is_success
    assert c.get("/datasets").json()[0]["rows"] == 3
    assert len(c.get("/datasets/experiments").json()["columns"]) == 3
    q = dict(
        dataset="experiments",
        filters=[dict(column="x", op="ge", value="2")],
        sort="x",
        descending=True,
        page=2,
        size=1,
    )
    assert c.post("/query", json=q).json()["result"]["rows"][0]["x"] == 2
    assert (
        c.post(
            "/query", json=dict(dataset="experiments", group=["g"], columns=["x"])
        ).json()["result"]["total"]
        == 2
    )
    assert c.post("/query", json=dict(q, size=501)).status_code == 422


def test_access(client):
    c = client
    assert c.post(
        "/users", json=dict(name="view", password="temporary-secret", role="Viewer")
    ).is_success
    assert c.post(
        "/permissions", json=dict(name="view", dataset="experiments", allowed=False)
    ).is_success
    login(c, "view")
    assert c.get("/datasets").json() == []
    assert c.get("/datasets/experiments").status_code == 403
    assert (
        c.post("/runs", json=dict(dataset="experiments", method="describe")).status_code
        == 403
    )
    assert c.get("/admin").status_code == 403
    login(c, "admin")
    events = c.get("/admin").json()["audit"]
    assert any(e["outcome"] == "denied" for e in events)
    assert "temporary-secret" not in str(events)


def wait(c, url):
    for _ in range(300):
        r = c.get(url).json()
        if r["status"] not in ("running", "queued"):
            return r
        time.sleep(0.2)
    pytest.fail("worker stalled")


def test_lineage(client):
    c = client

    def upload(name, raw):
        return c.post("/upload", files={"file": (name, raw)}, data={"dataset": "demo"})

    assert upload("bad.txt", b"bad").status_code == 422
    v = upload("v.csv", b"x\n1\n3").json()
    b = io.BytesIO()
    pd.DataFrame({"x": [3, 7]}).to_excel(b, index=False)
    assert upload("v.xlsx", b.getvalue()).is_success
    assert len(c.get("/datasets/upload_demo").json()["versions"]) == 2
    r = c.post(
        "/runs",
        json=dict(
            dataset="upload_demo",
            version=v["version"],
            method="describe",
            columns=["x"],
        ),
    ).json()
    done = wait(c, r["location"])
    assert done["status"] == "completed", done
    assert done["result"]["rows"][0]["mean"] == 2
    for fmt, prefix in [("csv", b"\xef"), ("xlsx", b"PK"), ("pdf", b"%PDF")]:
        assert c.post("/reports/" + r["id"] + "/" + fmt).content.startswith(prefix)
    assert len(c.get("/reports").json()) == 3
    again = c.post(r["location"] + "/rerun").json()
    assert again["version"] == v["version"]
    assert len(c.get("/runs").json()) == 2
    assert wait(c, again["location"])["status"] == "completed"


def calc(method, frame, **kw):
    return calculate(
        frame, Analysis(dataset="fixture", method=method, columns=list(frame), **kw)
    )


def test_values():
    f = pd.DataFrame({"x": [1, 2, 3, None]})
    row = calc("describe", f)["rows"][0]
    assert row["mean"] == 2 and row["variance"] == 1 and row["iqr"] == 1
    assert calc("quality", f)["missing"] == 1
    for v in [[], ["a"], [None]]:
        with pytest.raises(ValueError):
            calc("describe", pd.DataFrame({"x": v}))
    with pytest.raises(ValueError):
        calc("normality", f[:2])
    assert (
        calc("quality", pd.DataFrame({"x": [1, 1, "bad"]}))["rows"][0][
            "invalid_numeric"
        ]
        == 1
    )


@pytest.mark.parametrize(
    "method",
    ["pearson", "spearman", "independent", "paired", "anova", "regression", "heatmap"],
)
def test_stats(method):
    f = pd.DataFrame(dict(x=[1, 2, 3, 4, 5], y=[2, 3, 5, 7, 9]))
    r = calc(method, f)
    if method == "pearson":
        assert r["statistic"] == pytest.approx(f.x.corr(f.y))
    elif method == "regression":
        assert r["r2"] == pytest.approx(f.x.corr(f.y) ** 2)
    elif method == "heatmap":
        assert r["matrix"][0][0] == 1
    else:
        assert 0 <= r["p_value"] <= 1


def test_quality_rules_and_mixed_units():
    frame = pd.DataFrame(
        dict(
            test_name=["glucose"] * 4, unit=["g", "g", "g", "mg"], value=[1, 2, 3, 100]
        )
    )
    r = calc("quality", frame, rules=[dict(column="value", op="le", value="10")])
    assert r["mixed_units"] == ["glucose"]
    assert r["score"] == 0 and r["rule_failures"] == [1]
    assert r["rows"][2]["iqr"] == 1


def test_scientific_limits():
    f = pd.DataFrame(
        dict(
            result_value=[2, 7, 10],
            mock_lower_limit=[2, 2, None],
            mock_upper_limit=[6, 6, 6],
        )
    )
    r = calculate(f, Analysis(dataset="analytical_results", method="limits"))
    assert r["unassessed"] == 1 and len(r["rows"]) == 1
    with pytest.raises(ValueError, match="batch"):
        calc("batch", f)


def test_control_and_confidence():
    f = pd.DataFrame(dict(x=range(21), time=range(21)))
    r = calculate(
        f, Analysis(dataset="demo", columns=["x"], method="control", order="time")
    )
    assert r["rows"][0]["upper"] == pytest.approx(10 + 3 / 1.128)
    lo, hi = calc("confidence", f[["x"]])["rows"][0]["interval"]
    assert lo < 10 < hi


def test_date_and_missing_filter():
    f = pd.DataFrame(dict(d=["2025-01-01", "2025-03-02"], x=[1, None]))
    q = data.Query(
        dataset="demo",
        filters=[
            dict(column="d", op="gt", value="2025-02-01", kind="date"),
            dict(column="x", op="missing"),
        ],
    )
    assert data.preview(f, q)["total"] == 1
