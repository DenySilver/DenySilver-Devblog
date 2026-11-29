import html
import json
import os
import re
import sys
import urllib.request

BASE_URL = "https://denysilver.github.io/DenySilver-Devblog"


def parse_frontmatter(filepath: str) -> dict:
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return {}

    fm = match.group(1)
    data = {"tags": []}

    for key in ("title", "summary"):
        m = re.search(rf'^{key}:\s*["\']?(.*?)["\']?\s*$', fm, re.MULTILINE)
        if m:
            data[key] = m.group(1).strip()

    inline_tags = re.search(r"^tags:\s*\[(.*?)\]", fm, re.MULTILINE)
    if inline_tags:
        data["tags"] = [
            t.strip().strip("\"'")
            for t in inline_tags.group(1).split(",")
            if t.strip()
        ]
    else:
        block_tags = re.search(r"^tags:\s*\n((?:\s*-\s*.*\n?)+)", fm, re.MULTILINE)
        if block_tags:
            data["tags"] = [
                line.strip().lstrip("-").strip().strip("\"'")
                for line in block_tags.group(1).splitlines()
                if line.strip().startswith("-")
            ]

    return data


def send_telegram(post: dict) -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return

    title = html.escape(post.get("title", "Новый пост в девблоге"))
    summary = html.escape(post.get("summary", ""))
    tags = " ".join(f"#{re.sub(r'[^a-zA-Zа-яА-Я0-9_]', '_', t)}" for t in post.get("tags", []))

    lines = [f"<b>🛠 {title}</b>"]
    if summary:
        lines.append(f"\n{summary}")
    if tags:
        lines.append(f"\n<i>{html.escape(tags)}</i>")
    lines.append(f"\n👉 <a href=\"{post['url']}\">Читать в девблоге</a>")

    payload = json.dumps({
        "chat_id": chat_id,
        "text": "\n".join(lines),
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }).encode("utf-8")

    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        print("Telegram status:", resp.status)


def send_discord(post: dict) -> None:
    webhook_url = os.getenv("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        return

    embed = {
        "title": post.get("title", "New Devblog Post"),
        "url": post["url"],
        "description": post.get("summary", ""),
        "color": 0xF0A830,
    }
    if post.get("tags"):
        embed["footer"] = {"text": " • ".join(f"#{t}" for t in post["tags"])}

    payload = json.dumps({
        "username": "Forged Devblog",
        "embeds": [embed],
    }).encode("utf-8")

    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "ForgedDevblogBot/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        print("Discord status:", resp.status)


def main() -> None:
    new_files = [f.strip() for f in sys.argv[1:] if f.strip()]
    posts_by_slug = {}

    for path in new_files:
        m = re.match(r"^content/posts/(.+)\.(en|ru)\.md$", path)
        if not m or not os.path.exists(path):
            continue

        slug, lang = m.group(1), m.group(2)
        if slug.startswith("_index"):
            continue

        meta = parse_frontmatter(path)
        meta["url"] = (
            f"{BASE_URL}/posts/{slug}/"
            if lang == "en"
            else f"{BASE_URL}/ru/posts/{slug}/"
        )
        posts_by_slug.setdefault(slug, {})[lang] = meta

    for slug, langs in posts_by_slug.items():
        tg_post = langs.get("ru") or langs.get("en")
        dc_post = langs.get("en") or langs.get("ru")

        if tg_post:
            send_telegram(tg_post)
        if dc_post:
            send_discord(dc_post)


if __name__ == "__main__":
    main()