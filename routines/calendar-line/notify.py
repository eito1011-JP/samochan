#!/usr/bin/env python3
"""今日の Google カレンダーの予定を取得して LINE にブロードキャストする。

外部の自動化サービスには一切依存しない。Google Calendar API と
LINE Messaging API を標準ライブラリの urllib で直接叩くだけ。

必要な環境変数:
  GOOGLE_CLIENT_ID            Google OAuth クライアント ID
  GOOGLE_CLIENT_SECRET        Google OAuth クライアントシークレット
  GOOGLE_REFRESH_TOKEN        カレンダー読み取り権限のリフレッシュトークン
  LINE_CHANNEL_ACCESS_TOKEN   LINE Messaging API のチャネルアクセストークン

任意の環境変数:
  GOOGLE_CALENDAR_ID          対象カレンダー（省略時 primary）

使い方:
  python3 notify.py            予定を取得して LINE に送る
  python3 notify.py --dry-run  送らずに本文だけ表示（動作確認用）
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

# 日本標準時は UTC+9 固定（サマータイムが無いので一年中ずれない）。
# ZoneInfo("Asia/Tokyo") だと実行環境に IANA タイムゾーンDB(tzdata)が
# 入っていないと落ちる。クラウドの軽量コンテナは UTC 設定で tzdata 無しの
# ことが多く、そこで「今日」が UTC 基準になると朝5時JST(=前日20時UTC)に
# 前日分の予定を取ってしまう。固定オフセットなら OS の設定に一切依存しない。
JST = timezone(timedelta(hours=9), "JST")
WEEKDAY_JP = ["月", "火", "水", "木", "金", "土", "日"]


def _require(name):
    value = os.environ.get(name)
    if not value:
        sys.exit(f"環境変数 {name} が設定されていません")
    return value


def get_access_token():
    """リフレッシュトークンからアクセストークンを取り直す。"""
    body = urllib.parse.urlencode({
        "client_id": _require("GOOGLE_CLIENT_ID"),
        "client_secret": _require("GOOGLE_CLIENT_SECRET"),
        "refresh_token": _require("GOOGLE_REFRESH_TOKEN"),
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request(
        "https://oauth2.googleapis.com/token", data=body, method="POST"
    )
    with urllib.request.urlopen(req) as res:
        return json.load(res)["access_token"]


def get_today_events(access_token):
    """今日（日本時間 0:00〜23:59）の予定を時刻順で返す。"""
    cal_id = os.environ.get("GOOGLE_CALENDAR_ID", "primary")
    now = datetime.now(JST)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = now.replace(hour=23, minute=59, second=59, microsecond=999999)

    query = urllib.parse.urlencode({
        "timeMin": start.isoformat(),
        "timeMax": end.isoformat(),
        "singleEvents": "true",   # 繰り返し予定を 1 件ずつに展開
        "orderBy": "startTime",   # API 側で時刻順に並べてもらう
        "maxResults": "50",
    })
    url = (
        f"https://www.googleapis.com/calendar/v3/calendars/"
        f"{urllib.parse.quote(cal_id)}/events?{query}"
    )
    req = urllib.request.Request(
        url, headers={"Authorization": f"Bearer {access_token}"}
    )
    with urllib.request.urlopen(req) as res:
        data = json.load(res)
    return data.get("items", []), now


def _hhmm(iso_string):
    """Google が返す日時文字列を日本時間の HH:MM にする。"""
    dt = datetime.fromisoformat(iso_string.replace("Z", "+00:00"))
    return dt.astimezone(JST).strftime("%H:%M")


def format_message(events, now):
    """LINE に送る本文を組み立てる。"""
    weekday = WEEKDAY_JP[now.weekday()]
    header = f"{now.strftime('%m/%d')}（{weekday}）\n今日の予定\n"

    if not events:
        return header + "・予定なし"

    lines = []
    for event in events:
        summary = event.get("summary", "（無題）")
        start = event.get("start", {})
        end = event.get("end", {})

        start_dt = start.get("dateTime")
        if start_dt:  # 時刻のある予定
            time_str = _hhmm(start_dt)
            end_dt = end.get("dateTime")
            if end_dt:
                time_str += "~" + _hhmm(end_dt)
        else:  # 終日の予定（dateTime ではなく date が入る）
            time_str = "終日"

        lines.append(f"・{time_str} {summary}")

    return header + "\n".join(lines)


def send_line_broadcast(message):
    """全友だちにブロードキャスト送信する。"""
    token = _require("LINE_CHANNEL_ACCESS_TOKEN")
    body = json.dumps(
        {"messages": [{"type": "text", "text": message}]}
    ).encode()
    req = urllib.request.Request(
        "https://api.line.me/v2/bot/message/broadcast",
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {token}",
        },
    )
    with urllib.request.urlopen(req) as res:
        return res.status


def main():
    dry_run = "--dry-run" in sys.argv
    try:
        access_token = get_access_token()
        events, now = get_today_events(access_token)
    except urllib.error.HTTPError as e:
        sys.exit(f"Google API エラー: HTTP {e.code}\n{e.read().decode()}")

    message = format_message(events, now)

    if dry_run:
        print(message)
        return

    try:
        status = send_line_broadcast(message)
    except urllib.error.HTTPError as e:
        sys.exit(f"LINE API エラー: HTTP {e.code}\n{e.read().decode()}")

    print(f"LINE 送信完了: HTTP {status}")
    print(message)


if __name__ == "__main__":
    main()
