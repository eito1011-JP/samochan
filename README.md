# サモちゃん ☃️

eito 専用の AI 秘書。サモエドの擬人化の女の子。
（ナルエビちゃん = エビの擬人化と同じ発想で、こちらは犬＝サモエドの擬人化）

GOROman の [nullevi03](https://github.com/GOROman/nullevi03)（ナルエビちゃん三世）と同じく、**専用の AI サービスは作らない**。Claude Code 本体＋ペルソナ＋ルーティン＋ MCP/スキルで秘書を成立させる。このリポジトリはその「正本」を git 管理するためのもの。

## いま動いているもの（R1）

**週次ダイジェスト（外部レーダー型）**

毎週月曜の朝、サモちゃんが eito の Obsidian と Lexis を読んで関心を推定し、それに合う外部の新着情報を裏取りして集め、Slack の Lexis チャンネルに投稿する。

```
[毎週月曜 9:00 JST / クラウドの /schedule ルーティン]
        │
        ├─ ① Obsidian vault を git clone/pull して直近の更新ノートを読む
        │     → 関心トピックを抽出
        ├─ ② Lexis（MCP）の直近の動きを読む → 関心に加える
        │
        ├─ ③ 関心トピックで Web 検索 → 新着を一次情報で裏取り
        │
        └─ ④ サモちゃんの声で整形 → Slack Incoming Webhook に POST
```

- Mac の電源には依存しない（クラウド実行）
- 配信は一方向（まずは読んでもらうだけ。メンション応答は R2）

## ロードマップ

| | リリース | 内容 | 土台 |
|---|---------|------|------|
| **R1** | 週次ダイジェスト | 上記。Slack に一方向投稿 | クラウド `/schedule` ルーティン |
| R2 | Slack 会話エージェント | `@サモちゃん` に応答。eito が PC を開いている間だけ稼働でよい | ローカル Claude Code（常駐不要） |
| R3 | X 広報ペルソナ | X の下書き生成 → eito 承認 → 投稿。Lexis 広報もここ | 要検討 |

## 構成

```
samochan/
├── README.md                  # これ
├── SETUP.md                   # 手動セットアップ手順 + ヘッドレス検証チェックリスト
├── persona/
│   └── samochan.md            # サモちゃんの人格（声・守ること）の正本
└── routines/
    └── weekly-digest.md       # R1 ルーティンのプロンプト正本
```

## 関連

- ペルソナ: [persona/samochan.md](persona/samochan.md)
- R1 ルーティン: [routines/weekly-digest.md](routines/weekly-digest.md)
- 参考（ナルエビちゃん）: https://github.com/GOROman/nullevi03
