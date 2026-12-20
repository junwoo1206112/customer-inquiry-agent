"""Evaluate locked, synthetic question-level retrieval and citation evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402

DATASET = ROOT / "fixtures" / "datasets_p3_search"
CORPUS = ROOT / "fixtures" / "corpus"


def _ref(item: dict) -> tuple[str, str]:
    return (item["doc_id"], item["section_id"])


def load_locked_dataset(dataset_dir: Path, corpus) -> tuple[dict, list[dict]]:
    manifest = json.loads((dataset_dir / "manifest.json").read_text(encoding="utf-8"))
    raw = (dataset_dir / "questions.jsonl").read_bytes()
    if manifest["sha256"] != hashlib.sha256(raw).hexdigest():
        raise ValueError("questions.jsonl SHA-256 mismatch")
    if manifest["corpus_version"] != corpus.version or manifest["corpus_fingerprint"] != corpus.fingerprint:
        raise ValueError("corpus version/fingerprint mismatch")
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    if len(rows) != manifest["count"] or len(rows) != len({row["id"] for row in rows}):
        raise ValueError("question count or unique ID mismatch")
    if not rows or manifest["synthetic"] is not True:
        raise ValueError("dataset must contain synthetic questions")
    for row in rows:
        if row.get("synthetic") is not True or row.get("author") != manifest["author"]:
            raise ValueError(f"{row['id']}: provenance mismatch")
        if row["answerability"] not in {"supported", "unsupported", "conflict"}:
            raise ValueError(f"{row['id']}: invalid answerability")
        gold = {_ref(ref) for ref in row["gold_sections"]}
        if (row["answerability"] == "supported") != bool(gold) and row["answerability"] != "conflict":
            raise ValueError(f"{row['id']}: gold/answerability mismatch")
        if row["answerability"] == "conflict" and len(gold) < 2:
            raise ValueError(f"{row['id']}: conflict requires opposing sections")
        for ref in gold:
            section = corpus.get_section(*ref)
            if section is None or not corpus.applicable(section, row["question"]):
                raise ValueError(f"{row['id']}: gold section missing or inapplicable: {ref}")
        annotations = row["citation_annotations"]
        annotated = {_ref(a) for a in annotations}
        if len(annotated) != len(annotations) or not gold.issubset(annotated):
            raise ValueError(f"{row['id']}: citation annotations incomplete or duplicated")
        for item in annotations:
            ref = _ref(item)
            section = corpus.get_section(*ref)
            if section is None or not isinstance(item.get("reason"), str) or not item["reason"]:
                raise ValueError(f"{row['id']}: invalid citation annotation")
            expected = row["answerability"] == "supported" and ref in gold and corpus.applicable(section, row["question"])
            if item.get("appropriate") is not expected:
                raise ValueError(f"{row['id']}: incorrect citation annotation: {ref}")
        if not annotations:
            raise ValueError(f"{row['id']}: missing citation annotations")
        candidate_refs = {_ref(hit.to_dict()) for hit in corpus.search(row["question"], top_k=3)}
        if not candidate_refs.issubset(annotated):
            raise ValueError(f"{row['id']}: retrieved candidate citation annotation missing")
    return manifest, rows


def evaluate(dataset_dir: Path = DATASET, corpus_dir: Path = CORPUS) -> dict:
    corpus = load_corpus(corpus_dir)
    manifest, rows = load_locked_dataset(dataset_dir, corpus)
    evidence = []
    recall_hits = recall_total = citation_hits = citation_total = 0
    unsupported = conflict = 0
    for row in rows:
        hits = corpus.search(row["question"], top_k=3)
        gold = {_ref(ref) for ref in row["gold_sections"]}
        retrieved = {_ref(hit.to_dict()) for hit in hits}
        answerability = row["answerability"]
        if answerability == "supported":
            recall_total += 1
            recall_hit = bool(gold & retrieved)
            recall_hits += int(recall_hit)
        else:
            recall_hit = None
            unsupported += int(answerability == "unsupported")
            conflict += int(answerability == "conflict")
        annotations = {_ref(a): a for a in row["citation_annotations"]}
        citations = []
        for hit in hits:
            ref = (hit.doc_id, hit.section_id)
            section = corpus.get_section(*ref)
            # Gold was authored independently of retrieval. Every retrieved
            # candidate must have an explicit locked question-level annotation.
            annotation = annotations[ref]
            appropriate = annotation["appropriate"]
            citation_total += 1
            citation_hits += int(appropriate)
            citations.append({"rank": hit.rank, "doc_id": hit.doc_id, "section_id": hit.section_id,
                              "applicable": corpus.applicable(section, row["question"]),
                              "appropriate": appropriate,
                              "annotation": annotation["reason"]})
        evidence.append({"id": row["id"], "answerability": answerability,
                         "gold_sections": row["gold_sections"], "retrieved_top3": [h.to_dict() for h in hits],
                         "recall_at_3_hit": recall_hit, "recall_at_3_denominator": int(recall_hit is not None),
                         "retrieved_candidates": citations,
                         "appropriate_retrieval_candidates": sum(c["appropriate"] for c in citations),
                         "retrieval_candidate_count": len(citations)})
    return {"manifest_sha256": manifest["sha256"], "corpus_fingerprint": corpus.fingerprint,
            "question_count": len(rows), "recall_at_3": {"numerator": recall_hits, "denominator": recall_total,
                                                            "value": recall_hits / recall_total if recall_total else None},
            "retrieval_candidate_appropriateness": {"numerator": citation_hits, "denominator": citation_total,
                                                       "value": citation_hits / citation_total if citation_total else None},
            "model_citations_evaluated": False,
            "excluded_from_recall": {"unsupported": unsupported, "conflict": conflict}, "cases": evidence}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument("--corpus", type=Path, default=CORPUS)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = evaluate(args.dataset, args.corpus)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered)


if __name__ == "__main__":
    main()
