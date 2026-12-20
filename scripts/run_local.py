"""Start the sandbox ticket service (loopback) and the gateway for local demo."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]


def validate_gateway_host(
    host: str,
    *,
    container_local_demo: bool = False,
    environ: dict[str, str] | None = None,
    docker_marker: Path = Path("/.dockerenv"),
) -> None:
    """Reject accidental exposure through the supported local launcher."""
    if host == "127.0.0.1":
        return
    environment = os.environ if environ is None else environ
    if (
        host == "0.0.0.0"
        and container_local_demo
        and environment.get("LOCAL_CONTAINER_DEMO") == "1"
        and docker_marker.is_file()
    ):
        return
    raise ValueError(
        "local gateway host must be 127.0.0.1; container wildcard requires "
        "--container-local-demo inside the configured Docker demo"
    )


def _wait_health(url: str, process: subprocess.Popen, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"process exited early: {process.args} (code {process.returncode})")
        try:
            response = httpx.get(url + "/health", timeout=0.5, trust_env=False)
            if response.status_code == 200:
                return
        except httpx.HTTPError:
            time.sleep(0.05)
    raise RuntimeError(f"health check did not pass: {url}/health")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run customer-inquiry-agent locally")
    parser.add_argument("--provider", choices=["ollama", "fixture"], default=None)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--container-local-demo", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--sandbox-port", type=int, default=8090)
    args = parser.parse_args()

    try:
        validate_gateway_host(args.host, container_local_demo=args.container_local_demo)
    except ValueError as exc:
        parser.error(str(exc))

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    provider = args.provider or env.get("MODEL_PROVIDER", "ollama")
    env["MODEL_PROVIDER"] = provider
    sandbox_token = env.get("SANDBOX_TOKEN", "local-sandbox-token")
    env["SANDBOX_TOKEN"] = sandbox_token
    env.setdefault("SANDBOX_DB_PATH", str(ROOT / "data" / "sandbox_tickets.db"))
    env.setdefault("SANDBOX_URL", f"http://127.0.0.1:{args.sandbox_port}")
    env.setdefault("INQUIRY_DB_PATH", str(ROOT / "data" / "customer_inquiry.db"))

    sandbox_cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "sandbox_app.main:create_app",
        "--factory",
        "--host",
        "127.0.0.1",
        "--port",
        str(args.sandbox_port),
    ]
    gateway_cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:create_app",
        "--factory",
        "--host",
        args.host,
        "--port",
        str(args.port),
    ]
    sandbox = subprocess.Popen(sandbox_cmd, cwd=str(ROOT), env=env)
    gateway = None
    try:
        _wait_health(f"http://127.0.0.1:{args.sandbox_port}", sandbox)
        print(
            f"[sandbox] http://127.0.0.1:{args.sandbox_port} (loopback only, token via SANDBOX_TOKEN)",
            flush=True,
        )
        gateway = subprocess.Popen(gateway_cmd, cwd=str(ROOT), env=env)
        print(
            f"[gateway] http://{args.host}:{args.port} (provider={provider})\n"
            "  reviewer token: configured in environment (value not logged)\n"
            "  Ctrl+C to stop both processes",
            flush=True,
        )
        while gateway.poll() is None and sandbox.poll() is None:
            time.sleep(0.3)
        return gateway.returncode or sandbox.returncode or 0
    except KeyboardInterrupt:
        return 0
    finally:
        for process in (gateway, sandbox):
            if process is not None and process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()


if __name__ == "__main__":
    raise SystemExit(main())
