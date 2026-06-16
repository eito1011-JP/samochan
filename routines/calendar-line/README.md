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

このスクリプト自体はスケジュールを持たない。トリガーと運用は samochan のルーティン
正本 [`../calendar-line.md`](../calendar-line.md) にまとめてある（スケジュール・UTC の
扱い・配信経路の確認事項・`/schedule` への登録手順）。直す時はそちらを正とする。

- 毎朝 5:00 JST に `/schedule`（Claude Code のクラウド定期実行）で動かす。
- クラウド側はローカルの `.env` を読めないので、4 つの値はルーティンのシークレットとして渡す。
- ローカルで試すだけなら `.env` を置いて `./run.sh --dry-run`。
