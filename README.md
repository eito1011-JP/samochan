<p align="center">
  <img src="assets/samochan.png" alt="サモちゃん" width="220">
</p>

<h1 align="center">サモちゃん ☃️</h1>

<p align="center">
  専用の AI サービスを作らない。<br>
  <b>Claude Code ＋ 人格 ＋ 習慣（ルーティン）</b>だけで成立させる AI 秘書。
</p>

<p align="center"><i>An AI secretary built without a dedicated app — just Claude Code, a persona, and a few routines.</i></p>

---

サモちゃんは、サモエド（犬）の擬人化の女の子をペルソナにした **AI 秘書**です。

新しいアプリやサーバーを立てるのではなく、**Claude Code 本体 ＋ 人格定義 ＋ 定期実行ルーティン ＋ MCP/スキル**を組み合わせるだけで秘書として動きます。AI コーディングエージェントに「人格」と「習慣」を与えれば、それがそのまま秘書になる——というのがこのリポジトリで試していることです。

GOROman さんの [nullevi03](https://github.com/GOROman/nullevi03)（エビの擬人化「ナルエビちゃん」）と同じ発想で、あちらがエビなら、こちらは犬。

> 📝 これは作者個人用の構成を公開した**実例**です。そのまま動かす完成パッケージではなく、「自分用の AI 秘書をどう組み立てるか」の参考としてどうぞ。中身（人格・ルーティン・bot）を自分用に書き換えて使うことを想定しています。

## できること

### ☀️ 毎日ダイジェスト ｜ 稼働中

毎朝、あなたの関心に合う「まだ知らない外部の新着情報」を集め、ニュースを並べるだけでなく **「なぜ重要か・ちょっと先の視点」** を一言添えて Slack に届けます（中島聡「週刊 Life is beautiful」のイメージ）。

- **PC に依存しない** — クラウドの定期実行（`/schedule`）で毎朝動く
- **関心は動的に推定** — 固定のキーワードリストではなく、あなたのノートの最新の話題から毎回拾い直す
- **裏取りしてから話す** — 一次情報で確認できた事実だけを載せる。推測の数値・日付は出さない

### 💬 Slack 会話 ｜ 開発中

`@サモちゃん` と話しかけると、ローカルの Claude Code がサモちゃんの人格で応答します。読み取り専用で、**相手によって参照範囲を出し分け**（本人＝個人ノートも参照可 / 他の人＝公開情報のみ）。

### 📣 X 投稿の下書き ｜ 開発中

`@サモちゃん 下書き作って` → 内容を確認 → **「投稿して」と承認したものだけ** X に投稿します。自分から勝手に公開はしません。

## 仕組み（毎日ダイジェスト）

```
[毎朝 9:00 JST ｜ クラウドの /schedule ルーティン]
        │
        ├─ ① 自分のノート（Obsidian / Lexis）の直近の更新を読む
        │        → いま関心のあるトピックを推定
        │
        ├─ ② 関心トピックで Web 検索 → 直近 24〜48h の新着を一次情報で裏取り
        │        （前日に送った話題は繰り返さない）
        │
        └─ ③ 「なぜ重要か」を解説 → サモちゃんの声に整えて Slack へ投稿
```

## セットアップ

- 毎日ダイジェスト（クラウド定期実行）… [SETUP.md](SETUP.md)
- Slack 会話 ／ X 投稿 bot（ローカル実行）… [bot/README.md](bot/README.md)

## リポジトリ構成

```
samochan/
├── persona/
│   └── samochan.md       # 人格（声・守ること）の正本。全機能がここの声を使う
├── routines/
│   └── daily-digest.md   # 毎日ダイジェストのプロンプト正本
├── bot/                  # Slack 会話 ＋ X 投稿 bot（Socket Mode + ローカル Claude Code）
└── SETUP.md              # セットアップ手順
```

人格やルーティンを差し替えれば、自分専用の秘書として組み替えられます。まずは [`persona/samochan.md`](persona/samochan.md) と [`routines/daily-digest.md`](routines/daily-digest.md) を覗いてみてください。

## 元ネタ・参考

- [nullevi03 / ナルエビちゃん](https://github.com/GOROman/nullevi03)（GOROman）— 「専用 AI サービスを作らない秘書」の発想の元
