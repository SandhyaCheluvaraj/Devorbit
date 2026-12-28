import os
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import uvicorn
from playwright.sync_api import sync_playwright

from app import data, store
from app.main import app

with tempfile.TemporaryDirectory() as tmp:
    store.HOME = Path(tmp) / "state"
    data.SOURCE = Path(tmp) / "demo.sqlite"
    with sqlite3.connect(data.SOURCE) as db:
        db.executescript(
            "create table experiments(x real,y real);insert into experiments values (1,2),(3,4),(4,6);"
        )
    db.close()
    os.environ["JWT_SECRET"] = secrets.token_hex(32)
    os.environ["ADMIN_PASSWORD"] = secrets.token_hex(16)
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=8017, log_level="error")
    )
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    for i in range(100):
        if server.started:
            break
        time.sleep(0.1)
    assert server.started
    vite = subprocess.Popen(
        [
            "node",
            "node_modules/vite/bin/vite.js",
            "--host",
            "127.0.0.1",
            "--strictPort",
            "--port",
            "5187",
        ],
        cwd="../frontend",
        creationflags=subprocess.CREATE_NO_WINDOW,
        env={
            k: v
            for k, v in os.environ.items()
            if k not in ["JWT_SECRET", "ADMIN_PASSWORD"]
        },
    )
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome", headless=True)
            page = b.new_page()
            page.on("pageerror", lambda e: print("browser error", str(e)[:200]))
            page.set_default_timeout(45000)
            time.sleep(5)
            page.goto("http://127.0.0.1:5187/statforge")
            page.fill("input[name=name]", "admin")
            page.fill("input[name=password]", os.environ["ADMIN_PASSWORD"])
            page.locator(".sf button[type=submit]").click()
            page.locator(".sf .js-plotly-plot").first.wait_for()
            print("Overview plotted")
            for route in [
                "datasets",
                "quality",
                "explorer",
                "experiments",
                "reports",
                "history",
                "jobs",
                "admin",
                "statistics",
            ]:
                page.locator('.sf nav a[href="/statforge/' + route + '"]').click()
                page.wait_for_timeout(600)
                print(route, page.locator(".sf h1").first.inner_text())
                assert not page.locator(".sf [role=alert]").count()
            page.locator(".sf").get_by_text("x", exact=True).first.click()
            page.locator(".sf").get_by_text("Run analysis", exact=True).click()
            page.locator(".sf").get_by_text("mean", exact=True).wait_for(timeout=120000)
            print("Completed analysis")
            b.close()
    finally:
        vite.terminate()
        vite.wait()
        server.should_exit = True
        t.join()
