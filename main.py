import argparse

from database import (
    get_top_posts,
    init_db,
    print_db_stats,
    save_posts,
    update_post_metrics,
)
from exporter import (
    export_chatgpt_markdown,
    export_jsonl,
    export_markdown,
)
from reddit_fetcher import (
    DEFAULT_SUBREDDITS,
    fetch_posts,
)


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Collect Reddit pain points, save them to SQLite, "
            "rank them without AI, and export them for ChatGPT analysis."
        )
    )

    parser.add_argument(
        "--subreddits",
        type=str,
        default=",".join(DEFAULT_SUBREDDITS),
        help=(
            "Comma-separated subreddit list. "
            "Example: smallbusiness,SaaS,freelance"
        ),
    )

    parser.add_argument(
        "--time",
        choices=[
            "hour",
            "day",
            "week",
            "month",
            "year",
            "all",
        ],
        default="year",
        help="Reddit search time_filter.",
    )

    parser.add_argument(
        "--limit-per-query",
        type=int,
        default=50,
        help="Maximum Reddit results per search query.",
    )

    parser.add_argument(
        "--export-limit",
        type=int,
        default=300,
        help="Number of top pain posts to export.",
    )

    parser.add_argument(
        "--min-pain-score",
        type=float,
        default=0,
        help="Minimum local pain score required for export.",
    )

    return parser.parse_args()


def main():
    args = parse_args()

    init_db()

    subreddits = [
        item.strip()
        for item in args.subreddits.split(",")
        if item.strip()
    ]

    posts = fetch_posts(
        subreddits=subreddits,
        time_filter=args.time,
        limit_per_query=args.limit_per_query,
    )

    if not posts:
        print("対象投稿が見つかりませんでした。")
        return

    new_count = save_posts(posts)
    update_post_metrics(posts)

    print()
    print(f"SQLite新規保存: {new_count}件")

    print_db_stats()

    top_posts = get_top_posts(
        limit=args.export_limit,
        min_pain_score=args.min_pain_score,
    )

    if not top_posts:
        print("エクスポート対象がありません。")
        return

    jsonl_path = export_jsonl(top_posts)
    markdown_path = export_markdown(top_posts)
    chatgpt_path = export_chatgpt_markdown(top_posts)

    print()
    print("Export completed:")
    print(f"  JSONL:   {jsonl_path}")
    print(f"  Markdown:{markdown_path}")
    print(f"  ChatGPT: {chatgpt_path}")

    print()
    print(
        "ChatGPTへ添付するなら "
        f"{chatgpt_path.name} が一番使いやすいです。"
    )


if __name__ == "__main__":
    main()
