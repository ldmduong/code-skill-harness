from collections.abc import Iterable


def csv_rows(events: Iterable[dict], team: str) -> list[tuple[str, str, str]]:
    rows = []
    seen = set()
    for event in events:
        if event["team"] != team or event.get("deleted", False):
            continue
        event_id = event["id"]
        if event_id in seen:
            continue
        seen.add(event_id)
        timestamp = event["timestamp"]
        note = event.get("note")
        if note is not None:
            note = note.strip()
        rows.append((event_id, timestamp, note or ""))
    rows.sort(key=lambda row: (row[1], row[0]))
    return rows


def api_rows(events: Iterable[dict], team: str) -> list[dict]:
    rows = []
    seen = set()
    for event in events:
        if event["team"] != team or event.get("deleted", False):
            continue
        event_id = event["id"]
        if event_id in seen:
            continue
        seen.add(event_id)
        timestamp = event["timestamp"]
        note = event.get("note")
        if note is not None:
            note = note.strip()
        rows.append({"id": event_id, "timestamp": timestamp, "note": note})
    return rows
