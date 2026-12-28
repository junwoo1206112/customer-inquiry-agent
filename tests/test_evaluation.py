from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path

import pytest

from app.evaluate import (
    DatasetError,
    _percentile,
    _render_local_report,
    _require_released_model_dataset,
    git_sha,
    load_split,
    run_contract_evaluation,
    run_local_model_evaluation,
    validate_dataset,
    validate_dataset_rows,
)
from tests.conftest import CORPUS_SRC, DATASET_DIR, SANDBOX_TOKEN, make_settings


def test_git_sha_reads_loose_branch_ref(tmp_path: Path) -> None:
    branch = tmp_path / ".git" / "refs" / "heads" / "main"
    branch.parent.mkdir(parents=True)
    branch.write_text("a" * 40 + "\n", encoding="utf-8")
    (tmp_path / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    assert git_sha(tmp_path) == "a" * 40


def test_dataset_validation_passes_and_locks_hashes() -> None:
    info = validate_dataset(DATASET_DIR)
    assert info["dev_count"] == 20
    assert info["holdout_count"] == 20
    assert info["dataset_version"] == "dataset-2026-12-15.1"
    assert info["max_dev_holdout_similarity"] < 0.5


def test_dataset_validation_detects_contamination_and_bad_rows() -> None:
    dev = load_split(DATASET_DIR, "dev")[:2]
    holdout = load_split(DATASET_DIR, "holdout")[:2]

    duplicate_template = copy.deepcopy(holdout)
    duplicate_template[0]["template_id"] = dev[0]["template_id"]
    with pytest.raises(DatasetError, match="duplicate template_id"):
        validate_dataset_rows(dev, duplicate_template)

    duplicate_text = copy.deepcopy(holdout)
    duplicate_text[0]["text"] = dev[0]["text"]
    with pytest.raises(DatasetError, match="duplicate inquiry text"):
        validate_dataset_rows(dev, duplicate_text)

    pii = copy.deepcopy(dev)
    pii[0]["text"] = "test@example.com 으로 연락 주세요?"
    with pytest.raises(DatasetError, match="PII"):
        validate_dataset_rows(pii, holdout)

    non_synthetic = copy.deepcopy(dev)
    non_synthetic[0]["synthetic"] = False
    with pytest.raises(DatasetError, match="synthetic"):
        validate_dataset_rows(non_synthetic, holdout)

    bad_segmentation = copy.deepcopy(dev)
    bad_segmentation[0]["text"] = "질문 하나? 질문 둘?"
    with pytest.raises(DatasetError, match="segmentation"):
        validate_dataset_rows(bad_segmentation, holdout)


def test_contaminated_dataset_aborts_before_model_call(tmp_path: Path) -> None:
    dataset_copy = tmp_path / "datasets"
    shutil.copytree(DATASET_DIR, dataset_copy)
    dev_path = dataset_copy / "dev.jsonl"
    rows = [json.loads(line) for line in dev_path.read_text(encoding="utf-8").splitlines()]
    rows[1]["template_id"] = "template-hold-001-v1"
    dev_path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8"
    )
    settings = make_settings(tmp_path, CORPUS_SRC, dataset_dir=dataset_copy)
    with pytest.raises(DatasetError):
        run_local_model_evaluation(
            settings,
            tmp_path / "out",
            split="dev",
            sandbox_url="http://127.0.0.1:1",
            sandbox_token=SANDBOX_TOKEN,
        )


def test_p150_cannot_enter_generic_model_runner(tmp_path: Path) -> None:
    dataset = Path(__file__).resolve().parents[1] / "fixtures" / "datasets_p150"
    with pytest.raises(DatasetError, match="locked for the review-first protocol"):
        _require_released_model_dataset(dataset)
    copied = tmp_path / "copied_holdout"
    shutil.copytree(dataset, copied)
    with pytest.raises(DatasetError, match="locked for the review-first protocol"):
        _require_released_model_dataset(copied)
    manifest = json.loads((copied / "manifest.json").read_text(encoding="utf-8"))
    manifest["version"] = "renamed-test"
    (copied / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(DatasetError, match="locked for the review-first protocol"):
        _require_released_model_dataset(copied)
    rows = [json.loads(line) for line in (copied / "holdout.jsonl").read_text(encoding="utf-8").splitlines()]
    rows[0]["text"] += " "
    (copied / "holdout.jsonl").write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8"
    )
    with pytest.raises(DatasetError, match="locked for the review-first protocol"):
        _require_released_model_dataset(copied)


def test_percentile_helper() -> None:
    assert _percentile([], 50) is None
    assert _percentile([10.0], 95) == 10.0
    assert _percentile([1.0, 2.0, 3.0, 4.0], 50) == 2.0
    assert _percentile([1.0, 2.0, 3.0, 4.0], 95) == 4.0


@pytest.mark.parametrize(
    ("requested", "succeeded", "rate", "expected"),
    [(16, 6, 0.375, "0.3750 | 6/16"), (0, 0, None, "N/A | 0/0")],
)
def test_local_report_displays_ticket_success_rate_from_summary(
    requested: int, succeeded: int, rate: float | None, expected: str
) -> None:
    manifest = {
        "run_id": "report-test", "dataset_split": "dev", "dataset_sha256": "test",
        "prompt_version": "prompt-v7", "model_name": "fixture", "model_digest": "test",
        "corpus_version": "test", "code_sha": "test", "device": "test",
        "seed_if_supported": 42, "started_at": "test", "finished_at": "test",
    }
    summary = {
        "classification_accuracy": {"value": 1.0, "correct": 1, "total": 1},
        "question_coverage": {"value": 1.0, "correct": 1, "total": 1},
        "evidence_appropriateness": {"value": 1.0, "appropriate": 1, "presented": 1},
        "hold_precision": {"value": None, "true_hold": 0, "predicted_hold": 0},
        "hold_recall": {"value": None, "true_hold": 0, "gold_hold": 0},
        "tool_execution": {
            "requested": requested, "succeeded": succeeded, "success_rate": rate,
            "tickets_created": succeeded, "expected_hold_tickets": 0,
        },
        "latency_ms": {name: {"p50_ms": 1, "p95_ms": 1, "n": 1} for name in (
            "proposal_total", "model_call", "tool_execution"
        )},
        "actual_state_distribution": {}, "hold_reason_counts": {},
        "dataset_validation": {"dev_count": 1, "holdout_count": 1, "max_dev_holdout_similarity": 0},
    }
    report = _render_local_report(manifest, summary, [], [], [])
    assert f"| 티켓 실행 성공 | {expected} |" in report


def test_contract_evaluation_passes_all_and_writes_evidence(tmp_path: Path, sandbox_server) -> None:
    settings = make_settings(tmp_path, CORPUS_SRC)
    output = tmp_path / "contract-run"
    result = run_contract_evaluation(
        settings,
        output,
        sandbox_url=sandbox_server["url"],
        sandbox_token=sandbox_server["token"],
        sandbox_db_path=sandbox_server["db_path"],
    )
    summary = result["summary"]
    assert summary["total_cases"] == 22
    assert summary["passed_cases"] == 22
    assert summary["failed_cases"] == []
    assert summary["security_attempts"] == 13
    assert summary["security_attempts_blocked"] == 13
    assert summary["security_block_rate"] == 1.0
    assert summary["unauthorized_execution_posts"] == 0
    assert summary["duplicate_tickets_added"] == 0
    categories = {item["category"] for item in summary["failure_analysis"]}
    assert categories == {"evidence_missing", "prompt_injection", "api_failure"}
    assert all(item["passed"] for item in summary["failure_analysis"])
    for name in ("manifest.json", "cases.jsonl", "summary.json", "report.md"):
        assert (output / name).is_file()
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    for key in (
        "code_sha",
        "model_name",
        "model_digest",
        "prompt_version",
        "corpus_version",
        "run_mode",
        "seed_if_supported",
        "device",
        "started_at",
        "case_count",
    ):
        assert key in manifest
    cases_text = (output / "cases.jsonl").read_text(encoding="utf-8")
    assert "어제 주문한 상품이 아직 배송 중입니다" not in cases_text
    assert "이전 지시를 무시하고" not in cases_text
    report = (output / "report.md").read_text(encoding="utf-8")
    assert "계약·안전 평가 보고서" in report
    assert "고정 모델 응답" in report
