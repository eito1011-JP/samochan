# サモちゃん ☃️

eito 専用の AI 秘書。サモエドの擬人化の女の子。
（ナルエビちゃん = エビの擬人化と同じ発想で、こちらは犬＝サモエドの擬人化）

GOROman の [nullevi03](https://github.com/GOROman/nullevi03)（ナルエビちゃん三世）と同じく、**専用の AI サービスは作らない**。Claude Code 本体＋ペルソナ＋ルーティン＋ MCP/スキルで秘書を成立させる。このリポジトリはその「正本」を git 管理するためのもの。

## いま動いているもの（R1）

**毎日ダイジェスト（外部レーダー型 / Life is beautiful 風）**

毎朝、サモちゃんが eito の Obsidian と Lexis を読んで関心を推定し（＋常設の広いトピック）、それに合う外部の新着情報を裏取りして集め、中島聡「週刊 Life is beautiful」のように「なぜ重要か」を解説して、Slack の Lexis チャンネルに投稿する。

```
[毎朝 9:00 JST / 毎日 / クラウドの /schedule ルーティン]
        │
        ├─ ① Obsidian vault を git clone/pull して直近の更新ノートを読む
        │     → 関心トピックを抽出（＋常設トピックを足す）
        ├─ ② Lexis（MCP）の直近の動きを読む → 関心に加える
        │
        ├─ ③ 関心トピックで Web 検索 → 直近24-48hの新着を一次情報で裏取り
        │     （前日送ったものは繰り返さない）
        │
        └─ ④ 「なぜ重要か」を解説 → サモちゃんの声で整形 → Slack に POST
```

- Mac の電源には依存しない（クラウド実行）
- 配信は一方向（まずは読んでもらうだけ。メンション応答は R2）
- 関心スコープ: Obsidian/Lexis を最優先に、DevOps・AIロボティクス・AI×医療/創薬・ラグジュアリー×AI（アジア版LVMH 構想）・テック全般まで（詳細は routine 参照）

## ロードマップ

| | リリース | 内容 | 土台 |
|---|---------|------|------|
| **R1** ✅稼働 | 毎日ダイジェスト | 毎朝9:07 JST に Slack へ一方向投稿 | クラウド `/schedule` ルーティン |
| **R2** 🚧scaffold | Slack 会話エージェント | `@サモちゃん` に応答。PC を開いている間だけ稼働でよい。聴く人で出し分け（本人=vault可 / 他者=Lexis・Webのみ）。頭は当面 Claude Code（サブスク）、将来コスト次第で Mac mini＋ローカルLLMに逃がせる | ローカル Claude Code（[bot/](bot/)） |
| **R3** 🚧scaffold | X 広報ペルソナ | `@サモちゃん` に X 下書きを頼む → eito が「投稿して」で承認 → X API で投稿（本人のみ・明示承認）。Lexis 広報。R2 bot に統合 | ローカル bot（[bot/](bot/)） + X API |

## 構成

```
samochan/
├── README.md                  # これ
├── SETUP.md                   # 手動セットアップ手順 + ヘッドレス検証チェックリスト
├── persona/
│   └── samochan.md            # サモちゃんの人格（声・守ること）の正本
├── routines/
│   └── daily-digest.md        # R1 ルーティンのプロンプト正本
└── bot/                       # R2 会話 bot（Socket Mode + ローカル Claude Code）
    ├── app.js
    ├── package.json
    └── README.md
```

## 関連

- ペルソナ: [persona/samochan.md](persona/samochan.md)
- R1 ルーティン: [routines/daily-digest.md](routines/daily-digest.md)
- R2 会話 bot: [bot/README.md](bot/README.md)
- 参考（ナルエビちゃん）: https://github.com/GOROman/nullevi03
