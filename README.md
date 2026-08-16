
# Reddit Pain Finder

自分のPC上で動く、Redditの課題・不満を収集して保存するためのローカルPythonツールです。

OpenAI APIは使いません。

## 1. セットアップ

```bash
uv sync
```

`.env.example` をコピーします。

```bash
cp .env.example .env
```

`.env` にRedditの認証情報を入れます。

```env
REDDIT_CLIENT_ID=...
REDDIT_CLIENT_SECRET=...
REDDIT_USER_AGENT=script:reddit_pain_finder:v1.0 (by /u/your_username)
```

## 2. 実行

```bash
uv run python main.py
```

デフォルトでは以下を検索します。

- smallbusiness
- SideProject
- productivity
- SaaS
- Entrepreneur
- freelance

## 3. ニッチを指定

```bash
uv run python main.py \
  --subreddits "videoediting,editors,freelance"
```

不動産:

```bash
uv run python main.py \
  --subreddits "realestateinvesting,realtors,Landlord"
```

EC:

```bash
uv run python main.py \
  --subreddits "shopify,ecommerce,smallbusiness"
```

## 4. 最近1か月だけ

```bash
uv run python main.py --time month
```

## 5. より大量に取得

```bash
uv run python main.py \
  --limit-per-query 100 \
  --export-limit 500
```

## 6. 出力

`exports/` に3種類生成されます。

- `reddit_pains_*.jsonl`
  - 機械処理用
- `reddit_pains_*.md`
  - 人間が確認する用
- `chatgpt_reddit_pains_*.md`
  - ChatGPTへ添付する用

## ChatGPTへ添付した後のおすすめ指示

以下の観点で分析してください。

1. 複数ユーザーが繰り返し言及している課題をクラスタリング
2. 「今すでに手作業で時間を使っている」課題を優先
3. 毎日・毎週発生する課題を優先
4. 高価な既存ツールへの不満がある課題を優先
5. 1人で1〜2週間でMVPを作れるものに限定
6. 単なる愚痴や一時的なバグは除外
7. 最も有望なアイデア5件について以下を出す
   - ターゲット
   - 課題
   - 現在の回避策
   - なぜお金を払う可能性があるか
   - MVP
   - 想定価格
   - 元Reddit URL
   - 競合調査で次に確認すべきこと
