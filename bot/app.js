// R2: @サモちゃん に応答する Socket Mode bot
//
// Slack の app_mention を受け、ローカルの Claude Code（= あなたの Max サブスク）を
// サモちゃん persona で起動して返信する。PC を開いている間だけ動けばよい。
//
// 「聴く人で出し分け」: あなた本人（EITO_SLACK_USER_ID）からの時だけ vault を読む。
// 他の人（小笠原さん等）からの時は vault を読まず Lexis/Web のみ＝個人ノートの漏洩を防ぐ。

const { App } = require('@slack/bolt');
const { execFile } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

const PERSONA = fs.readFileSync(path.join(__dirname, '..', 'persona', 'samochan.md'), 'utf8');
const VAULT_DIR = process.env.VAULT_DIR || '/Users/eito/my vault/work';
const OWNER_ID = process.env.EITO_SLACK_USER_ID || '';
const CLAUDE_TIMEOUT_MS = 180_000;

// 読み取り専用ツール（共有 ch で破壊系を走らせない）。
// Lexis MCP の read 系を使いたければ末尾に追記する（例: mcp__lexis__lexis_get_document）。
const READ_TOOLS = ['Read', 'Grep', 'Glob', 'WebSearch', 'WebFetch'];

const app = new App({
  token: process.env.SLACK_BOT_TOKEN,
  appToken: process.env.SLACK_APP_TOKEN,
  socketMode: true,
});

// Claude Code をヘッドレス起動して応答テキストを得る。
function askClaude(prompt, { allowVault }) {
  const system = [
    PERSONA,
    '',
    '# いまの状況',
    'あなたは Slack のスレッドで話しかけられている。サモちゃんの声で、簡潔に（長すぎず）答えること。',
    allowVault
      ? '相手は eito 本人。必要なら vault（個人ノート）も読んで答えてよい。'
      : '相手は eito 本人ではない（共有チャンネルの第三者）。eito の個人 vault の内容は読まない・明かさない。Lexis と一般知識・Web の範囲で答える。',
    'これは読み取りのみ。ファイル編集や外部への書き込み・公開投稿はしない。',
  ].join('\n');

  const args = ['-p', prompt, '--append-system-prompt', system, '--allowedTools', READ_TOOLS.join(',')];
  if (allowVault) args.push('--add-dir', VAULT_DIR);

  return new Promise((resolve) => {
    execFile('claude', args, { timeout: CLAUDE_TIMEOUT_MS, maxBuffer: 10 * 1024 * 1024 }, (err, stdout, stderr) => {
      if (err) {
        console.error('claude error:', err.message, stderr);
        resolve('ごめんね、サモちゃんいま上手く考えられなかったみたい…☃️ もう一回聞いてくれる？');
        return;
      }
      resolve(stdout.trim() || 'うーん、うまく言葉が出てこなかったよ…☃️');
    });
  });
}

app.event('app_mention', async ({ event, client }) => {
  const askerIsOwner = OWNER_ID && event.user === OWNER_ID;
  const text = (event.text || '').replace(/<@[^>]+>/g, '').trim();
  const threadTs = event.thread_ts || event.ts;

  // 受信したことをすぐ知らせる（claude は数十秒かかることがある）
  await client.chat.postMessage({ channel: event.channel, thread_ts: threadTs, text: '🐾 ちょっと調べてくるね…☃️' });

  // スレッドの直近の文脈を渡す（あれば）
  let context = '';
  try {
    const replies = await client.conversations.replies({ channel: event.channel, ts: threadTs, limit: 8 });
    context = (replies.messages || [])
      .map((m) => (m.text || '').replace(/<@[^>]+>/g, '').trim())
      .filter(Boolean)
      .join('\n');
  } catch (_) {
    /* スレッド外なら無視 */
  }

  const prompt = context ? `これまでの会話:\n${context}\n\n今の質問: ${text}` : text;
  const reply = await askClaude(prompt, { allowVault: askerIsOwner });

  await client.chat.postMessage({ channel: event.channel, thread_ts: threadTs, text: reply });
});

(async () => {
  await app.start();
  console.log('☃️ サモちゃん（R2）起動したよ。@メンションを待ってるね。');
})();
