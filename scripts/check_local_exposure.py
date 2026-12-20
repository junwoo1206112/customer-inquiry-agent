"""Check the resolved Docker Compose configuration for local-only publication."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate_compose_config(config: dict) -> list[str]:
    errors: list[str] = []
    services = config.get("services")
    if not isinstance(services, dict) or "gateway" not in services:
        return ["gateway service is missing"]
    for name, service in services.items():
        if not isinstance(service, dict):
            errors.append(f"{name}: invalid service configuration")
            continue
        if service.get("network_mode"):
            errors.append(f"{name}: host/custom network_mode is not allowed for local demo")
        ports = service.get("ports") or []
        if name != "gateway":
            if ports:
                errors.append(f"{name}: published ports are not allowed")
            continue
        expected = {"host_ip": "127.0.0.1", "target": 8000, "published": "8000", "protocol": "tcp"}
        if not isinstance(ports, list) or len(ports) != 1:
            errors.append("gateway: exactly one published port is required")
        elif not isinstance(ports[0], dict) or any(
            str(ports[0].get(key)) != str(value) for key, value in expected.items()
        ):
            errors.append("gateway: published port must be 127.0.0.1:8000:8000/tcp")
        environment = service.get("environment") or {}
        if not isinstance(environment, dict) or environment.get("MODEL_PROVIDER") != "fixture":
            errors.append("gateway: local Compose demo must use fixture provider")
        if not isinstance(environment, dict) or environment.get("LOCAL_CONTAINER_DEMO") != "1":
            errors.append("gateway: local container demo marker is required")
        if service.get("privileged"):
            errors.append("gateway: privileged container is not allowed")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config-json", type=Path, help="inspect a saved docker compose config JSON")
    args = parser.parse_args()
    try:
        if args.config_json:
            config = json.loads(args.config_json.read_text(encoding="utf-8"))
        else:
            result = subprocess.run(
                ["docker", "compose", "config", "--format", "json"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=True,
            )
            config = json.loads(result.stdout)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"local exposure check could not read Compose config: {type(exc).__name__}", file=sys.stderr)
        return 2
    if not isinstance(config, dict):
        print("local exposure check requires a Compose config object", file=sys.stderr)
        return 2
    errors = validate_compose_config(config)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("local exposure check: gateway 127.0.0.1:8000 only; no sandbox publication")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
