# When to post, and what a post may say

The rules for eq_s3d's posts to the owner's Discord channel, set 2026-12-31. The page format and the commands are
in [the README](updates/README.md); where it disagrees with this page, this page wins.

Only the session that leads this repository posts. Nobody asks for approval: judge each post, then send it or
hold it.

## The bar: all three

- **Information:** it tells something no earlier post has told. The Discord workflow's post runs show what went
  out and when: the green ones, and the red ones that "Sending" step 4 treats as posted.
- **Interest:** one sentence can say what somebody can now see, do or make. A fix, a cleanup, a count or a passed
  test alone doesn't count.
- **Quality:** the words are clear. A picture is welcome but not needed. If there is one, it is sharp on a phone
  and shows what the words say.

If it passes, post it. If not, hold it, say why in one line of the next report to the owner, and look again when
more lands. If it reads like the last post with the nouns swapped, join the two or find another angle. There is no
limit on how often: a post goes out as soon as it is ready and passes the bar.

For this repository a post is about a release with something new, or something big that people can build or walk
through in the browser.

## True

- Check every claim and number against `master`. The title claims no more than the text.
- Never say that something can't be downloaded, isn't out or isn't available yet. Mention a download or a link only
  when people can use it now, and don't write as if they can when they can't.
- If the owner hasn't tried a feature, or it isn't known, say that it may still change, and not why.
- Name at most one next thing, and only if work on it has begun. No dates, prices, platforms or "release is close".
- No test results, in any words: no scores, "passes", "holds up" or "finished". Say what a visitor can see.

## Pictures

- A dungeon is art too: show only styles the owner accepted, where the repository says so. A review, a judge or a
  test isn't the owner. Until then, use words and the link.
- Never a real EverQuest zone, and nothing from EverQuest's files.
- Work by others only with a licence that allows use in a game for sale. Name the maker in the text and in the
  page's `credit` line.
- The description names everything the picture shows. Count it.

## Leave out

- How the work is made or judged, and any hint of handwork: "hand-made", "painted", "our artist".
- Any name for the game: write "the game".
- Links other than <https://findar.github.io/eq_s3d/>, secrets, private people, @mentions, questions to readers.

## Writing

For somebody who likes games and has never seen code. Two to six short sentences: the news, what it looks like,
stop. No warm-up, praise, "not just X but Y", dashes joining clauses, lists padded to three, bold labels, emoji or
summing up. Invent no feelings or stories.

## Sending

1. Write the page, run `check` and `show` here, and judge it. Open the link and try what the post says. This
   repository is public, so judge the page before it is pushed. Then put it on `master`.
2. Run the workflow with `show`. It must name DUNGEON-BOT exactly. If it doesn't, or the secret is missing, hold
   the post and tell the owner.
3. Post it once. Give the owner its title in the next report.
4. If the run is red, read the tool's own message. If it says "Look in the channel", or the tool left no message,
   treat it as posted: don't retry, and ask the owner to look. If it says "posted before", stop. Never tick `again`
   unless the owner says the post isn't there. After any other message nothing went out: mend it and send again, or
   tell the owner if it can't be mended. If the tagged commit is not on `master`, push it there and tag again.

## If a post was wrong

A post can't be edited or deleted from here; the owner can delete it. Mend the page and the cause before posting
again. A pushed page that breaks a rule is mended at once, posted or not. If the first line below fits, do only
that, and post no correction until the owner has answered. Otherwise do every line that fits.

- **It shows something under "Leave out", EverQuest's files, or art that isn't accepted or licensed:** tell the
  owner at once, and in each report until there is an answer. For a secret, say which one to replace. Mention none
  of it in a post.
- **It misleads about what people can see, play or download, or when, or a credit is missing:** post a one-line
  correction as soon as it is found: what was wrong and what is right. The bar doesn't apply.
- **Another wrong fact, or a next thing that was dropped:** put it right in the next post.
- **Wrong bot:** tell the owner. **A typo or a picture's description:** mend the page only.
