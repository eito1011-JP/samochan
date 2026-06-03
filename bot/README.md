# R2: サモちゃん Slack 会話 bot ☃️

`@サモちゃん` に話しかけると、ローカルの Claude Code（あなたの Max サブスク）が
サモちゃん persona で返事をする Socket Mode bot。**PC を開いている間だけ**動けばよい。

- 公開 URL 不要（Socket Mode / `xapp-` トークン）
- 「聴く人で出し分け」: あなた本人からの時だけ vault（個人ノート）を読む。他の人からは Lexis/Web のみ
- 読み取り専用（ファイル編集・公開投稿はしない）

## 前提

- Node.js 20.6+（`--env-file` を使うため）
- ローカルに `claude`（Claude Code CLI）が入っていて、ログイン済み（Max 推奨）

## セットアップ

### 1. Slack アプリ設定（api.slack.com）

R1 の webhook で作ったアプリにそのまま足してよい。

1. **Socket Mode** を On → **App-Level Token** を発行（scope: `connections:write`）→ `xapp-...` を控える
2. **OAuth & Permissions** → Bot Token Scopes に追加: `app_mentions:read`, `chat:write`, `channels:history`（プライベート ch なら `groups:history` も）→ **Reinstall** → `xoxb-...` を控える
3. **Event Subscriptions** → On → Subscribe to bot events に `app_mention` を追加 → 保存
4. bot を対象チャンネルに招待（`/invite @サモちゃん`）

### 2. 環境変数

```bash
cd bot
cp .env.example .env
# .env を編集して xoxb- / xapp- / 自分の Slack メンバーID を入れる
```

### 3. 起動

```bash
npm install
npm start
```

`☃️ サモちゃん（R2）起動したよ。` と出れば OK。Slack で `@サモちゃん こんにちは` と話しかけてみる。

## 仕組み

```
@サモちゃん <質問>
   │ Socket Mode（app_mention）
   ▼
app.js  ── 聴いた人が本人か判定（EITO_SLACK_USER_ID）
   │       スレッド文脈を取得
   ▼
claude -p "<質問>" --append-system-prompt "<persona+状況>" \
        --allowedTools Read,Grep,Glob,WebSearch,WebFetch \
        [--add-dir <vault>  ← 本人の時だけ]
   ▼
返信をスレッドに投稿
```

## 調整ポイント

- **Lexis MCP を読ませる**: `app.js` の `READ_TOOLS` に Lexis の read 系ツール（例 `mcp__lexis__lexis_get_document`）を足す。bot を起動する環境の Claude Code に lexis MCP が設定されている必要がある
- **使用枠の保護**: 共有で叩かれすぎてあなたの Claude 枠が枯れる場合、ユーザー別の簡易レート制限を `app_mention` ハンドラに足す
- **頭をローカル LLM に替える**: 将来コストが気になったら、`askClaude` を Ollama 等のローカル LLM 呼び出しに差し替える（Mac mini 常駐ルート）。質は落ちる
