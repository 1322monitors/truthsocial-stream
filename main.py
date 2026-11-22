"""Real-time Truth Social monitor over WebSocket.

Prints new posts, retruths and quotes from the Truth Social accounts on your
1322 tracked list. See README for setup.

  WS_URL   the complete URL from the Copy URL button on the API access page
           of your dashboard: wss://truth.1322.io/{ws_path}?key={ws_key}
  or TRUTH_WS_PATH and TRUTH_WS_KEY, the two values from the same page.
"""
import asyncio
import json
import os
from urllib.parse import quote

from websockets.asyncio.client import connect

SEEN = {}  # post keys already printed, oldest first
SEEN_MAX = 10_000


def ws_url():
    """The complete WebSocket URL, or one built from ws_path and the WS key."""
    if os.environ.get("WS_URL"):
        return os.environ["WS_URL"]
    path = os.environ.get("TRUTH_WS_PATH", "").strip("/")
    key = os.environ.get("TRUTH_WS_KEY", "")
    if not path or not key:
        raise SystemExit("set WS_URL, or TRUTH_WS_PATH and TRUTH_WS_KEY (see README)")
    return f"wss://truth.1322.io/{path}?key={quote(key, safe='')}"


def describe(post):
    """Lines for one TruthSocialPost, or None for messages this example ignores.

    There is no type field: every message is a post. is_retruth and is_quote
    say how it relates to other posts.
    """
    if post.get("platform") != "truth":
        return None
    when = post.get("timestamp", "")
    who = post.get("username", "?")  # on a retruth, the account that retruthed
    text = post.get("text") or ""
    if post.get("is_retruth"):
        original = (post.get("retruth_of") or {}).get("username") or "?"
        lines = [f"[{when}] retruth @{who} of @{original}: {text}"]
    else:
        kind = "quote" if post.get("is_quote") else "post"
        lines = [f"[{when}] {kind} @{who}: {text}"]
    quoted, indent = post.get("quoted"), "    "
    while quoted:  # a quote, and at most one nested quote of a quote
        author = (quoted.get("author") or {}).get("username") or "?"
        lines.append(f"{indent}quoting @{author}: {quoted.get('text') or ''}")
        quoted, indent = quoted.get("quoted"), indent + "  "
    return lines


def handle(raw):
    try:
        post = json.loads(raw)
    except ValueError:
        return
    if not isinstance(post, dict):
        return
    lines = describe(post)
    if not lines:
        return
    key = post.get("key")  # the post ID: dedupe on it
    if key:
        if key in SEEN:
            return
        SEEN[key] = None
        if len(SEEN) > SEEN_MAX:
            SEEN.pop(next(iter(SEEN)))
    print("\n".join(lines), flush=True)


async def run():
    url = ws_url()
    backoff = 1
    while True:
        try:
            async with connect(url) as ws:
                print("connected to truth social feed", flush=True)
                backoff = 1
                async for raw in ws:
                    handle(raw)
            reason = "closed"
        except Exception as exc:  # noqa: BLE001 - keep the consumer alive
            reason = exc
        # Events are not queued while disconnected: reconnect with a capped backoff.
        print(f"disconnected ({reason}); reconnecting in {backoff}s", flush=True)
        await asyncio.sleep(backoff)
        backoff = min(backoff * 2, 30)


if __name__ == "__main__":
    asyncio.run(run())
