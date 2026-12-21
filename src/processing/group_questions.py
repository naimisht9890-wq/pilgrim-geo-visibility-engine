
import re
from datetime import date

from sklearn.cluster import AgglomerativeClustering
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def _clean_question(title):
    cleaned = re.sub(r"\s*[-|]\s*Quora\s*$", "", title or "", flags=re.I)
    cleaned = re.sub(r"\s*\.+$", "", cleaned).strip()
    return cleaned or "Hair fall or hair growth question"


def _latest_date(items):
    dates = []
    for item in items:
        value = item.get("created_at") or item.get("collected_at")
        if not value:
            continue
        dates.append(str(value)[:10])
    return max(dates, default="")


def group_questions(discussions, similarity_threshold=0.42):
    """Create distinct, ranked question groups from approved discussions."""
    if not discussions:
        return []

    texts = [
        f"{item.get('title', '')} {item.get('text', '')}".strip()
        for item in discussions
    ]

    if len(discussions) == 1:
        labels = [0]
    else:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=5000,
        )
        vectors = vectorizer.fit_transform(texts)
        similarity = cosine_similarity(vectors)
        model = AgglomerativeClustering(
            n_clusters=None,
            metric="precomputed",
            linkage="average",
            distance_threshold=1 - similarity_threshold,
        )
        labels = model.fit_predict(1 - similarity)

    groups = {}
    for discussion, label in zip(discussions, labels):
        groups.setdefault(int(label), []).append(discussion)

    results = []
    for items in groups.values():
        ordered = sorted(
            items,
            key=lambda item: len(item.get("title") or ""),
            reverse=True,
        )
        urls = list(dict.fromkeys(item["url"] for item in items if item.get("url")))
        results.append({
            "group_id": "",
            "question": _clean_question(ordered[0].get("title") or ordered[0].get("text", "")),
            "mentions": len(items),
            "latest_date": _latest_date(items),
            "example_urls": ";".join(urls[:5]),
        })

    results.sort(
        key=lambda group: (-group["mentions"], group["question"].lower()),
    )
    for index, group in enumerate(results, start=1):
        group["group_id"] = f"Q{index:03d}"

    return results
