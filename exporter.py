import json
from datetime import datetime, timezone
from pathlib import Path


EXPORT_DIR = Path(__file__).with_name("exports")


def ensure_export_dir():
    EXPORT_DIR.mkdir(exist_ok=True)


def export_jsonl(posts: list[dict], filename: str | None = None) -> Path:
    ensure_export_dir()

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reddit_pains_{timestamp}.jsonl"

    path = EXPORT_DIR / filename

    with path.open("w", encoding="utf-8") as file:
        for post in posts:
            payload = {
                "reddit_id": post["reddit_id"],
                "subreddit": post["subreddit"],
                "title": post["title"],
                "body": post["body"],
                "score": post["score"],
                "num_comments": post["num_comments"],
                "pain_score": post["pain_score"],
                "url": post["permalink"],
                "created_utc": post.get("created_utc"),
            }

            file.write(
                json.dumps(
                    payload,
                    ensure_ascii=False,
                )
                + "\n"
            )

    return path


def export_markdown(posts: list[dict], filename: str | None = None) -> Path:
    ensure_export_dir()

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"reddit_pains_{timestamp}.md"

    path = EXPORT_DIR / filename

    lines = [
        "# Reddit Pain Finder Export",
        "",
        f"Exported: {datetime.now(timezone.utc).isoformat()}",
        f"Posts: {len(posts)}",
        "",
        "このファイルはReddit投稿をAI分析用に整理したものです。",
        "",
        "---",
        "",
    ]

    for index, post in enumerate(posts, start=1):
        created = ""

        if post.get("created_utc"):
            created = datetime.fromtimestamp(
                post["created_utc"],
                tz=timezone.utc,
            ).isoformat()

        body = post["body"].strip()

        lines.extend([
            f"## {index}. {post['title']}",
            "",
            f"- Subreddit: r/{post['subreddit']}",
            f"- Pain Score: {post['pain_score']}",
            f"- Reddit Score: {post['score']}",
            f"- Comments: {post['num_comments']}",
            f"- Created: {created}",
            f"- URL: {post['permalink']}",
            "",
            "### Post",
            "",
            body,
            "",
            "---",
            "",
        ])

    path.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    return path


def export_chatgpt_markdown(
    posts: list[dict],
    filename: str | None = None,
) -> Path:
    """
    ChatGPTへ添付する用途に少しコンパクト化したMarkdown。
    """
    ensure_export_dir()

    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"chatgpt_reddit_pains_{timestamp}.md"

    path = EXPORT_DIR / filename

    lines = [
        "# Reddit Pain Research Dataset",
        "",
        f"Posts: {len(posts)}",
        "",
        "目的: 以下の実際のReddit投稿から、繰り返し発生している具体的な課題、",
        "既存の手作業、時間損失、高価な既存ツールへの不満を発見する。",
        "",
        "---",
        "",
    ]

    for index, post in enumerate(posts, start=1):
        body = post["body"].strip()

        # 添付ファイルが巨大化しすぎないよう上限を設ける
        if len(body) > 3500:
            body = body[:3500] + "\n...[truncated]"

        lines.extend([
            f"## POST {index}",
            f"Subreddit: r/{post['subreddit']}",
            f"Pain Score: {post['pain_score']}",
            f"Reddit Score: {post['score']}",
            f"Comments: {post['num_comments']}",
            f"URL: {post['permalink']}",
            "",
            f"Title: {post['title']}",
            "",
            body,
            "",
            "---",
            "",
        ])

    path.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    return path
