# セットアップ手順

R1（週次ダイジェスト）を動かすまでの手順。eito が手動でやることと、Claude Code 側でやることを分ける。

## 前提の整理

このルーティンはクラウドで**ヘッドレス**実行される。funding-radar の検証（2026-06-02）で分かっているヘッドレスの制約:

- ✅ Web 検索・裏取りは動く
- ✅ Google カレンダー書き込みは動く
- ❌ Gmail は下書き作成のみ（送信不可）
- ⚠️ 対話認証系の MCP（Slack MCP, obsidian-vault MCP など）は**ヘッドレスで使えない可能性が高い**

→ だから R1 は、ローカル MCP に依存しない作りにする:
- **vault の読み取り** = ローカルの obsidian MCP ではなく **git clone**（`github.com/eito1011-JP/work`）で読む
- **Slack 投稿** = Slack MCP ではなく **Incoming Webhook（ただの HTTPS POST）**で出す

この2点が本当にヘッドレスで動くかは、登録前に**実機テスト**で確かめる（下記チェックリスト）。

---

## 1. eito が手動でやること

### (a) Slack Incoming Webhook を作る

1. Slack の Lexis ワークスペースで Incoming Webhook を作成（Slack App → Incoming Webhooks → Add New Webhook to Workspace）。
2. 投稿先チャンネルを **Lexis チャンネル**に指定。
3. 発行された Webhook URL（`https://hooks.slack.com/services/...`）を控える。これは**シークレット**。リポジトリにコミットしない。
4. → この URL をルーティンのシークレット `SLACK_WEBHOOK_URL` として登録する（手順 2）。

### (b) vault リポジトリへの読み取りアクセス

- vault は private リポジトリ `github.com/eito1011-JP/work`。
- クラウドルーティンが clone するには GitHub の read 権限（PAT など）が要る。ルーティン環境が GitHub 認証を持てるか要確認（チェックリスト②）。

### (c) GitHub にリポジトリを作る（このリポの push 先）

- `samochan` をリモートに上げる場合のみ。ローカルだけで運用するなら不要。

---

## 2. Claude Code 側でやること（`/schedule`）

`routines/daily-digest.md` の「ルーティンプロンプト本文」を、`/schedule` でリモートルーティンとして登録する。

- スケジュール: `0 0 * * *`（UTC）= 毎朝 9:00 JST（毎日）
- モデル: sonnet-4-6
- シークレット: `SLACK_WEBHOOK_URL`（手順 1a の URL）
- ペルソナ本文（persona/samochan.md の声・守ること）をプロンプトに埋め込む

---

## 3. 登録前のヘッドレス検証チェックリスト（重要）

funding-radar と同様、**いきなり本番登録せず**、まず1回テスト実行して以下を確かめる。

- [ ] ① **Slack Webhook に POST できるか** — ルーティンから `SLACK_WEBHOOK_URL` に test メッセージを POST し、Lexis チャンネルに届くか
- [ ] ② **vault を clone/read できるか** — ヘッドレスで `github.com/eito1011-JP/work` を clone し、直近更新ノートを読めるか（GitHub 認証が要るかをここで確定）
- [ ] ③ **lexis MCP がヘッドレスで使えるか** — 使えなければ R1 は vault 読み取りのみで成立させ、Lexis 分は R2 以降に回す
- [ ] ④ **裏取り Web 検索が機能するか** — funding-radar 実績ありなので ◎ の見込み

### 検証結果（記入する）

| # | 項目 | 結果 | メモ |
|---|------|------|------|
| ① | Slack Webhook POST | ✅ 2026-06-04 | ローカルから curl POST → HTTP 200 / `ok`。Lexis ch に着弾確認 |
| ② | vault clone/read | 未検証 | 私有リポ。ヘッドレスは GitHub PAT をルーティンシークレットに要する見込み |
| ③ | lexis MCP headless | 未検証 | 落ちたら R1 は vault 読みのみで成立させ Lexis 分は R2 へ |
| ④ | Web 裏取り | ✅（先例） | funding-radar で実績あり |

→ ① と ② が両方 ✅ になって初めて、R1 をクラウドで完結できる。
→ もし ② がどうしてもヘッドレスで無理なら、フォールバックとして「ローカル launchd で週1実行（Mac が起きている時）」に切り替える。
