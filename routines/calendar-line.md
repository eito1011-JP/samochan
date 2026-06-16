# ルーティン: 今日のカレンダーを毎朝 LINE に送る

> これは `/schedule` リモートルーティンの**正本ドキュメント**。実際に動いているルーティンの中身（プロンプト本文）を編集したら、ここも合わせて直す。

## いま実際に動いている形（これが正）

- **ルーティン名**: 「今日の予定をLINEに通知」（`/schedule` のクラウド定期実行）
- **スケジュール**: 毎朝 5:00 JST（cron `0 20 * * *` UTC）= 毎日（月〜日）
  - `/schedule` の cron は **UTC** 解釈。5:00 JST は UTC だと前日 20:00 なので `0 20 * * *`。
  - daily-digest が `0 0 * * *` UTC = 9:00 JST なのと同じ考え方。
- **モデル**: sonnet-4-6（予定を取って整形して送るだけなので軽い）
- **予定の取得**: Google カレンダーの **MCP（`list_events`）** を直接使う。
  - ⚠️ ルーティンは下の `calendar-line/notify.py` を**使っていない**。`notify.py` は OAuth リフレッシュトークンで直接 API を叩く別ルート（後述）で、いまのルーティンとは別物。
- **配信先**: LINE Messaging API のブロードキャスト（`api.line.me` に直接 POST）。本文を python で組み立てて送る。
- **認証**: Google カレンダーはルーティンに繋いだ MCP コネクタ。LINE のチャネルアクセストークンはプロンプト本文に直書き（シークレット運用に直すなら別途）。

---

## 直したバグ（2026-06-16〜17）

**症状**: 朝5時に届く通知の中身が「前日」のカレンダーだった。

**原因**: 朝 **5:00 JST は UTC だとまだ前日の 20:00**。ルーティンは「今日が何日か」を AI にその場で判断させていたが、クラウドの箱の時計は UTC なので、AI が `date` を見て「今日 = 前日」と判断し、前日の予定を取っていた。「日本時間で判断して」と**文章でお願いするだけでは、AI が時計の値に引っ張られて直らなかった**。

**修正**: ルーティンのプロンプトに、「今日」を**お願いではなく計算で確定する**ステップを入れた。最初に必ず次の python を実行し、出てきた値だけを「今日」として使う（箱が UTC でも日本時間でずれない）:

```python
from datetime import datetime, timezone, timedelta
JST = timezone(timedelta(hours=9))   # 日本はサマータイム無しなので固定+9で一年中正確
n = datetime.now(JST)
# DATE / HEADER / TIME_MIN(00:00:00+09:00) / TIME_MAX(23:59:59+09:00) を出力
```

`list_events` の timeMin / timeMax もこの計算結果（日本時間の 00:00〜23:59）を渡す。これで UTC の日付や `date` の素の出力に左右されない。

> 参考: 最初は `notify.py` 側の「今日」の計算を UTC+9 固定に直して PR を出したが、**実際のルーティンは `notify.py` を呼んでいなかった**ので朝の通知は変わらなかった。直すべきは「登録されているルーティンのプロンプト」の方だった、というのが今回の学び。

---

## ルーティンプロンプト本文

`/schedule` に登録されている本文の要点（実物が正。ここは写し）:

```
毎朝、日本時間（Asia/Tokyo）の「今日」の Google カレンダーの予定を読んで、LINE に送る。

1. 最初に必ず python で JST の「今日」を計算する（DATE / HEADER / TIME_MIN / TIME_MAX）。
   UTC の日付や date の素の出力で上書きしない。
2. Google カレンダー（MCP, list_events）で、timeMin=TIME_MIN / timeMax=TIME_MAX /
   timeZone=Asia/Tokyo / singleEvents=true / 開始の早い順 で今日の予定を取る。
3. 本文を組む:
   MM/DD（曜日）
   今日の予定
   ・HH:MM~HH:MM 予定名
   （終日は「・終日 予定名」、無ければ「・予定なし」）
4. LINE のブロードキャストで送る（本文に改行があるので python で JSON を組む）。
   POST https://api.line.me/v2/bot/message/broadcast / LINE_CHANNEL_ACCESS_TOKEN は本文に記載。
5. HTTP ステータスと送った本文（どの日付で取ったかも）を報告して終了。
```

---

## おまけ: `notify.py`（いまは未使用の別ルート）

`calendar-line/notify.py` は、MCP を使わず Google OAuth のリフレッシュトークンで
Calendar API を直接叩いて LINE に送る**スタンドアロン版**。標準ライブラリだけで動く。
こちらも「今日」は UTC+9 固定で計算しているのでズレない。

いまのルーティンは MCP 方式なのでこのスクリプトは動かしていないが、
MCP コネクタをやめて完全に自己完結させたくなったら、このルートに切り替えられる。
その場合は Google の `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` / `GOOGLE_REFRESH_TOKEN`
と `LINE_CHANNEL_ACCESS_TOKEN` をルーティンのシークレットとして渡す必要がある。
使い方は [`calendar-line/README.md`](calendar-line/README.md) 参照。
