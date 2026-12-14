# truthsocial-stream

Real-time Truth Social monitor in Python: prints new posts, retruths and quotes (including a quote of a quote) from any public Truth Social account you track, as they arrive over a WebSocket, with no Truth Social login. The dedicated @realDonaldTrump and @WhiteHouse priority lanes run around 50ms on average from the moment a post goes public on Truth Social, and regular lanes run 150-250ms. Truth Social's own post timestamp can run ahead of the moment a post goes public, so 1322 clocks Truth from public availability.

No Truth API contract is needed: Trump Media's interim CEO said Truth API contracts generally run $60,000-$100,000 a month (CBS News), while 1322 tracks any public Truth Social account from $300 a month. Trump Media's Truth API, live to institutions since August 1, 2026, is a licensed feed limited to certain top Truth Social accounts (10, according to a Trump Media spokesperson), with no public sign-up. 1322 is not affiliated with Trump Media and neither sells nor resells the Truth API. Maintained by the 1322 team.

Posts from political accounts move prediction markets fast, so delivery speed
matters here.

- Quick start (connection, frame, REST calls): https://1322.io/docs/truth
- Platform page: https://1322.io/platforms/truth
- Background and the approaches compared: https://1322.io/blog/truth-social-api-guide
- Tracking one high-signal account (e.g. Trump) in real time: https://1322.io/track/trump-truth-social

## setup

1. Truth Social plans start at $300/month for 5 accounts (Lite); the WebSocket
   is a +$150/month add-on: https://1322.io/pricing. A one-day evaluation is
   available on request, reviewed by the team, no card: https://1322.io/trial
2. Open the API access page in your dashboard. Its Copy URL button gives the
   complete WebSocket URL, `wss://truth.1322.io/{ws_path}?key={ws_key}`. The
   `ws_path` and WS key are also listed there. The API key on the same page is
   for REST calls only.
3. Add the accounts you want to follow. The stream carries posts from the
   accounts on your tracked list:

```bash
curl -X POST https://truth.1322.io/v1/track \
  -H "X-Api-Key: $TRUTH_API_KEY" -H "Content-Type: application/json" \
  -d '{"handle": "examplecampaign"}'
```

Run the client on your own server, not in browser code: your keys are private.

## run

```bash
pip install -r requirements.txt
WS_URL='wss://truth.1322.io/{ws_path}?key={ws_key}' python main.py
```

Replace `{ws_path}` and `{ws_key}` with your values, or pass them separately
under the names the quick start uses:

```bash
TRUTH_WS_PATH=your_ws_path TRUTH_WS_KEY=your_ws_key python main.py
```

Output:

```
connected to truth social feed
[2026-10-15T14:03:21Z] post @examplecampaign: Town hall moves to Thursday at 7pm.
```

Events are not queued while you are disconnected, so the client reconnects
straight away with a capped backoff (1 s, doubling up to 30 s, reset after each
successful connect).

## event shape

Every message is one JSON object for one post. There is no `type` field;
`is_retruth` and `is_quote` say how the post relates to others. A trimmed post,
as shown in the [quick start](https://1322.io/docs/truth):

```json
{
  "platform": "truth",
  "username": "examplecampaign",
  "display_name": "Example Campaign",
  "user_avatar": "https://example.com/avatar.jpg",
  "user_following": 48,
  "user_followers": 125400,
  "user_id": "109000000000000001",
  "key": "115000000000000001",
  "timestamp": "2026-10-15T14:03:21Z",
  "seen_at": "2026-10-15T14:03:21Z",
  "text": "Town hall moves to Thursday at 7pm.",
  "media": [
    {
      "kind": "image",
      "url": "https://example.com/media/townhall.jpg",
      "poster_url": "",
      "created_at": "2026-10-15T14:03:21Z",
      "source": "own"
    }
  ]
}
```

- `key` is the post ID; the client dedupes on it. `seen_at` is when 1322
  recorded the post.
- `username` is the account handle and `text` the post text.
- On a retruth, `is_retruth` is set, `username` is the account that retruthed,
  `retruth_of` is the original author and `retruth_of_id` the original post's
  `key`.
- A quote sets `is_quote` and a `quoted` object with the quoted post's `key`,
  `text`, `url` and `author`; `quoted.quoted` holds a quote of a quote.
- Each `media` item's `source` says whether it belongs to the post itself
  (`own`), the quoted post (`quoted`) or the nested quote (`nested_quoted`).
  `card` carries a link preview when the post has one.

Every field: https://1322.io/docs#truth-post-type

Pair it with a news feed if you trade on this: a truth corroborated by a
headline within seconds is a much stronger signal than one alone.

## other sources

1322 covers eight sources: X (Twitter), Truth Social, Instagram, YouTube,
TikTok, Binance Square, FOMO and News. Each source has its own WebSocket feed
and key, managed in one dashboard. Signed webhooks carry every source in one
event schema; Telegram and signed webhooks depend on account configuration and
enabled features: https://1322.io/docs/webhooks

## Related

- [1322-python](https://github.com/1322monitors/1322-python) - async Python client for the 1322 API
- [prediction-market-router](https://github.com/1322monitors/prediction-market-router) - keyword match + webhook router
- [social-monitor-examples](https://github.com/1322monitors/social-monitor-examples) - small consumers for more sources
- [1322 Public Sandbox](https://1322.io/sandbox) - keyless 60s-delayed SSE and JSON stream including Truth Social (`curl -N "https://1322.io/api/v1/sandbox/stream?platform=truth"`)
- [Live Trump Truth Social Post Counter](https://1322.io/track/trump-truth-social) - free 60s-delayed daily, 24h and weekly ET round counter
- [1322 Coding Agent Setup & MCP](https://1322.io/agents) - public read-only MCP server (`https://1322.io/mcp`, `io.1322/docs`)
