#!/usr/bin/env python3
"""Publish reels and stories to the rannehjo Instagram account.

Uses the Instagram Graph API on graph.facebook.com (token from the Meta app's
"API setup with Unified login" page). IG_HOST=instagram switches to graph.instagram.com.
The access token is NOT in this repo: the cloud environment's network
proxy adds the Authorization header to every request.

Usage:
  python3 publish/ig_publish.py whoami
  python3 publish/ig_publish.py list
  python3 publish/ig_publish.py check  <post_id>   # create the container only, never publishes
  python3 publish/ig_publish.py publish <post_id>  # create, wait, publish (skips if already published)
  python3 publish/ig_publish.py token-info
  python3 publish/ig_publish.py refresh-token      # extends the long-lived token (prints no token)

Posts live in publish/schedule.json. Results are appended to publish/log.jsonl.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

# IG_HOST=facebook uses a Facebook (EAA...) token via graph.facebook.com
IG_HOST = os.environ.get("IG_HOST", "facebook")
IG_USER_ID = "17841467319492967"  # rannehjo
API = ("https://graph.facebook.com/v23.0" if IG_HOST == "facebook"
       else "https://graph.instagram.com/v23.0")
EXPECTED_USERNAME = "rannehjo"
HERE = os.path.dirname(os.path.abspath(__file__))
SCHEDULE = os.path.join(HERE, "schedule.json")
LOG = os.path.join(HERE, "log.jsonl")


def call(method, path, params=None, base=API):
    params = params or {}
    url = f"{base}/{path.lstrip('/')}"
    data = None
    if method == "GET":
        if params:
            url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            err = json.loads(body).get("error", {})
        except ValueError:
            err = {"message": body[:300]}
        raise SystemExit(f"API error {e.code} on {method} {path}: "
                         f"{err.get('message')} (code {err.get('code')}, "
                         f"subcode {err.get('error_subcode')})")


def me():
    if IG_HOST == "facebook":
        info = call("GET", IG_USER_ID, {"fields": "id,username"})
        if info.get("username") != EXPECTED_USERNAME:
            raise SystemExit(f"IG id {IG_USER_ID} is {info.get('username')!r}, not {EXPECTED_USERNAME!r}.")
        return {"user_id": info["id"], "username": info["username"]}
    info = call("GET", "me", {"fields": "user_id,username"})
    if info.get("username") != EXPECTED_USERNAME:
        raise SystemExit(f"Token belongs to {info.get('username')!r}, "
                         f"not {EXPECTED_USERNAME!r}. Refusing to post.")
    return info


def load_schedule():
    with open(SCHEDULE, encoding="utf-8") as f:
        return {p["id"]: p for p in json.load(f)["posts"]}


def log(entry):
    entry["at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(json.dumps(entry, ensure_ascii=False))


def already_published(post_id):
    if not os.path.exists(LOG):
        return None
    with open(LOG, encoding="utf-8") as f:
        for line in f:
            e = json.loads(line)
            if e.get("post") == post_id and e.get("result") == "published":
                return e
    return None


def create_container(ig_id, post):
    kind = post["type"]  # REEL, TRIAL_REEL, STORY or CAROUSEL
    if kind == "CAROUSEL":
        children = []
        for url in post["image_urls"]:
            children.append(call("POST", f"{ig_id}/media",
                                 {"image_url": url, "is_carousel_item": "true"})["id"])
        for c in children:
            wait_ready(c)
        return call("POST", f"{ig_id}/media", {"media_type": "CAROUSEL",
                    "children": ",".join(children), "caption": post.get("caption", "")})["id"]
    params = {"video_url": post["video_url"]}
    if kind == "STORY":
        params["media_type"] = "STORIES"
    else:
        params["media_type"] = "REELS"
        params["caption"] = post.get("caption", "")
        if kind == "TRIAL_REEL":
            params["trial_params"] = json.dumps(
                {"graduation_strategy": post.get("graduation", "SS_PERFORMANCE")})
        else:
            params["share_to_feed"] = "true"
    return call("POST", f"{ig_id}/media", params)["id"]


def wait_ready(container_id, timeout=600):
    start = time.time()
    while True:
        st = call("GET", container_id, {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            return st
        if code in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Container {container_id} failed: {st}")
        if time.time() - start > timeout:
            raise SystemExit(f"Container {container_id} not ready after {timeout}s: {st}")
        time.sleep(10)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    cmd = sys.argv[1]
    if cmd == "whoami":
        print(json.dumps(me()))
        return
    if cmd == "list":
        for p in load_schedule().values():
            done = "published" if already_published(p["id"]) else "pending"
            print(p["id"], p["type"], p["amman_time"], done)
        return
    if cmd == "token-info":
        # debug info without printing the token
        print(json.dumps(call("GET", "me", {"fields": "user_id,username,account_type"})))
        return
    if cmd == "refresh-token":
        r = call("GET", "refresh_access_token", {"grant_type": "ig_refresh_token"},
                 base="https://graph.instagram.com")
        print(json.dumps({"refreshed": True, "expires_in_days": round(r.get("expires_in", 0) / 86400, 1),
                          "token_unchanged_note": "token value not printed"}))
        return
    if cmd in ("check", "publish"):
        post_id = sys.argv[2]
        post = load_schedule()[post_id]
        if cmd == "publish":
            prev = already_published(post_id)
            if prev:
                print(f"Already published: {prev}")
                return
        info = me()
        ig_id = info["user_id"]
        cid = create_container(ig_id, post)
        st = wait_ready(cid)
        if cmd == "check":
            log({"post": post_id, "result": "container_ok_not_published", "container": cid, "status": st})
            return
        res = call("POST", f"{ig_id}/media_publish", {"creation_id": cid})
        media_id = res["id"]
        link = call("GET", media_id, {"fields": "permalink"}).get("permalink")
        log({"post": post_id, "result": "published", "media_id": media_id, "permalink": link})
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
