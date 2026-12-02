from collections import Counter


def analyze(tokens: list[dict]) -> dict:
    counts = Counter(
        token["language"]
        for token in tokens
        if token["language"] not in {"other", "punctuation", "unknown", "ambiguous"}
    )
    total = sum(counts.values())
    distribution = {
        language: round(count / total * 100, 2)
        for language, count in counts.items()
    } if total else {}

    languages = list(counts.keys())
    dominant = counts.most_common(1)[0][0] if counts else None
    switch_points = []
    for index in range(1, len(tokens)):
        previous = tokens[index - 1]["language"]
        current = tokens[index]["language"]
        if previous not in {"other", "punctuation", "unknown", "ambiguous"} and current not in {"other", "punctuation", "unknown", "ambiguous"}:
            if previous != current:
                switch_points.append(index)

    return {
        "detected_languages": languages,
        "dominant_language": dominant,
        "is_code_switched": len(languages) > 1,
        "switch_points": switch_points,
        "language_distribution": distribution,
        "unknown_count": sum(token["language"] == "unknown" for token in tokens),
        "ambiguous_count": sum(token["language"] == "ambiguous" for token in tokens),
    }
