"""Run the MOMATO release checks in a new disposable Compose project."""
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import urllib.request
import venv

ROOT = Path(__file__).resolve().parents[1]
FLOW = ROOT / "tests" / "browser_flow.py"


def run(args, *, env, capture=False):
    result = subprocess.run(args, cwd=ROOT, env=env, check=True, text=True,
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout.strip() if capture else None


def check_http(url):
    for route in ("/api/health", "/api/openapi.json", "/orders/1"):
        with urllib.request.urlopen(url + route, timeout=10) as response:
            if route == "/orders/1":
                if b'id="root"' not in response.read():
                    raise RuntimeError("React deep link did not return the application")
            elif route == "/api/health":
                if json.load(response).get("status") != "ok":
                    raise RuntimeError("API health failed")
            elif "/orders" not in json.load(response)["paths"]:
                raise RuntimeError("Order API missing")


def browser(url, seed_output, python, env):
    private = dict(env, MOMATO_WEB=url)
    for role in ("admin", "staff"):
        prefix = "Save this local login: " + role + "@demo.test "
        password = next((line[len(prefix):] for line in seed_output.splitlines()
                         if line.startswith(prefix)), None)
        if not password:
            raise RuntimeError("Missing disposable " + role + " account")
        private[role.upper() + "_PASSWORD"] = password
    run([python, str(FLOW)], env=private)


def verify():
    if not (ROOT / "frontend" / "src" / "Dashboard.jsx").exists() or not FLOW.is_file():
        raise RuntimeError("Extract this update into the Phase 2 project root.")
    project = "momato-check-" + secrets.token_hex(8)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])
    url = "http://127.0.0.1:" + port
    env = {k: v for k, v in os.environ.items() if not k.startswith("COMPOSE_")}
    env.update(POSTGRES_DB="momato", POSTGRES_USER="momato",
               POSTGRES_PASSWORD=secrets.token_hex(32), SECRET_KEY=secrets.token_hex(48),
               WEB_PORT=port, ACCESS_TOKEN_EXPIRE_MINUTES="60")
    with tempfile.TemporaryDirectory(prefix="momato-check-") as folder:
        empty = Path(folder) / "empty.env"
        empty.touch()
        cmd = ["docker", "compose", "--env-file", str(empty), "-f", "compose.yaml", "-p", project]

        def compose(*args, capture=False):
            return run(cmd + list(args), env=env, capture=capture)

        print("1/6 Checking Compose in", project, flush=True)
        compose("--profile", "test", "config", "--quiet")
        run(["docker", "info", "--format", "{{.ServerVersion}}"], env=env)
        print("2/6 Installing isolated browser tools", flush=True)
        directory = Path(folder) / "venv"
        venv.create(directory, with_pip=True)
        python = str(directory / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
        run([python, "-m", "pip", "install", "--quiet", "playwright==1.62.0"], env=env)
        install = [python, "-m", "playwright", "install"]
        if env.get("GITHUB_ACTIONS") == "true":
            install.append("--with-deps")
        run(install + ["chromium"], env=env)
        try:
            print("3/6 Running API tests against test-db", flush=True)
            compose("--profile", "test", "run", "--rm", "--build", "tests")
            print("4/6 Building and checking PostgreSQL, Alembic, FastAPI and Nginx", flush=True)
            start = ["up", "-d", "--wait", "--wait-timeout", "180"]
            compose(*start, "--build")
            compose("exec", "-T", "backend", "python", "-m", "alembic", "check")
            check_http(url)
            print("5/6 Customer, staff and admin browser flow", flush=True)
            seed = compose("exec", "-T", "backend", "python", "-m", "backend.demo", capture=True)
            browser(url, seed, python, env)
            print("6/6 Recreating disposable stack and checking the order", flush=True)
            compose("down")
            compose(*start)
            check_http(url)
            sql = ("SELECT o.status,p.method,p.status FROM orders o JOIN payments p "
                   "ON p.order_id=o.id WHERE o.total_amount=p.amount AND o.id=1")
            result = compose("exec", "-T", "db", "psql", "-U", "momato", "-d", "momato",
                             "-At", "-c", sql, capture=True)
            if result != "delivered|cod|paid":
                raise RuntimeError("Delivered order or its matching payment is missing")
        finally:
            # Only the randomly named project created above owns this volume.
            compose("--profile", "test", "down", "--volumes", "--remove-orphans")
    print("PASS: MOMATO integration and persistence checks completed.")


if __name__ == "__main__":
    try:
        verify()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit("MOMATO check failed: " + str(error))
