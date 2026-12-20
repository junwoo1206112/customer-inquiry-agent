"""P4 supported-launcher and resolved Compose publication checks."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

from scripts import check_local_exposure, run_local


def test_native_launcher_rejects_public_host_before_start(monkeypatch: pytest.MonkeyPatch) -> None:
    def unexpected_start(*_args, **_kwargs):
        raise AssertionError("child process started before host validation")

    monkeypatch.setattr(run_local.subprocess, "Popen", unexpected_start)
    for host in ("0.0.0.0", "192.168.1.12", "localhost", "::1"):
        monkeypatch.setattr(sys, "argv", ["run_local.py", "--host", host])
        with pytest.raises(SystemExit) as exc:
            run_local.main()
        assert exc.value.code == 2


def test_container_exception_requires_all_demo_conditions(tmp_path: Path) -> None:
    marker = tmp_path / ".dockerenv"
    for exists, enabled, flag in (
        (False, True, True), (True, False, True), (True, True, False),
    ):
        if exists:
            marker.touch()
        elif marker.exists():
            marker.unlink()
        with pytest.raises(ValueError):
            run_local.validate_gateway_host(
                "0.0.0.0",
                container_local_demo=flag,
                environ={"LOCAL_CONTAINER_DEMO": "1" if enabled else "0"},
                docker_marker=marker,
            )
    run_local.validate_gateway_host("127.0.0.1", environ={}, docker_marker=marker)
    run_local.validate_gateway_host(
        "0.0.0.0",
        container_local_demo=True,
        environ={"LOCAL_CONTAINER_DEMO": "1"},
        docker_marker=marker,
    )


def _local_compose() -> dict:
    return {
        "services": {
            "gateway": {
                "environment": {"MODEL_PROVIDER": "fixture", "LOCAL_CONTAINER_DEMO": "1"},
                "ports": [{
                    "host_ip": "127.0.0.1", "target": 8000,
                    "published": "8000", "protocol": "tcp",
                }],
            },
        },
    }


def test_compose_config_rejects_external_or_extra_publication() -> None:
    assert check_local_exposure.validate_compose_config(_local_compose()) == []
    for host_ip in ("0.0.0.0", "192.168.1.12", "", None):
        config = _local_compose()
        config["services"]["gateway"]["ports"][0]["host_ip"] = host_ip
        assert check_local_exposure.validate_compose_config(config)
    config = _local_compose()
    config["services"]["sandbox"] = {"ports": [{"host_ip": "127.0.0.1", "target": 8090, "published": "8090"}]}
    assert check_local_exposure.validate_compose_config(config)
    config = _local_compose()
    config["services"]["gateway"]["network_mode"] = "host"
    assert check_local_exposure.validate_compose_config(config)
    config = _local_compose()
    config["services"]["gateway"]["ports"].append(copy.deepcopy(config["services"]["gateway"]["ports"][0]))
    assert check_local_exposure.validate_compose_config(config)
    config = _local_compose()
    config["services"]["gateway"]["ports"] = ["127.0.0.1:8000:8000"]
    assert check_local_exposure.validate_compose_config(config)
    config = _local_compose()
    del config["services"]["gateway"]["environment"]["LOCAL_CONTAINER_DEMO"]
    assert check_local_exposure.validate_compose_config(config)


def test_exposure_cli_reads_resolved_config_without_leaking_secrets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    config = _local_compose()
    config["services"]["gateway"]["environment"]["REVIEWER_TOKEN"] = "private-marker"
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["check_local_exposure.py", "--config-json", str(path)])
    assert check_local_exposure.main() == 0
    captured = capsys.readouterr()
    assert "private-marker" not in captured.out + captured.err
    config["services"]["gateway"]["ports"][0]["host_ip"] = "0.0.0.0"
    path.write_text(json.dumps(config), encoding="utf-8")
    assert check_local_exposure.main() == 1
    captured = capsys.readouterr()
    assert "private-marker" not in captured.out + captured.err
