// X(Twitter) 投稿ヘルパー。OAuth 1.0a ユーザーコンテキスト（書き込み）で v2 の POST /2/tweets を叩く。
const { TwitterApi } = require('twitter-api-v2');

function getClient() {
  const { X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET } = process.env;
  if (!X_API_KEY || !X_API_SECRET || !X_ACCESS_TOKEN || !X_ACCESS_SECRET) {
    throw new Error('X の認証情報（X_API_KEY / X_API_SECRET / X_ACCESS_TOKEN / X_ACCESS_SECRET）が .env に無いよ。bot/README の R3 手順を見てね');
  }
  return new TwitterApi({
    appKey: X_API_KEY,
    appSecret: X_API_SECRET,
    accessToken: X_ACCESS_TOKEN,
    accessSecret: X_ACCESS_SECRET,
  });
}

// テキストを投稿し、ツイートの URL を返す。
async function postTweet(text) {
  const { data } = await getClient().v2.tweet(text);
  return `https://x.com/i/web/status/${data.id}`;
}

module.exports = { postTweet };
