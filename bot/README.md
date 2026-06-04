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

`bot/.env` を作り、以下を自分の値に置き換える（`.env` は `.gitignore` 済み）:

```dotenv
# Slack（会話 bot に必須）
SLACK_BOT_TOKEN=xoxb-your-bot-token      # OAuth & Permissions の Bot Token
SLACK_APP_TOKEN=xapp-your-app-token      # Socket Mode の App-Level Token
EITO_SLACK_USER_ID=U00000000000          # 「本人」として vault 読み取りを許可する Slack メンバーID

# vault（任意: 本人質問時に --add-dir で読ませる個人ノートのパス。未設定可）
VAULT_DIR=

# X / Twitter（R3 で X 投稿を使う場合のみ。未設定でも会話は動く）
X_API_KEY=your-x-api-key
X_API_SECRET=your-x-api-secret
X_ACCESS_TOKEN=your-x-access-token
X_ACCESS_SECRET=your-x-access-secret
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
- **頭をローカル LLM に替える**: 将来コストが気になったら、`runClaude` を Ollama 等のローカル LLM 呼び出しに差し替える（Mac mini 常駐ルート）。質は落ちる

## R3: X(Twitter) 投稿（下書き→承認→投稿）

`@サモちゃん` に X の下書きを頼み、あなたが承認したら投稿する。**本人のみ・明示承認（「投稿して」）がないと絶対に投稿しない**。X 認証情報が未設定でも R2 会話は普通に動く。

### 使い方（Slack）
1. `@サモちゃん 今日の Lexis の進捗で X の下書き作って`
2. サモちゃんがスレッドに下書きを出す（約140字・URLなし既定）
3. 直したければ「もっと〜にして」等と返す → 作り直す
4. OK なら **「投稿して」** と返す → X に投稿し、ツイートURLを返す

### X 側のセットアップ（あなたの作業）
1. サモちゃん用の **X アカウントを作成**（持たせたい名義で）
2. そのアカウントで **X 開発者アクセス**を有効化（2026年は従量課金。Premium+ なら API クレジット同梱）。支払い方法の登録が要る
3. **アプリを作成** → User authentication settings で **Read and write** を有効化
4. **API Key / API Secret**（Consumer Keys）と、そのアカウントの **Access Token / Access Secret**（Read and write）を発行
5. `bot/.env` に記入:
   - `X_API_KEY` / `X_API_SECRET` / `X_ACCESS_TOKEN` / `X_ACCESS_SECRET`
6. bot を再起動（`Ctrl+C` → `npm start`）

### コスト注意
- テキスト投稿 ≈ $0.015/件、**URL を含む投稿 ≈ $0.20/件**（2026/4 時点）。広報はテキスト中心が無難。サモちゃんは既定で URL を付けない。
