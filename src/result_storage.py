"""Persistent storage for manual planogram check results."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


CSV_FIELDS = [
    "run_id",
    "timestamp_utc",
    "outcome",
    "compliant",
    "expected_count",
    "actual_count",
    "expected_sequence",
    "actual_sequence",
    "differences",
    "record_file",
]


def save_planogram_result(result: dict[str, Any], results_dir: Path) -> dict[str, Any]:
    """Save one check as JSON and append a report-friendly row to CSV."""
    results_dir = Path(results_dir)
    records_dir = results_dir / "records"
    records_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc)
    run_id = f"{timestamp.strftime('%Y%m%dT%H%M%S%fZ')}_{uuid.uuid4().hex[:8]}"
    compliant = bool(result["compliant"])
    outcome = "MATCHED" if compliant else "MISMATCHED"
    record = {
        "run_id": run_id,
        "timestamp_utc": timestamp.isoformat(timespec="milliseconds"),
        "outcome": outcome,
        "compliant": compliant,
        "expected_count": len(result["expected"]),
        "actual_count": len(result["actual"]),
        "expected": result["expected"],
        "actual": result["actual"],
        "differences": result["differences"],
    }

    filename = f"planogram_check_{run_id}.json"
    record_path = records_dir / filename
    record["record_file"] = str(Path("records") / filename)
    record_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    csv_path = results_dir / "planogram_checks.csv"
    row = {
        "run_id": run_id,
        "timestamp_utc": record["timestamp_utc"],
        "outcome": outcome,
        "compliant": compliant,
        "expected_count": record["expected_count"],
        "actual_count": record["actual_count"],
        "expected_sequence": json.dumps(record["expected"], ensure_ascii=False),
        "actual_sequence": json.dumps(record["actual"], ensure_ascii=False),
        "differences": json.dumps(record["differences"], ensure_ascii=False),
        "record_file": record["record_file"],
    }
    write_header = not csv_path.exists() or csv_path.stat().st_size == 0
    with csv_path.open("a", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow(row)

    record["json_path"] = record_path
    record["csv_path"] = csv_path
    return record


IMAGE_MATCH_FIELDS = [
    "run_id",
    "timestamp_utc",
    "outcome",
    "predicted_label",
    "threshold",
    "best_match",
    "best_match_score",
    "reference_count",
    "ground_truth_label",
    "is_correct",
    "query_filename",
    "query_image",
    "record_file",
    "top5_json",
]


def save_image_match_result(
    *,
    query_bytes: bytes,
    query_filename: str,
    best_match: dict[str, Any],
    top_matches: list[dict[str, Any]],
    threshold: int,
    reference_count: int,
    results_dir: Path,
    ground_truth_label: str = "Not recorded",
) -> dict[str, Any]:
    """Save a recognition decision, the original query image, and a CSV row."""
    root = Path(results_dir) / "image_matching"
    records_dir = root / "records"
    queries_dir = root / "queries"
    records_dir.mkdir(parents=True, exist_ok=True)
    queries_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc)
    run_id = f"{timestamp.strftime('%Y%m%dT%H%M%S%fZ')}_{uuid.uuid4().hex[:8]}"
    score = int(best_match["score"])
    compliant = score >= int(threshold)
    outcome = "MATCHED" if compliant else "MISMATCHED"
    predicted_label = "Known Coffee" if compliant else "Unknown"
    if ground_truth_label not in {"Not recorded", "Known Coffee", "Unknown"}:
        raise ValueError("ground_truth_label must be Not recorded, Known Coffee, or Unknown")
    is_correct = None if ground_truth_label == "Not recorded" else ground_truth_label == predicted_label
    safe_name = Path(query_filename).name
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", safe_name).strip("._") or "query_image"
    suffix = Path(safe_name).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".bmp"}:
        suffix = ".img"
    query_path = queries_dir / f"{run_id}_{Path(safe_name).stem}{suffix}"
    query_path.write_bytes(query_bytes)

    record = {
        "run_id": run_id,
        "timestamp_utc": timestamp.isoformat(timespec="milliseconds"),
        "outcome": outcome,
        "predicted_label": predicted_label,
        "compliant": compliant,
        "ground_truth_label": ground_truth_label,
        "is_correct": is_correct,
        "threshold": int(threshold),
        "best_match": best_match["filename"],
        "best_match_score": score,
        "reference_count": int(reference_count),
        "query_filename": safe_name,
        "query_sha256": hashlib.sha256(query_bytes).hexdigest(),
        "query_image": str(query_path.relative_to(Path(results_dir))),
        "top5": top_matches[:5],
    }
    record_path = records_dir / f"image_match_{run_id}.json"
    record["record_file"] = str(record_path.relative_to(Path(results_dir)))
    record_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    csv_path = root / "image_matches.csv"
    row = {
        "run_id": run_id,
        "timestamp_utc": record["timestamp_utc"],
        "outcome": outcome,
        "predicted_label": record["predicted_label"],
        "threshold": int(threshold),
        "best_match": best_match["filename"],
        "best_match_score": score,
        "reference_count": int(reference_count),
        "ground_truth_label": ground_truth_label,
        "is_correct": "" if is_correct is None else is_correct,
        "query_filename": safe_name,
        "query_image": record["query_image"],
        "record_file": record["record_file"],
        "top5_json": json.dumps(record["top5"], ensure_ascii=False),
    }
    write_header = not csv_path.exists() or csv_path.stat().st_size == 0
    with csv_path.open("a", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=IMAGE_MATCH_FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow(row)

    record["json_path"] = record_path
    record["csv_path"] = csv_path
    record["saved_query_path"] = query_path
    return record
