
import csv
import json
from pathlib import Path
from typing import Any


def save_logs(records: list[dict[str, Any]], output_dir: Path) -> tuple[Path, Path]:
    csv_path = output_dir / "door_log.csv"
    json_path = output_dir / "door_log.json"

    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        fieldnames = ["timestamp", "topic", "distance_cm", "state"]

        with csv_path.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()
            for row in records:
                writer.writerow({key: row.get(key) for key in fieldnames})

        with json_path.open("w", encoding="utf-8") as json_file:
            json.dump(records, json_file, indent=2, ensure_ascii=False)
    except OSError as exc:
        print(f"[WARN] Gagal menyimpan log: {exc}")

    return csv_path, json_path