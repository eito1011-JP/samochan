# calendar-line-notifier

今日の Google カレンダーの予定を取得して、LINE に毎朝ブロードキャストする。

元は外部の自動化サービス上のワークフローだったものを、外部サービスに依存しない
形に作り直したもの。Google Calendar API と LINE Messaging API を、Python の
標準ライブラリだけで直接叩く（pip での追加インストールは不要）。元ワークフローに
あった GPT での整形ステップは、スクリプト側の整形で置き換えて丸ごと削除した。

## ファイル

- `notify.py` … 本体。予定取得 → 整形 → LINE 送信。
- `get_refresh_token.py` … Google のリフレッシュトークンを最初の 1 回だけ取る補助。
- `run.sh` … `.env` を読み込んで `notify.py` を動かすラッパー。
- `.env.example` … 設定のひな型。`.env` にコピーして使う。

## 準備

### 1. Google 側

1. Google Cloud Console でプロジェクトを作り、「Google Calendar API」を有効化。
2. 「OAuth クライアント ID」を作成（種類は **デスクトップ**）。
   出てきた client_id / client_secret を控える。
3. リフレッシュトークンを取得:

   ```bash
   GOOGLE_CLIENT_ID=xxxx GOOGLE_CLIENT_SECRET=yyyy python3 get_refresh_token.py
   ```

   ブラウザで同意すると、リフレッシュトークンが表示される。

### 2. LINE 側

LINE Developers で Messaging API チャネルを作り、チャネルアクセストークンを発行する
（元ワークフローで使っていたものがあればそのまま使える）。

### 3. 設定ファイル

```bash
cp .env.example .env
# .env に 4 つの値を埋める
```

## 動作確認

送らずに本文だけ表示:

```bash
./run.sh --dry-run
```

実際に LINE へ送る:

```bash
./run.sh
```

## 毎朝の自動実行

⚠️ **いまの毎朝のルーティンは、このスクリプトを使っていない。** 実際の `/schedule`
ルーティン「今日の予定をLINEに通知」は Google カレンダーの **MCP** で予定を取る方式。
スケジュール・運用・直したバグの経緯は正本 [`../calendar-line.md`](../calendar-line.md) を参照。

この `notify.py` は MCP を使わず OAuth で API を直接叩く**スタンドアロンの別ルート**。
MCP 方式をやめて自己完結させたくなったときの切り替え先として残してある。

- ローカルで試すだけなら `.env` を置いて `./run.sh --dry-run`。
- ルーティンをこの方式に切り替えるなら、4 つの値（Google 3 つ + LINE 1 つ）を
  クラウド側はローカルの `.env` を読めないのでルーティンのシークレットとして渡す。
