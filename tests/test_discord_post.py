"""An update that breaks a rule is refused, and a post reaches a server as Discord's documents say. No Discord needed."""
import email
import email.policy
import http.server
import io
import json
import sys
import threading
from pathlib import Path

import pytest
from PIL import Image
from PIL.PngImagePlugin import PngInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import discord_post as post

NAME = "2026-12-31-a-cart"
PAGE = """# A cart

![A cart](cart.png)

It rolls,
and it is **new**.

- one
- two

<!-- post
from: the art
accepted: ledger.json: cart
credit: own
-->
"""


@pytest.fixture(autouse=True)
def at_home(monkeypatch):
    """The tests also run on GitHub, where these are set. A test of the workflow sets them itself."""
    for key in ("GITHUB_ACTIONS", "GITHUB_STEP_SUMMARY", "GITHUB_RUN_ATTEMPT"):
        monkeypatch.delenv(key, raising=False)


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(post, "ROOT", tmp_path)
    monkeypatch.setattr(post, "UPDATES", tmp_path / "docs" / "updates")
    post.UPDATES.mkdir(parents=True)
    (tmp_path / "ledger.json").write_text(json.dumps({"props": {"cart": {}}}))
    Image.new("RGB", (4, 4)).save(post.UPDATES / "cart.png")
    return tmp_path


def refused(page: str) -> str:
    (post.UPDATES / f"{NAME}.md").write_text(page, encoding="utf-8")
    try:
        post.check(post.read(NAME))
    except post.Refused as why:
        return str(why)
    return ""


def test_the_root_is_the_checkout_also_in_a_worktree():
    assert post.ROOT == ROOT


def test_every_update_here_is_fit_to_post():
    assert post.main(["check"]) == 0


def test_a_good_update_joins_its_lines_and_keeps_its_list(folder):
    assert refused(PAGE) == ""
    assert post.read(NAME)["text"] == "It rolls, and it is **new**.\n\n- one\n- two"


@pytest.mark.parametrize("old, new, why", [
    ("ledger.json: cart", "ledger.json: cart, barrel", "barrel was accepted"),
    ("accepted: ledger.json: cart\n", "", "the owner's yes"),
    ("ledger.json: cart", "../ledger.json: cart", "the owner's yes"),
    ("credit: own\n", "", "credit"),
    ("credit: own", "credit: Somebody", "CREDITS.md"),
    ("from:", "form:", "knows from"),
    ("It rolls", "Claude made it. It rolls", "Claude"),
    ("It rolls", "Made with AI. It rolls", "AI"),
    ("It rolls", "Hand-painted. It rolls", "Hand-painted"),
    ("It rolls", "Painted by hand. It rolls", "by hand"),
    ("It rolls", "With _AI_ and ChatGPT-5 it rolls", "AI"),
    ("It rolls", "ChatGPT-5 says: it rolls", "ChatGPT-5"),
    ("It rolls", "HTTPS://example.com rolls", "can't open"),
    ("It rolls", "See github.com/findar/x. It rolls", "can't open"),
    ("from: the art", "from: Claude", "Claude"),
    ("ledger.json: cart", f"docs/updates/{NAME}.md: It rolls", "the owner's yes"),
    ("It rolls", "[See](https://github.com/findar/x). It rolls", "can't open"),
    ("It rolls", "https://example.com rolls", "can't open"),
    ("It rolls", "It rolls " * 200, "1200"),
    ("(cart.png)", "(../../cart.png)", "not in docs/updates"),
    ("![A cart]", "![]", "what it shows"),
    ("# A cart", "A cart", "title"),
])
def test_what_is_refused(folder, old, new, why):
    assert old in PAGE and why in refused(PAGE.replace(old, new))


def test_words_that_only_hold_a_barred_one_are_fine(folder):
    assert refused(PAGE.replace("It rolls", "The air trail said promptly: it rolls")) == ""


def test_a_line_of_a_page_can_hold_the_yes(folder):
    (folder / "FEEDBACK.md").write_text("| 2026-12-30 | Icons | Chose the set |\n| 2026-12-31 | Map | Good |\n")
    page = PAGE.replace("ledger.json: cart", "FEEDBACK.md: 2026-12-30, Icons, Chose")
    assert refused(page) == ""
    assert "was accepted" in refused(page.replace("2026-12-30, Icons", "2026-12-31, Icons"))


def test_a_picture_with_a_hidden_note_is_refused(folder):
    note = PngInfo()
    note.add_text("prompt", "a cart")
    Image.new("RGB", (4, 4)).save(post.UPDATES / "cart.png", pnginfo=note)
    assert "tEXt" in refused(PAGE)
    held = io.BytesIO()
    Image.new("RGB", (4, 4)).save(held, "JPEG")
    assert post.hidden_words(held.getvalue()) == ""
    held = io.BytesIO()
    Image.new("RGB", (4, 4)).save(held, "JPEG", comment=b"a cart")
    assert post.hidden_words(held.getvalue()) == "a note"
    held = io.BytesIO()
    exif = Image.Exif()
    exif[270] = "a cart"
    Image.new("RGB", (4, 4)).save(held, "JPEG", exif=exif)
    assert post.hidden_words(held.getvalue()) == "a note"
    clean = io.BytesIO()
    Image.new("RGB", (4, 4)).save(clean, "PNG")
    assert post.hidden_words(clean.getvalue()) == "" and "after its end" in post.hidden_words(clean.getvalue() + b"more")
    assert "else" in post.hidden_words(b"GIF89a")


def test_a_foot_stands_only_where_there_is_something_to_say(folder):
    assert refused(PAGE.replace("from: the art\n", "")) == ""
    assert "footer" not in post.message(post.read(NAME))[0]["embeds"][0]
    assert refused(PAGE) == ""
    assert post.message(post.read(NAME))[0]["embeds"][0]["footer"] == {"text": "From the art"}


def test_a_credit_is_a_whole_name_in_the_table(folder):
    (folder / "CREDITS.md").write_text("| Asset | Author |\n|---|---|\n| Crate | Some Body |\n")
    assert refused(PAGE.replace("credit: own", "credit: Some Body")) == ""
    assert "Picture: Some Body" in post.shown(post.read(NAME))
    assert "CREDITS.md" in refused(PAGE.replace("credit: own", "credit: Body"))


def test_a_list_in_a_list_keeps_its_lines(folder):
    refused(PAGE.replace("- two", "- two\n  - three"))
    assert post.read(NAME)["text"].endswith("- one\n- two\n  - three")


@pytest.fixture
def server():
    """Stands in for Discord: keeps what it gets, and answers with what is in `answers`."""
    got, answers = [], []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            head = f"Content-Type: {self.headers['Content-Type']}\r\n\r\n".encode()
            got.append((self.path, self.headers, email.message_from_bytes(head + body, policy=email.policy.HTTP)))
            code, headers, answer = answers.pop(0) if answers else (200, {}, b'{"id": "1"}')
            self.send_response(code)
            for key, value in headers.items():
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(answer)

        def do_GET(self):
            got.append((self.path, self.headers, None))
            code, headers, answer = answers.pop(0)
            self.send_response(code)
            self.end_headers()
            self.wfile.write(answer)

        def log_message(self, *_):
            pass

    running = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=running.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{running.server_port}/api/webhooks/1/secret-token", got, answers
    running.shutdown()
    running.server_close()


def test_what_reaches_discord(folder, server):
    address, got, _ = server
    refused(PAGE)
    post.send(address, *post.message(post.read(NAME)))
    (path, headers, body), = got
    assert path.endswith("?wait=true") and headers["User-Agent"].startswith("DiscordBot (")
    words, picture = body.iter_parts()
    payload = json.loads(words.get_content())
    assert words.get_param("name", header="content-disposition") == "payload_json"
    assert payload["allowed_mentions"] == {"parse": []}
    assert payload["embeds"][0]["title"] == "A cart"
    assert payload["embeds"][0]["image"]["url"] == "attachment://cart.png"
    assert payload["attachments"] == [{"id": 0, "filename": "cart.png", "description": "A cart"}]
    assert picture.get_param("name", header="content-disposition") == "files[0]"
    assert picture.get_filename() == "cart.png" and picture.get_content_type() == "image/png"
    assert picture.get_content() == (post.UPDATES / "cart.png").read_bytes()


def test_asking_for_the_name_posts_nothing_and_tells_only_the_name(server):
    address, got, answers = server
    answers.append((200, {}, json.dumps({"id": "1", "name": "Art", "token": "secret-token", "url": address}).encode()))
    assert post.webhook_name(f"{address}?thread_id=3") == "Art"
    assert got[0][0] == "/api/webhooks/1/secret-token" and got[0][2] is None
    for answer in ((404, {}, b"{}"), (503, {}, b""), (200, {}, b"no"), (200, {}, b"[]")):
        answers.append(answer)
        with pytest.raises(post.Refused) as why:
            post.webhook_name(address)
        assert "secret-token" not in str(why.value)
        assert ("does not know" in str(why.value)) is (answer[0] == 404)


def test_it_waits_when_told_to_and_tries_once_more(folder, server):
    address, got, answers = server
    answers += [(429, {"Retry-After": "0.01"}, b"{}"), (429, {"Retry-After": "0.01"}, b'{"message": "slow"}')]
    with pytest.raises(post.Refused, match="429 slow"):
        post.send(address, {}, [])
    assert len(got) == 2


@pytest.mark.parametrize("bad", ["closed", "answer", "space"])
def test_no_failure_tells_the_address(folder, server, bad):
    address, got, answers = server
    answers.append((404, {}, b'{"message": "Unknown Webhook"}'))
    address = {"closed": "http://127.0.0.1:1/secret-token", "answer": address, "space": "http://127.0.0.1:1/ secret-token"}[bad]
    with pytest.raises(post.Refused) as why:
        post.send(address, {}, [])
    assert "secret-token" not in str(why.value) and why.value.__suppress_context__


@pytest.mark.parametrize("answer", [(502, {}, b""), (301, {"Location": "/elsewhere"}, b""), (200, {}, b"{}"), (200, {}, b"no")])
def test_an_unclear_answer_is_no_success_and_is_not_tried_again(folder, server, answer):
    address, got, answers = server
    answers.append(answer)
    with pytest.raises(post.Refused):
        post.send(address, {}, [])
    assert len(got) == 1


def test_a_date_to_wait_until_is_no_accident(folder, server, monkeypatch):
    address, got, answers = server
    slept = []
    monkeypatch.setattr(post.time, "sleep", slept.append)
    answers.append((429, {"Retry-After": "Thu, 31 Dec 2026 18:00:00 GMT"}, b""))
    post.send(address, {}, [])
    assert slept == [5] and len(got) == 2


def test_it_asks_github_what_was_posted(folder, monkeypatch):
    asked = []

    def answer(request, timeout):
        asked.append(request.full_url)
        full = [{"display_title": f"Show {NAME}"}] * 100
        return io.BytesIO(json.dumps({"workflow_runs": full if len(asked) == 1 else [{"display_title": f"Post {NAME}"}]}).encode())

    monkeypatch.setattr(post.urllib.request, "urlopen", answer)
    for key, value in {"GITHUB_API_URL": "https://api", "GITHUB_REPOSITORY": "a/b", "GITHUB_TOKEN": "t"}.items():
        monkeypatch.setenv(key, value)
    assert post.posted_before(NAME) and len(asked) == 2
    assert asked[0].startswith("https://api/repos/a/b/actions/workflows/discord.yml/runs?status=success")
    asked[:] = [1]
    assert not post.posted_before("2026-12-31-another")


def test_post_needs_the_secret_and_goes_out_once(folder, monkeypatch, capsys):
    refused(PAGE)
    sent = []
    monkeypatch.setattr(post, "send", lambda *said: sent.append(said))
    monkeypatch.delenv("DISCORD_WEBHOOK", raising=False)
    monkeypatch.delenv("AGAIN", raising=False)
    monkeypatch.delenv("GITHUB_RUN_ATTEMPT", raising=False)
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    monkeypatch.setattr(post, "webhook_name", lambda address: "Art")
    for address, says in (("", "is missing"), ("https://example.com/secret-token", "is not the address"),
                          ("https://discord.com/api/webhooks/1/secret-token", "the webhook 'Art'")):
        monkeypatch.setenv("DISCORD_WEBHOOK", address)
        assert post.main(["show", NAME]) == 0 and not sent
        said = capsys.readouterr().out
        assert says in said and "secret-token" not in said
    monkeypatch.delenv("DISCORD_WEBHOOK")
    assert post.main(["post", NAME]) == 1 and "DISCORD_WEBHOOK" in capsys.readouterr().err
    monkeypatch.setenv("DISCORD_WEBHOOK", "https://example.com/api/webhooks/1/secret-token")
    assert post.main(["post", NAME]) == 1 and "secret-token" not in capsys.readouterr().err
    monkeypatch.setenv("DISCORD_WEBHOOK", "https://discord.com/api/webhooks/1/secret-token\n")
    monkeypatch.setattr(post, "posted_before", lambda name: True)
    assert post.main(["post", NAME]) == 1 and not sent
    monkeypatch.setenv("AGAIN", "true")
    assert post.main(["post", NAME]) == 1 and not sent
    assert "'Art'" in capsys.readouterr().err
    monkeypatch.setattr(post, "webhook_name", lambda address: post.BOT)
    assert post.main(["post", NAME]) == 0 and len(sent) == 1
    said = capsys.readouterr()
    assert "secret-token" not in said.out + said.err
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "2")
    assert post.main(["post", NAME]) == 1 and len(sent) == 1
    monkeypatch.delenv("GITHUB_RUN_ATTEMPT")
    refused(PAGE.replace("credit: own\n", ""))
    assert post.main(["post", NAME]) == 1 and len(sent) == 1


@pytest.mark.parametrize("address, fits", [
    ("https://discord.com/api/webhooks/12/a-B_c", True), ("https://discord.com/api/v10/webhooks/12/abc?thread_id=3", True),
    ("http://discord.com/api/webhooks/12/abc", False), ("https://discord.com.example.com/api/webhooks/12/abc", False),
    ("https://discord.com/api/webhooks/12", False), ("https://discord.com/api/webhooks/12/abc/github", False),
])
def test_which_addresses_are_webhooks(address, fits):
    assert bool(post.WEBHOOK.fullmatch(address)) is fits


GOOD = "https://discord.com/api/webhooks/1/secret-token"


@pytest.mark.parametrize("title, posted", [
    (f"Post {NAME}", True), (f"discord-post-{NAME}", True), (f"Show {NAME}", False), (f"discord-show-{NAME}", False),
    (f"discord-post-{NAME}-again", False),
])
@pytest.mark.parametrize("by", ["hand", "tag"])
def test_a_post_of_either_way_is_seen_by_the_other(folder, monkeypatch, title, posted, by):
    refused(PAGE)
    sent = []
    monkeypatch.setattr(post, "send", lambda *said: sent.append(said))
    monkeypatch.setattr(post, "webhook_name", lambda address: post.BOT)
    runs = json.dumps({"workflow_runs": [{"display_title": title}]}).encode()
    monkeypatch.setattr(post.urllib.request, "urlopen", lambda request, timeout: io.BytesIO(runs))
    env = {"GITHUB_API_URL": "https://api", "GITHUB_REPOSITORY": "a/b", "GITHUB_TOKEN": "t", "DISCORD_WEBHOOK": GOOD}
    env |= {"TAG": f"discord-post-{NAME}"} if by == "tag" else {"TAG": "", "DO": "post", "UPDATE": NAME}
    for key in ("TAG", "DO", "UPDATE", "AGAIN", "GITHUB_RUN_ATTEMPT", "GITHUB_STEP_SUMMARY"):
        monkeypatch.delenv(key, raising=False)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    assert post.main(["run"]) == int(posted) and len(sent) == int(not posted)


@pytest.mark.parametrize("tag, code", [
    (f"discord-show-{NAME}", 0), ("discord-show-", 1), (f"discord-send-{NAME}", 1), ("discord-show-../README", 1),
    (f"discord-show-{NAME};ls", 1),
])
def test_a_tag_says_what_to_do_and_to_which_update(folder, monkeypatch, capsys, tag, code):
    refused(PAGE)
    monkeypatch.setattr(post, "send", lambda *said: pytest.fail("a show posts nothing"))
    for key in ("DISCORD_WEBHOOK", "GITHUB_STEP_SUMMARY"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("TAG", tag)
    monkeypatch.setenv("DO", "post")  # a tag's run goes by its tag alone
    assert post.main(["run"]) == code


def test_the_workflow_titles_its_runs_as_the_guard_reads_them():
    flow = (ROOT / ".github" / "workflows" / "discord.yml").read_text(encoding="utf-8")
    assert "github.event_name == 'push' && github.ref_name || format('{0} {1}', inputs.do == 'post' && 'Post'" in flow
    assert 'tags: ["discord-show-*", "discord-post-*"]' in flow


@pytest.fixture
def workflow(folder, monkeypatch):
    """A run of the workflow: the update, the secret, and what was sent."""
    refused(PAGE)
    sent = []
    monkeypatch.setattr(post, "send", lambda *said: sent.append(said))
    monkeypatch.setattr(post, "posted_before", lambda name: False)
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("DISCORD_WEBHOOK", GOOD)
    return sent


@pytest.mark.parametrize("do", ["show", "post"])
@pytest.mark.parametrize("found", ["Art", "dungeon-bot", "DUNGEON-BOT "])
def test_a_wrong_name_is_refused_before_anything_is_sent(workflow, monkeypatch, capsys, do, found):
    monkeypatch.setattr(post, "webhook_name", lambda address: found)
    assert post.main([do, NAME]) == 1 and not workflow
    said = capsys.readouterr()
    assert f"::error::the webhook in DISCORD_WEBHOOK is named {found!r}" in said.out and "::notice::" not in said.out
    assert "secret-token" not in said.out + said.err


@pytest.mark.parametrize("do, notice, sends", [
    ("show", "Shown, not posted, as DUNGEON-BOT", 0), ("post", "Posted as DUNGEON-BOT", 1),
])
def test_the_right_name_goes_through_and_is_noted(workflow, monkeypatch, capsys, do, notice, sends):
    monkeypatch.setattr(post, "webhook_name", lambda address: "DUNGEON-BOT")
    assert post.main([do, NAME]) == 0 and len(workflow) == sends
    said = capsys.readouterr().out
    assert f"::notice::{notice}\n" in said and "secret-token" not in said


@pytest.mark.parametrize("do", ["show", "post"])
@pytest.mark.parametrize("address", ["", "https://example.com/secret-token"])
def test_in_the_workflow_a_missing_or_bad_secret_is_refused(workflow, monkeypatch, capsys, do, address):
    monkeypatch.setenv("DISCORD_WEBHOOK", address)
    monkeypatch.setattr(post, "webhook_name", lambda address: pytest.fail("there is nobody to ask"))
    assert post.main([do, NAME]) == 1 and not workflow
    said = capsys.readouterr()
    assert "::error::The secret DISCORD_WEBHOOK is " in said.out and "secret-token" not in said.out + said.err


def test_at_home_a_show_needs_no_secret_and_makes_no_annotation(folder, monkeypatch, capsys):
    refused(PAGE)
    monkeypatch.delenv("DISCORD_WEBHOOK", raising=False)
    assert post.main(["show", NAME]) == 0
    said = capsys.readouterr().out
    assert "It rolls" in said and "::" not in said


def test_a_name_not_told_is_no_post_that_may_have_gone_out(workflow, server, monkeypatch, capsys):
    address, got, answers = server
    ask = post.webhook_name
    monkeypatch.setattr(post, "webhook_name", lambda _: ask(address))
    for code, answer in ((404, b"{}"), (500, b""), (200, b"no")):
        answers.append((code, {}, answer))
        assert post.main(["post", NAME]) == 1 and not workflow
        said = capsys.readouterr()
        assert "::error::Discord " in said.out and "Look in the channel" not in said.out + said.err
    assert all(body is None for _, _, body in got)  # asked only, never posted


def test_an_annotation_is_one_line_and_holds_no_address(monkeypatch, capsys):
    other = "https://discord.com/api/webhooks/2/other-token"
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setenv("DISCORD_WEBHOOK", "not-an-address-secret-token\n")
    post.annotate("error", f"100%\r\n::notice::no not-an-address-secret-token {other}")
    assert capsys.readouterr().out == "::error::100%25%0D%0A::notice::no (address) (address)\n"
