
from datetime import datetime, timezone


def normalize_discussion(raw, source):
    """
    Convert a raw discussion into the standard project format.
    """

    required_fields = ["source_id", "url"]

    for field in required_fields:
        if not raw.get(field):
            return None

    title = (raw.get("title") or "").strip()
    text = (raw.get("text") or "").strip()

    # Ignore discussions without meaningful text
    if not title and not text:
        return None

    created_at = raw.get("created_at")

    return {
        "source_id": str(raw["source_id"]),
        "source": source,
        "title": title,
        "text": text,
        "url": raw["url"].strip(),
        "created_at": created_at,
        "community": raw.get("community"),
        "collected_at": datetime.now(timezone.utc).isoformat()
    }
