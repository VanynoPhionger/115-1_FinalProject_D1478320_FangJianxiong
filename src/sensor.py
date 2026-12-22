from typing import Any

def classify_door_state(distance_cm: float | None, threshold_cm: float = 10.0) -> str:
    if distance_cm is None or distance_cm < 2.0 or distance_cm > 400.0:
        return "ERROR"
    if distance_cm <= threshold_cm:
        return "OPEN"
    return "CLOSED"


def summarize_readings(readings: list[dict[str, Any]], threshold_cm: float = 10.0) -> dict[str, Any]:
    valid_distances = [
        float(item["distance_cm"])
        for item in readings
        if item.get("distance_cm") is not None
    ]
    open_count = sum(1 for item in readings if item.get("state") == "OPEN")
    closed_count = sum(1 for item in readings if item.get("state") == "CLOSED")
    error_count = sum(1 for item in readings if item.get("state") == "ERROR")

    return {
        "threshold_cm": threshold_cm,
        "total": len(readings),
        "open_count": open_count,
        "closed_count": closed_count,
        "error_count": error_count,
        "min_cm": min(valid_distances) if valid_distances else None,
        "max_cm": max(valid_distances) if valid_distances else None,
    }


def retry_backoff_recursive(attempt: int, max_attempts: int, base_delay: float = 0.5) -> float:
    if attempt > max_attempts or max_attempts <= 0:
        return 0.0
    current_delay = base_delay * (2 ** (attempt - 1))
    return current_delay + retry_backoff_recursive(attempt + 1, max_attempts, base_delay)