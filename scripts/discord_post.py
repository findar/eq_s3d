#!/usr/bin/env python3
"""Posts one update from docs/updates/ to a Discord channel. Needs only Python.

    python scripts/discord_post.py check         is every update fit to post
    python scripts/discord_post.py show <name>   the words of one, as Discord gets them
    python scripts/discord_post.py post <name>   send it (.github/workflows/discord.yml does this)
    python scripts/discord_post.py run           the workflow's own: show or post, as TAG, or DO and UPDATE, say

An update is a page in docs/updates/ (its README says how to write one). `post` reads the channel's webhook
address from DISCORD_WEBHOOK. Whoever has that address can post to the channel, so it is never printed.

A post, and a show run by the workflow, are refused unless Discord names the webhook as BOT. In the workflow the
result is also an annotation, which can be read without signing in.
"""

from __future__ import annotations

import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())
UPDATES = ROOT / "docs" / "updates"
NAME = re.compile(r"\d{4}-\d\d-\d\d-[a-z0-9]+(-[a-z0-9]+)*")
TAG = re.compile(r"discord-(show|post)-(.*)")  # a pushed tag that starts the workflow: what to do, and the name
WEBHOOK = re.compile(r"https://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/(?:v\d+/)?webhooks/\d+/[\w-]+(?:\?thread_id=\d+)?")
LONGEST = 1200  # letters. Discord takes 4096, and nobody reads that many
LARGEST = 8_000_000  # bytes. Discord takes 20 MiB
COLOUR = 0x7C9A3D
BOT = "DUNGEON-BOT"  # the name the webhook must have in Discord
AGENT = "DiscordBot (https://github.com/findar, 1)"
LOOK = "Look in the channel before you try again: it may be there"

#: What a public post leaves out, and why.
LEFT_OUT = [
    (
        r"AIs?|A\.I\.|artificial intelligence|machine learning|LLMs?|(?:Chat)?GPT[\w.-]*|Claude|Anthropic|OpenAI|Codex"
        r"|Midjourney|agents?|ComfyUI|SDXL|Stable Diffusion|neural|generative",
        "left out of posts",
    ),
    (r"hand[- ]?(?:made|painted|drawn|crafted|modelled|modeled)|by hand", "not true of everything here"),
]
#: The only sites a post may link to.
LINKS = ("https://findar.github.io/",)


class Refused(Exception):
    """An update that is not fit to post, or a post that did not go through."""


def read(name: str) -> dict:
    """The parts of the update *name*: title, text, picture, alt and the fields of its `post` note."""
    if not NAME.fullmatch(name):
        raise Refused(f"{name}: a name is a date and a few words, such as 2026-12-31-the-mine")
    path = UPDATES / f"{name}.md"
    if not path.is_file():
        raise Refused(f"{name}: there is no docs/updates/{name}.md")
    page = path.read_text(encoding="utf-8")
    note = re.search(r"<!-- post\n(.*?)-->", page, re.DOTALL)
    fields: dict[str, str] = {}
    for line in note[1].splitlines() if note else []:
        key, colon, value = line.partition(":")
        if line.strip() and not (colon and key.strip() in ("from", "accepted", "credit")):
            raise Refused(f"{name}: the note knows from, accepted and credit, not {line.strip()!r}")
        if colon:
            fields[key.strip()] = value.strip()
    page = re.sub(r"<!--.*?-->", "", page, flags=re.DOTALL).strip()
    title = re.match(r"# (.+)\n", page + "\n")
    if not title:
        raise Refused(f"{name}: the first line is the title, after one #")
    page = page[title.end() :]
    pictures = re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", page)
    if len(pictures) > 1:
        raise Refused(f"{name}: one picture a post")
    page = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", page)
    # Discord keeps every line break, so the lines of a paragraph are joined. A list keeps its lines.
    text = re.sub(r"(?<!\n)\n(?!\n|[ \t]*(?:[-*]|\d+\.) )", " ", re.sub(r"[ \t]+\n", "\n", page.strip()))
    text = re.sub(r"\n{3,}", "\n\n", re.sub(r"(?<=\S) {2,}", " ", text))
    alt, picture = pictures[0] if pictures else ("", "")
    return {"name": name, "title": title[1].strip(), "text": text, "picture": picture, "alt": alt, **fields}


def check(update: dict) -> None:
    """Refuse an update that breaks a rule of docs/updates/README.md."""
    name = update["name"]
    said = "\n".join(update.get(part, "") for part in ("title", "text", "alt", "from", "credit"))
    if not update["text"]:
        raise Refused(f"{name}: it has no text")
    if len(update["title"]) > 100 or len(update["text"]) > LONGEST:
        raise Refused(f"{name}: at most 100 letters of title and {LONGEST} of text")
    for words, why in LEFT_OUT:
        found = re.search(rf"(?<![^\W_])(?:{words})(?![^\W_])", said, re.IGNORECASE)
        if found:
            raise Refused(f"{name}: leave out {found[0]!r}: {why}")
    for link in re.findall(r"\]\(([^)]*)\)|((?:https?:|www\.|github\.com)\S+)", said, re.IGNORECASE):
        if not "".join(link).startswith(LINKS):
            raise Refused(f"{name}: a reader can't open {''.join(link)}")
    if update["picture"]:
        _check_picture(update)


def _check_picture(update: dict) -> None:
    """A picture is of something the owner accepted, free to show, and carries no words about how it was made."""
    name, file = update["name"], update["picture"]
    path = UPDATES / file
    if "/" in file or "\\" in file or not path.is_file():
        raise Refused(f"{name}: the picture {file} is not in docs/updates/")
    if not update["alt"].strip():
        raise Refused(f"{name}: say in the picture's [ ] what it shows, for who can't see it")
    raw = path.read_bytes()
    if len(raw) > LARGEST:
        raise Refused(f"{name}: {file} is over {LARGEST // 1_000_000} MB")
    hidden = hidden_words(raw)
    if hidden:
        raise Refused(f"{name}: {file} carries {hidden}. Save it again without")
    if not update.get("credit"):
        raise Refused(f"{name}: the note has no `credit`: `own`, or the maker's name as in CREDITS.md")
    if update["credit"] != "own":
        credits = ROOT / "CREDITS.md"
        rows = credits.read_text(encoding="utf-8").splitlines() if credits.is_file() else []
        if not any(update["credit"] in [cell.strip() for cell in row.split("|")] for row in rows):
            raise Refused(f"{name}: CREDITS.md does not name {update['credit']!r}")
    file, colon, words = update.get("accepted", "").partition(": ")
    wanted = [w.strip() for w in words.split(",") if w.strip()]
    record = (ROOT / file).resolve()
    outside = not record.is_relative_to(ROOT) or record.is_relative_to(UPDATES)
    if not colon or not wanted or outside or not record.is_file():
        raise Refused(f"{name}: `accepted` says where the owner's yes is written down, as `<file>: <words>, <words>`")
    if record.suffix == ".json":
        book = json.loads(record.read_text(encoding="utf-8"))
        kept = {key for part in ("props", "pictures") for key in book.get(part, {})}
        missing = [w for w in wanted if w not in kept]
    else:
        lines = record.read_text(encoding="utf-8").splitlines()
        missing = [] if any(all(w in line for w in wanted) for line in lines) else wanted
    if missing:
        raise Refused(f"{name}: {file} does not say that {', '.join(missing)} was accepted")


def hidden_words(raw: bytes) -> str:
    """What a PNG or JPEG carries beside its pixels, "" for nothing. A painting tool may leave its whole recipe."""
    if raw[:8] == b"\x89PNG\r\n\x1a\n":
        at = 8
        while at + 8 <= len(raw):
            kind = raw[at + 4 : at + 8]
            if kind in (b"tEXt", b"zTXt", b"iTXt", b"eXIf"):
                return f"a note ({kind.decode()})"
            if kind == b"IEND":
                return "more after its end" if len(raw) > at + 12 else ""
            at += 12 + int.from_bytes(raw[at : at + 4], "big")
        return "no end: it is cut short"
    if raw[:2] == b"\xff\xd8":
        at = 2
        while at + 4 <= len(raw) and raw[at] == 0xFF and raw[at + 1] != 0xDA:
            kind = raw[at + 1]
            if kind == 0xFE or 0xE1 <= kind <= 0xEF and kind not in (0xE2, 0xEE):  # E2 colours, EE Adobe's
                return "a note"
            at += 2 + int.from_bytes(raw[at + 2 : at + 4], "big")
        return ""
    return "something else than a PNG or JPEG"


def message(update: dict) -> tuple[dict, list[tuple[str, bytes]]]:
    """What Discord gets: the payload and its files. Nobody is pinged, whatever the text says."""
    embed: dict = {"title": update["title"], "description": update["text"], "color": COLOUR}
    foot = [f"From {update['from']}"] if update.get("from") else []
    if update["picture"] and update["credit"] != "own":
        foot.append(f"Picture: {update['credit']}")
    if foot:
        embed["footer"] = {"text": ". ".join(foot)}
    payload: dict = {"embeds": [embed], "allowed_mentions": {"parse": []}}
    if not update["picture"]:
        return payload, []
    embed["image"] = {"url": f"attachment://{update['picture']}"}
    payload["attachments"] = [{"id": 0, "filename": update["picture"], "description": update["alt"][:1024]}]
    return payload, [(update["picture"], (UPDATES / update["picture"]).read_bytes())]


class _Stay(urllib.request.HTTPRedirectHandler):
    """Follows no redirect: urllib would ask again without the post, and call that a success."""

    def redirect_request(self, *_):
        return None


def send(address: str, payload: dict, files: list[tuple[str, bytes]]) -> None:
    """Post it once. Tried again only when Discord says that it took nothing yet and to wait."""
    edge = uuid.uuid4().hex
    parts = [("payload_json", None, "application/json", json.dumps(payload).encode())]
    parts += [
        (f"files[{i}]", file, "image/png" if raw[:4] == b"\x89PNG" else "image/jpeg", raw)
        for i, (file, raw) in enumerate(files)
    ]
    body = b""
    for field, file, kind, raw in parts:
        named = f'; filename="{file}"' if file else ""
        head = f'--{edge}\r\nContent-Disposition: form-data; name="{field}"{named}\r\nContent-Type: {kind}\r\n\r\n'
        body += head.encode() + raw + b"\r\n"
    body += f"--{edge}--\r\n".encode()
    headers = {
        "Content-Type": f"multipart/form-data; boundary={edge}",
        "User-Agent": AGENT,
    }
    address += ("&" if "?" in address else "?") + "wait=true"
    for last in (False, True):
        try:
            request = urllib.request.Request(address, body, headers)
            with urllib.request.build_opener(_Stay).open(request, timeout=60) as reply:
                if "id" in json.load(reply):
                    return
            raise ValueError
        except urllib.error.HTTPError as error:
            answer = error.read()
            if error.code == 429 and not last:
                wait = error.headers.get("Retry-After") or ""
                time.sleep(min(float(wait), 60) if re.fullmatch(r"\d+(\.\d+)?", wait) else 5)
                continue
            if error.code >= 500:
                raise Refused(f"Discord answered {error.code}. {LOOK}") from None
            try:
                why = json.loads(answer).get("message", "")
            except (ValueError, AttributeError):
                why = ""
            raise Refused(f"Discord did not take it: {error.code} {why}".strip()) from None
        except (OSError, ValueError, http.client.HTTPException) as error:
            # Its text can hold the address, so only its kind is told.
            kind = type(error).__name__
            raise Refused(f"no good answer ({kind}). {LOOK}") from None


def webhook_name(address: str) -> str:
    """The name the webhook has in Discord, under which it posts. Asking posts nothing."""
    request = urllib.request.Request(address.partition("?")[0], headers={"User-Agent": AGENT})
    try:
        with urllib.request.build_opener(_Stay).open(request, timeout=60) as reply:
            return str(json.load(reply)["name"])  # and nothing else: the answer holds the address too
    except urllib.error.HTTPError as error:
        if error.code in (401, 404):
            raise Refused(f"Discord does not know the webhook in DISCORD_WEBHOOK: {error.code}") from None
        raise Refused(f"Discord did not say which webhook this is: {error.code}. Try again later") from None
    except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException) as error:
        raise Refused(f"Discord did not say which webhook this is ({type(error).__name__})") from None


def require_bot(address: str) -> None:
    """Refuse a webhook under any other name than BOT. Sends nothing."""
    name = webhook_name(address)
    if name != BOT:
        raise Refused(f"the webhook in DISCORD_WEBHOOK is named {name!r}, not {BOT!r}. Nothing was sent")


def without_address(text: str) -> str:
    """*text* with no webhook address in it, whether the secret's own or another."""
    secret = os.environ.get("DISCORD_WEBHOOK", "").strip()
    if secret:
        text = text.replace(secret, "(address)")
    return WEBHOOK.sub("(address)", text)


def annotate(kind: str, text: str) -> None:
    """In the workflow, say *text* as an annotation of the run, `error` or `notice`."""
    if os.environ.get("GITHUB_ACTIONS"):
        text = without_address(text).replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::{kind}::{text}", flush=True)


def posted_before(name: str) -> bool:
    """Whether a run of the workflow has already posted *name*.

    A run started by hand is titled `Post <name>`, one started by a tag is titled as the tag, `discord-post-<name>`.
    """
    where = f"{os.environ['GITHUB_API_URL']}/repos/{os.environ['GITHUB_REPOSITORY']}/actions/workflows/discord.yml/runs"
    headers = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"}
    for page in range(1, 11):
        request = urllib.request.Request(f"{where}?status=success&per_page=100&page={page}", headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=60) as answer:
                runs = json.load(answer)["workflow_runs"]
        except OSError as error:
            raise Refused(f"GitHub did not say whether it was posted before: {error}") from None
        if any(run["display_title"] in (f"Post {name}", f"discord-post-{name}") for run in runs):
            return True
        if len(runs) < 100:
            break
    return False


def asked() -> list[str]:
    """What this run of the workflow is to do, as the words of a command: from its tag, or from the form."""
    tag = os.environ.get("TAG", "")
    if not tag:
        return [os.environ.get("DO", ""), os.environ.get("UPDATE", "")]
    found = TAG.fullmatch(tag)
    if not found:
        raise Refused(f"{tag}: a tag is discord-show-<name> or discord-post-<name>")
    return [found[1], found[2]]


def shown(update: dict) -> str:
    """The update as text, to read before it goes out."""
    picture = f"\n\nPicture: {update['picture']} ({update['alt']})" if update["picture"] else ""
    foot = message(update)[0]["embeds"][0].get("footer")
    return f"{update['title']}\n\n{update['text']}{picture}" + (f"\n\n{foot['text']}" if foot else "")


def main(words: list[str]) -> int:
    try:
        if words == ["run"]:
            words = asked()
        if words == ["check"]:
            names = sorted(p.stem for p in UPDATES.glob("*.md") if p.name != "README.md")
            for name in names:
                check(read(name))
            print(f"{len(names)} updates are fit to post")
        elif len(words) == 2 and words[0] in ("show", "post"):
            update = read(words[1])
            check(update)
            text = shown(update)
            print(text)
            address = os.environ.get("DISCORD_WEBHOOK", "").strip()
            fits = "is set" if WEBHOOK.fullmatch(address) else "is not the address of a Discord webhook"
            secret = f"The secret DISCORD_WEBHOOK {fits if address else 'is missing'}."
            workflow = bool(os.environ.get("GITHUB_ACTIONS"))
            if words[0] == "show":
                if workflow:  # a green run must mean that the name is right
                    if fits != "is set":
                        raise Refused(secret)
                    require_bot(address)
                    secret = f"It would post as the webhook {BOT!r}."
                elif fits == "is set":
                    secret = f"It would post as the webhook {webhook_name(address)!r}."
                print(f"\n{secret}")
            else:
                if fits != "is set":
                    raise Refused(secret)
                if os.environ.get("GITHUB_RUN_ATTEMPT", "1") != "1":
                    raise Refused("this is an old run started again, which could post twice. Start a new one")
                if os.environ.get("AGAIN") != "true" and posted_before(update["name"]):
                    raise Refused(f"{update['name']} was posted before. To post it once more, start it by hand and tick `again`")
                require_bot(address)
                send(address, *message(update))
                print("\nPosted.")
            summary = os.environ.get("GITHUB_STEP_SUMMARY")
            if summary:
                head = "Posted to Discord" if words[0] == "post" else "Not posted. This is what would go out"
                Path(summary).write_text(f"### {head}\n\n{text}\n\n{secret}\n", encoding="utf-8")
            annotate("notice", f"{'Posted' if words[0] == 'post' else 'Shown, not posted,'} as {BOT}")
        else:
            print(__doc__)
            return 2
    except Refused as why:
        print(without_address(str(why)), file=sys.stderr)
        annotate("error", str(why))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
