# Updates

Short news about the work, for the owner's Discord channel. Each update is a page in this folder, with a picture
beside it if it has one. Nothing here posts itself: see [Posting](#posting).

An update is written for a big step only, such as a set of themes passing the blind look, or a release. A single
slice gets none.

## Writing one

Name it by date and subject, `<YYYY-MM-DD>-<a-few-words>.md`.

- **The title** is the first line, after one `#`.
- **The text** says in a few plain sentences what is new and what comes next, for somebody who likes games and has
  never seen the code.
- **The picture** is at most one Markdown image, a PNG or JPEG in this folder, with words in the brackets for
  somebody who can't see it.
- **The note** at the end is a comment that starts with `post`, with one line each:

| Line | Says |
|---|---|
| `from` | which part of the work it is. It stands under the post. Leave it out for none |
| `accepted` | for a picture: the file in the repository where the owner's yes is written down, then words from it, as `<file>: <words>, <words>`. All the words stand on one line of that file |
| `credit` | for a picture: `own`. For work by somebody else, the maker's name as in the table of [`CREDITS.md`](../../CREDITS.md) |

The note looks like this, on lines of its own: `<!-- post`, then the lines above, then `-->`.

## What a post may show and say

- Nothing taken from an EverQuest install.
- No picture of a real EverQuest zone, and no client art.
- A picture shows only levels made with our own accepted pictures.
- No words about the tools the work is made with, and no claim such as "hand-made", which is not true of
  everything here.
- Links only to <https://findar.github.io/>.

`python scripts/discord_post.py check` finds some of this: a missing yes or credit, barred words, other links, a
text over 1200 letters, and notes hidden in a picture. It can't see whose art a picture shows.

## Posting

This repository is public, so a draft is public as soon as it is pushed.

1. Write the page and the picture, and leave both uncommitted.
2. Run `python scripts/discord_post.py show <name>`, where `<name>` is the file name without `.md`.
3. Show the owner the whole text and the picture, and wait for a yes.
4. Commit and push them to `master`. The workflow posts only from there.
5. On GitHub: Actions, **Discord**, Run workflow, the update's name, and `post`. Or run
   `gh workflow run discord.yml -f update=<name> -f do=post`.

An update goes out once. To send it again, tick `again`. A post that is wrong is deleted in Discord.

## The webhook address

The channel's webhook address lives only in the repository secret `DISCORD_WEBHOOK`. Whoever has the address can
post to the channel, so it goes nowhere else: not in a file, a commit, a chat or a log. To add it:

1. On GitHub, open the repository's **Settings**.
2. Open **Secrets and variables**, then **Actions**.
3. Press **New repository secret**.
4. Give it the name `DISCORD_WEBHOOK`, paste the address, and save.

If the address gets out, delete the webhook in Discord and make a new one.
