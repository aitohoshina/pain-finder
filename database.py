import sqlite3
from pathlib import Path
from typing import Iterable

DB_PATH = Path(__file__).with_name("reddit_posts.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reddit_id TEXT NOT NULL UNIQUE,
                subreddit TEXT NOT NULL,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                score INTEGER NOT NULL DEFAULT 0,
                num_comments INTEGER NOT NULL DEFAULT 0,
                permalink TEXT NOT NULL,
                created_utc REAL,
                author TEXT,
                fetched_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                pain_score REAL NOT NULL DEFAULT 0
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_posts_subreddit
            ON posts(subreddit)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_posts_pain_score
            ON posts(pain_score DESC)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_posts_created_utc
            ON posts(created_utc DESC)
        """)


def save_posts(posts: Iterable[dict]) -> int:
    new_count = 0

    with get_connection() as conn:
        for post in posts:
            cursor = conn.execute("""
                INSERT OR IGNORE INTO posts (
                    reddit_id,
                    subreddit,
                    title,
                    body,
                    score,
                    num_comments,
                    permalink,
                    created_utc,
                    author,
                    pain_score
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                post["reddit_id"],
                post["subreddit"],
                post["title"],
                post["body"],
                post.get("score", 0),
                post.get("num_comments", 0),
                post["permalink"],
                post.get("created_utc"),
                post.get("author"),
                post.get("pain_score", 0),
            ))

            if cursor.rowcount > 0:
                new_count += 1

    return new_count


def update_post_metrics(posts: Iterable[dict]) -> None:
    """
    既存投稿について score / comments / pain_score を最新値へ更新。
    """
    with get_connection() as conn:
        for post in posts:
            conn.execute("""
                UPDATE posts
                SET
                    score = ?,
                    num_comments = ?,
                    pain_score = ?
                WHERE reddit_id = ?
            """, (
                post.get("score", 0),
                post.get("num_comments", 0),
                post.get("pain_score", 0),
                post["reddit_id"],
            ))


def get_top_posts(
    limit: int = 300,
    min_pain_score: float = 0,
    subreddit: str | None = None,
) -> list[dict]:
    with get_connection() as conn:
        if subreddit:
            rows = conn.execute("""
                SELECT *
                FROM posts
                WHERE pain_score >= ?
                  AND lower(subreddit) = lower(?)
                ORDER BY pain_score DESC, num_comments DESC, score DESC
                LIMIT ?
            """, (
                min_pain_score,
                subreddit,
                limit,
            )).fetchall()
        else:
            rows = conn.execute("""
                SELECT *
                FROM posts
                WHERE pain_score >= ?
                ORDER BY pain_score DESC, num_comments DESC, score DESC
                LIMIT ?
            """, (
                min_pain_score,
                limit,
            )).fetchall()

    return [dict(row) for row in rows]


def get_all_posts() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM posts
            ORDER BY created_utc DESC
        """).fetchall()

    return [dict(row) for row in rows]


def print_db_stats():
    with get_connection() as conn:
        total = conn.execute(
            "SELECT COUNT(*) FROM posts"
        ).fetchone()[0]

        avg_score = conn.execute(
            "SELECT COALESCE(AVG(pain_score), 0) FROM posts"
        ).fetchone()[0]

        max_score = conn.execute(
            "SELECT COALESCE(MAX(pain_score), 0) FROM posts"
        ).fetchone()[0]

    print()
    print("SQLite:")
    print(f"  Total posts: {total}")
    print(f"  Average pain score: {avg_score:.1f}")
    print(f"  Max pain score: {max_score:.1f}")
