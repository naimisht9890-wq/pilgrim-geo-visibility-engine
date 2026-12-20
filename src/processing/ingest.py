
from src.processing.normalize import normalize_discussion
from src.database.db import save_discussion


def ingest_discussion(raw_discussion, source):
    """
    Normalize and save one discussion.
    """

    discussion = normalize_discussion(raw_discussion, source)

    if discussion is None:
        return False

    save_discussion(discussion)

    return True
