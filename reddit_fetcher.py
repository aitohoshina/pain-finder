import os

import praw
from dotenv import load_dotenv

from scoring import calculate_pain_score


load_dotenv()


DEFAULT_SUBREDDITS = [
    "smallbusiness",
    "SideProject",
    "productivity",
    "SaaS",
    "Entrepreneur",
    "freelance",
]

DEFAULT_QUERIES = [
    '"hate doing"',
    '"I wish there was a tool"',
    '"there has to be a better way"',
    'manually',
    '"waste of time"',
    '"takes me hours"',
    '"every week" manually',
    '"every day" manually',
    '"copy paste"',
    'spreadsheet manually',
    '"looking for a tool"',
    '"does anyone know a tool"',
    '"how do you automate"',
    '"alternative to" expensive',
    '"too expensive"',
]


def create_reddit_client():
    client_id = os.getenv("REDDIT_CLIENT_ID")
    client_secret = os.getenv("REDDIT_CLIENT_SECRET")
    user_agent = os.getenv("REDDIT_USER_AGENT")

    missing = []

    if not client_id:
        missing.append("REDDIT_CLIENT_ID")

    if not client_secret:
        missing.append("REDDIT_CLIENT_SECRET")

    if not user_agent:
        missing.append("REDDIT_USER_AGENT")

    if missing:
        raise RuntimeError(
            "Missing environment variables: "
            + ", ".join(missing)
            + ". Check your .env file."
        )

    return praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
    )


def fetch_posts(
    subreddits: list[str] | None = None,
    queries: list[str] | None = None,
    time_filter: str = "year",
    limit_per_query: int = 50,
    min_body_length: int = 80,
) -> list[dict]:

    reddit = create_reddit_client()

    subreddits = subreddits or DEFAULT_SUBREDDITS
    queries = queries or DEFAULT_QUERIES

    subreddit_expression = "+".join(subreddits)
    subreddit = reddit.subreddit(subreddit_expression)

    collected = {}

    print()
    print("Redditから投稿を収集中...")
    print(f"Subreddits: {subreddit_expression}")
    print(f"Queries: {len(queries)}")
    print()

    for index, query in enumerate(queries, start=1):
        print(f"[{index}/{len(queries)}] {query}")

        try:
            results = subreddit.search(
                query,
                sort="relevance",
                time_filter=time_filter,
                limit=limit_per_query,
            )
        except Exception as error:
            print(f"  ⚠️ Search failed: {error}")
            continue

        query_count = 0

        for post in results:
            body = post.selftext or ""

            if body in {"[removed]", "[deleted]"}:
                continue

            # タイトルだけでもPainが明確なケースはあるが、
            # 今回は分析用データの質を優先して本文のある投稿を中心にする。
            if len(body.strip()) < min_body_length:
                continue

            reddit_id = post.id

            item = {
                "reddit_id": reddit_id,
                "subreddit": str(post.subreddit),
                "title": post.title or "",
                "body": body.strip(),
                "score": int(post.score or 0),
                "num_comments": int(post.num_comments or 0),
                "permalink": f"https://www.reddit.com{post.permalink}",
                "created_utc": float(post.created_utc),
                "author": str(post.author) if post.author else None,
                "matched_queries": [query],
            }

            item["pain_score"] = calculate_pain_score(item)

            if reddit_id in collected:
                if query not in collected[reddit_id]["matched_queries"]:
                    collected[reddit_id]["matched_queries"].append(query)

                # 最新メトリクスで更新
                collected[reddit_id]["score"] = item["score"]
                collected[reddit_id]["num_comments"] = item["num_comments"]
                collected[reddit_id]["pain_score"] = calculate_pain_score(
                    collected[reddit_id]
                )
            else:
                collected[reddit_id] = item
                query_count += 1

        print(f"  New unique matches in this query: {query_count}")

    posts = list(collected.values())

    posts.sort(
        key=lambda item: item["pain_score"],
        reverse=True,
    )

    print()
    print(f"収集完了: {len(posts)} unique posts")

    return posts
