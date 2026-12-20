
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics.pairwise import cosine_similarity


def group_questions(discussions, similarity_threshold=0.45):
    """
    Group discussions with similar wording.

    Returns one record per question group.
    """

    if not discussions:
        return []

    texts = [
        f"{item.get('title', '')} {item.get('text', '')}".strip()
        for item in discussions
    ]

    if len(texts) == 1:
        labels = [0]
    else:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        vectors = vectorizer.fit_transform(texts)
        similarity = cosine_similarity(vectors)

        distance = 1 - similarity

        model = AgglomerativeClustering(
            n_clusters=None,
            metric="precomputed",
            linkage="average",
            distance_threshold=1 - similarity_threshold
        )

        labels = model.fit_predict(distance)

    groups = {}

    for discussion, label in zip(discussions, labels):
        groups.setdefault(label, []).append(discussion)

    results = []

    for index, items in enumerate(groups.values(), start=1):
        latest_date = max(
            (item.get("created_at") or "" for item in items),
            default=""
        )

        results.append({
            "group_id": f"Q{index:03d}",
            "question": items[0].get("title") or items[0].get("text", ""),
            "mentions": len(items),
            "latest_date": latest_date,
            "example_urls": ";".join(
                item["url"] for item in items[:5]
            )
        })

    return sorted(
        results,
        key=lambda group: group["mentions"],
        reverse=True
    )
