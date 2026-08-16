import re


PAIN_PATTERNS = {
    "manual_work": [
        r"\bmanually\b",
        r"\bmanual process\b",
        r"\bby hand\b",
        r"\bcopy(?:ing)? and paste\b",
        r"\bcopy paste\b",
        r"\bspreadsheet\b",
        r"\bexcel\b",
        r"\bgoogle sheets?\b",
    ],
    "time_waste": [
        r"\bwaste of time\b",
        r"\btime[- ]consuming\b",
        r"\btakes? (?:me )?(?:hours?|forever)\b",
        r"\bspend(?:ing)? hours?\b",
        r"\bevery day i (?:have to|need to)\b",
        r"\bevery week i (?:have to|need to)\b",
        r"\bevery month i (?:have to|need to)\b",
    ],
    "frustration": [
        r"\bi hate\b",
        r"\bfrustrat(?:ed|ing)\b",
        r"\bannoy(?:ed|ing)\b",
        r"\bthis sucks\b",
        r"\bpain in the ass\b",
        r"\bnightmare\b",
        r"\btedious\b",
    ],
    "tool_demand": [
        r"\bi wish there was\b",
        r"\bthere has to be a better way\b",
        r"\blooking for (?:a )?tool\b",
        r"\bdoes anyone know (?:a )?tool\b",
        r"\bneed (?:a )?tool\b",
        r"\bhow do you automate\b",
        r"\bautomate this\b",
        r"\balternative to\b",
    ],
    "pricing_pain": [
        r"\btoo expensive\b",
        r"\boverpriced\b",
        r"\bnot worth\b",
        r"\bsubscription\b",
        r"\bpricing\b",
        r"\bprice increase\b",
    ],
}


def count_pattern_hits(text: str) -> tuple[int, dict[str, int]]:
    text_lower = text.lower()
    breakdown = {}
    total = 0

    for category, patterns in PAIN_PATTERNS.items():
        hits = 0

        for pattern in patterns:
            if re.search(pattern, text_lower):
                hits += 1

        breakdown[category] = hits
        total += hits

    return total, breakdown


def calculate_pain_score(post: dict) -> float:
    """
    AIなしの簡易ランキング用。
    100点満点ではなく、比較用の相対スコア。
    """
    text = f"{post.get('title', '')}\n{post.get('body', '')}"

    keyword_hits, breakdown = count_pattern_hits(text)

    reddit_score = max(0, post.get("score", 0))
    num_comments = max(0, post.get("num_comments", 0))

    engagement_score = min(reddit_score, 200) * 0.08
    discussion_score = min(num_comments, 100) * 0.18
    keyword_score = keyword_hits * 8

    # 「実際に手作業」「時間損失」「ツール需要」は特に強く評価
    bonus = (
        breakdown["manual_work"] * 5
        + breakdown["time_waste"] * 7
        + breakdown["tool_demand"] * 7
        + breakdown["pricing_pain"] * 4
        + breakdown["frustration"] * 3
    )

    # 本文が具体的に長い投稿を少し優遇
    body_length = len(post.get("body", ""))
    detail_bonus = min(body_length / 500, 4)

    return round(
        engagement_score
        + discussion_score
        + keyword_score
        + bonus
        + detail_bonus,
        2,
    )
