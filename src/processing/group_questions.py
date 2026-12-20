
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

from collections import defaultdict


# Each category has a representative question and matching keywords.
QUESTION_CATEGORIES = {
    "Hair growth serums": {
        "question": "Which hair growth serums are worth trying?",
        "keywords": ["serum"]
    },
    "Hair growth products": {
        "question": "Which products help with hair growth?",
        "keywords": [
            "hair growth product", "products for hair growth",
            "product for hair growth", "hair growth journey",
            "make my hair grow", "hair grow faster",
            "hair growth secrets"
        ]
    },
    "Hair fall causes": {
        "question": "What causes hair fall and hair loss?",
        "keywords": [
            "cause of hair fall", "causes of hair fall",
            "reason for hair loss", "reason for losing hair",
            "why is everyone", "why am i losing hair",
            "why is my hair falling", "hair loss causes"
        ]
    },
    "Hair fall after relocation": {
        "question": "Why does hair fall increase after moving to a new place?",
        "keywords": [
            "moved to", "moving to", "after coming to",
            "water here", "relocation"
        ]
    },
    "Hair care routines": {
        "question": "Which hair care routines help reduce hair fall?",
        "keywords": [
            "hair care routine", "haircare routine",
            "hair care regimen", "daily hair care",
            "natural hair care"
        ]
    },
    "Hair fall treatments": {
        "question": "What can help manage hair fall?",
        "keywords": [
            "hair fall treatment", "treat hair loss",
            "prevent severe hairfall", "reduce hair loss",
            "cure for a hair fall", "hair fall problem"
        ]
    },
    "Hair thinning and density": {
        "question": "How can hair thinning and low hair density be addressed?",
        "keywords": [
            "hair thinning", "hair density",
            "thin hair", "thinning hair", "balding"
        ]
    },
    "Hair loss at a young age": {
        "question": "What should young people do about hair loss?",
        "keywords": [
            "teenager", "teenage", "14 year",
            "15 year", "14-year", "15-year"
        ]
    },
    "Hair product reviews": {
        "question": "What are people's experiences with hair care products?",
        "keywords": ["reviews for", "product reviews", "vedix"]
    },
}


def classify_question(text):
    text = text.lower()

    for category, details in QUESTION_CATEGORIES.items():
        if any(keyword in text for keyword in details["keywords"]):
            return category

    return "Other hair fall and growth questions"


def group_questions(discussions):
    if not discussions:
        return []

    groups = defaultdict(list)

    for item in discussions:
        text = f"{item.get('title', '')} {item.get('text', '')}"
        category = classify_question(text)
        groups[category].append(item)

    results = []

    for category, items in groups.items():
        dates = [
            item.get("created_at")
            for item in items
            if item.get("created_at")
        ]

        results.append({
            "group_id": "",
            "question": QUESTION_CATEGORIES.get(
                category,
                {"question": category}
            )["question"],
            "mentions": len(items),
            "latest_date": max(dates) if dates else "",
            "example_urls": ";".join(
                dict.fromkeys(item["url"] for item in items)
            )
        })

    results.sort(
        key=lambda group: group["mentions"],
        reverse=True
    )

    for index, group in enumerate(results, start=1):
        group["group_id"] = f"Q{index:03d}"

    return results
