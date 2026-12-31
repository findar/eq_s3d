# Updates

Short news about the work, for the owner's Discord channel. Each update is a page in this folder, with a picture
beside it if it has one. A post goes out only when somebody starts it: see [Posting](#posting).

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

The owner has said yes to updates once and for all. Whoever leads the work decides whether one is worth posting and
posts it, without asking. This repository is public, so a page is public as soon as it is pushed.

1. Write the page and the picture. `<name>` is the page's file name without `.md`.
2. Check them, and read the post as somebody in the channel would, with the picture open. Is it news to them, is it
   clear, and is the picture good? If not, mend it or drop it.

   ```
   python scripts/discord_post.py check
   python scripts/discord_post.py show <name>
   ```

3. Commit them on `master` and push. A tag posts only a commit that is on `master`.

   ```
   git add docs/updates/<name>.md docs/updates/<picture>
   git commit -F <message-file>
   git push origin master
   ```

4. Push the show tag. Nothing is posted. Read the run's summary: the words as Discord gets them, and the name the
   webhook posts under.

   ```
   git tag discord-show-<name>
   git push origin discord-show-<name>
   gh run list --workflow discord.yml --limit 3
   gh run watch <run-id> --exit-status
   gh run view <run-id> --web
   ```

   `gh run view <run-id> --log` prints the same words without a browser.

5. Push the post tag, and see that the run is green.

   ```
   git tag discord-post-<name>
   git push origin discord-post-<name>
   gh run list --workflow discord.yml --limit 3
   gh run watch <run-id> --exit-status
   ```

To start a tag's run again, after mending the page or a failed run, delete the tag in both places and repeat its
step: `git push origin --delete <tag>`, then `git tag -d <tag>`. If a post failed, look in the channel first: it may
be there. GitHub's own "Re-run" is refused for a post.

By hand, on GitHub: Actions, **Discord**, Run workflow, the update's name, and `show` or `post`. Or run
`gh workflow run discord.yml -f update=<name> -f do=post`.

An update goes out once, whichever way it was started. To send it again, start it by hand and tick `again`. A post
that is wrong is deleted in Discord.

## The webhook address

The channel's webhook address lives only in the repository secret `DISCORD_WEBHOOK`. Whoever has the address can
post to the channel, so it goes nowhere else: not in a file, a commit, a chat or a log. To add it:

1. On GitHub, open the repository's **Settings**.
2. Open **Secrets and variables**, then **Actions**.
3. Press **New repository secret**.
4. Give it the name `DISCORD_WEBHOOK`, paste the address, and save.

If the address gets out, delete the webhook in Discord and make a new one.
