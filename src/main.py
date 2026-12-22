# src/main.py
"""Titik masuk CLI untuk simulasi, pengujian, dan pencatatan log alarm pintu."""

from datetime import datetime, timezone
from pathlib import Path

from sensor import classify_door_state, retry_backoff_recursive, summarize_readings
from storage import save_logs

DEFAULT_TOPIC = "D1478320/aita/esp32/dht22"
DEFAULT_THRESHOLD_CM = 10.0


def prompt_threshold(default_value: float = DEFAULT_THRESHOLD_CM) -> float:
    """Meminta ambang jarak aman dari pengguna lewat CLI dengan validasi."""
    raw = input(f"Masukkan ambang jarak (cm) [Enter = {default_value}]: ").strip()
    if not raw:
        return default_value
    try:
        value = float(raw)
        if value <= 0:
            print("[WARN] Ambang harus > 0, memakai nilai default.")
            return default_value
        return value
    except ValueError:
        print("[WARN] Input tidak valid, memakai nilai default.")
        return default_value


def run_simulation(threshold_cm: float) -> list[dict[str, object]]:
    """Menjalankan batch pembacaan simulasi (termasuk kasus error/timeout)."""
    sample_distances: list[float | None] = [15.8, 12.4, 7.3, 5.3, None, 19.3]
    history: list[dict[str, object]] = []

    for dist in sample_distances:
        state = classify_door_state(dist, threshold_cm=threshold_cm)
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "topic": DEFAULT_TOPIC,
            "distance_cm": dist,
            "state": state,
        }
        history.append(entry)
        dist_label = f"{dist:.1f} cm" if isinstance(dist, (int, float)) else "None"
        print(f"[{state:<6}] jarak={dist_label:<8} topik={DEFAULT_TOPIC}")

    return history


def run_self_checks() -> None:
    """Verifikasi cepat fungsi inti menggunakan assert."""
    assert classify_door_state(12.4, 10.0) == "CLOSED"
    assert classify_door_state(7.3, 10.0) == "OPEN"
    assert classify_door_state(None, 10.0) == "ERROR"
    assert retry_backoff_recursive(1, 3, 0.5) == 3.5


def main() -> None:
    run_self_checks()
    threshold = prompt_threshold()
    history = run_simulation(threshold)
    summary = summarize_readings(history, threshold_cm=threshold)
    csv_path, json_path = save_logs(history, Path("data"))

    print(
        f"Ringkasan -> total={summary['total']}, OPEN={summary['open_count']}, "
        f"CLOSED={summary['closed_count']}, ERROR={summary['error_count']}"
    )
    print(f"Log tersimpan: {csv_path} dan {json_path}")


if __name__ == "__main__":
    main()