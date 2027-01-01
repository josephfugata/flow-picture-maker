# Flow Picture Maker

![Stop making AI pictures one by one. Let Claude do it.](docs/banner.jpg)

Tell Claude what pictures you need, in normal words. It writes the prompts, makes the pictures in [Google Flow](https://flow.google.com) with your own account, checks them, and saves them with proper names. It is a free skill for [Claude Code](https://claude.com/claude-code), and you don't need to know how to code.

## Why I made this
I make story videos, and one story can need 12 pictures. Each picture was seven little jobs: paste the prompt, add the reference, pick the shape, click generate, wait, download, rename. For 12 pictures, that is 84.

I tried the other ways first:

| What I tried | What stopped me |
|---|---|
| **By hand in Flow** | Good pictures, but I did every paste, click and download |
| **Google's paid API** | Claude built a tool for it. I stopped there, because every picture costs money |
| **Google's Antigravity tool** | No extra cost on my plan, but after 10 pictures I had to wait hours for more |
| **Claude in Flow, with Flow's Download button** | I still had to click Save for every picture |

What worked: Claude uses Flow in its own built-in browser and collects the full-size pictures straight from the page. No Save clicks, and Flow showed 0 credits per picture on my account.

## How it compares

| | This skill | Typical browser extension | Google's API |
|---|---|---|---|
| **Who writes the prompts** | Claude, from your description | You | You, or your app |
| **Who checks the pictures** | Claude looks at each one and redoes the bad ones | You | You, or your app |
| **Cost per picture** | Flow showed 0 credits for us | Whatever Flow charges, plus the extension if it is paid | [About $0.034](https://aistudio.google.com/docs/pricing) (Nano Banana 2.1, 1K) |
| **What you set up** | Claude desktop app, a Google account with Flow, uv | An add-on with access to your browser | A billing account and a secret key |
| **When Flow's page changes** | Claude reads the page live, and a check names what to relearn | You wait for an update | Not affected |
| **Official** | No | No | Yes |

**Use something else when it fits better:**
- **An extension,** if you already have a long list of finished prompts and only need them run.
- **The API,** if you are building an app, need thousands of pictures, or need something Google officially supports.

This skill also uses your Claude plan while it works. Extensions differ, so check the one you have in mind; we compared what they commonly offer and did not test them. Prices were checked on December 26, 2026.

## See it

![A character sheet of a baker, and the same baker in her shop window](docs/example.jpg)

*The two pictures in `example/`: Claude made the sheet on the left, then attached it so the scene on the right shows the same woman.*

## What it does
- **Keeps characters the same.** It makes a character sheet first and attaches it to every later picture of that person.
- **Uses your own pictures.** Give it a photo or an older character sheet and Claude uploads it to Flow as a reference, with no file window and without touching your clipboard.
- **Works side by side.** It sends orders without waiting for each one. In our test, four pictures took about a minute.
- **No Save window.** It collects the full-size pictures through the open page, four to six at a time.
- **Checks before it spends.** A quick page check stops if pictures cost credits, the wrong model or shape is chosen, or a robot check appears.
- **Looks up what worked before.** Before trying a failed step again, Claude checks a list of known fixes, which saves tokens. If you want, your copy can also learn from its own runs; that is off until you ask for it.
- **Copes with a new layout.** Claude reads the buttons live. If a name changes, the check says which, and the skill explains how to relearn only that part.

## You need
- The Claude desktop app, with Claude Code and its built-in browser (update it if Claude has no `file_upload` tool)
- A Google account that can use Flow
- [uv](https://docs.astral.sh/uv/), which runs the small Python helper

## Install
```bash
git clone https://github.com/josephfugata/flow-picture-maker ~/.claude/skills/flow-picture-maker
```
Start a new Claude Code session. To update later, run `git pull` in that folder.

## Use
Tell Claude what you want, for example:

> Use flow-picture-maker to make six pictures for my story about a baker. Keep her the same in all of them.

To start from a picture you already have:

> Use flow-picture-maker. Upload ~/Pictures/baker.jpg to Flow and make her riding a bicycle.

Claude writes the orders in `flow/orders.json`, opens Flow, asks you to sign in if needed, and puts the results in `flow/results/`. See [`example/flow/orders.json`](example/flow/orders.json) for the format and [`SKILL.md`](SKILL.md) for the full steps.

## What it needs from you
Say what you want, then leave it alone. Claude decides the small things, repairs what goes wrong, and tells you at the end what it chose.
- **Sign in to Google once,** in Claude's own browser. It carries on by itself when you are in. It remembers which account you used, as a fingerprint and not the address, and it asks which account to use at the start of every run. To skip the question, name it: "use my work account".
- **Name a backup account if you have one.** At the start it reads the credits, compares them with the whole job, and asks once: is this the right account, and which one may take over when the credits run out? It tests the backup while you are there, so a long job can finish without you. It never moves to an account you did not approve.
- **Allow it once.** The first time, Claude Code asks if it may open `flow.google.com` and run `flow.py`. If you trust the skill, choose the option that remembers your answer. The skill never changes these permissions by itself.
- **It stops for you only** at a robot check or warning, a credit cost for pictures, or new terms of service from Google.

## Let your copy improve itself (optional)
**This is off until you ask for it.** Claude mentions it once, after your first finished set of pictures. To use it, say:

> Turn on learning for flow-picture-maker.

- **When it is on,** trouble such as a lost click or a redo is noted in `ledger.jsonl` in the skill's folder, with the cause, the fix and how many tries failed. The notes stay on your computer. Nothing is sent to us or anyone else.
- **To use the notes,** tell Claude "Apply the flow-picture-maker mistakes". It shows you what was caught, then corrects your copy. A change is kept only if every test passes, and the safety limits can't be changed this way.
- **It never changes itself on its own.** A change is a commit in your copy, so you can undo it. A later `git pull` may need a merge.
- **To stop,** say "Turn off learning for flow-picture-maker". Delete `ledger.jsonl` to remove the notes.

Fixes so far are in [`MISTAKES.md`](MISTAKES.md); the steps are in [`APPLY.md`](APPLY.md).

## Check it before you install
Have your agent read [`SECURITY.md`](SECURITY.md) and compare it with the code. It lists everything this skill runs, reads and writes, and the parts that deserve a closer look.

## Good to know
- **Tested** on December 26 and 28, 2026, on a Mac, with Nano Banana 2.1 at medium thinking, in 16:9, 9:16 and 1:1. Uploading was tested with two JPEGs of under 1 MB. Other shapes, other picture types, Windows and Linux are not tested yet.
- **Animating a still** (say "animate this picture in Flow"): a 3-second video that starts exactly on your picture, directed like a film shot. It costs Flow credits (9 when we tried), so it works within a limit and never buys more. How: [ANIMATE.md](ANIMATE.md).
- **Cost:** Flow showed 0 credits per picture on the account we used. Yours may differ. The skill stops and asks if Flow shows a cost.
- **Another model:** change `model` and `chosen` in `flow-page.json`.
- **Google's rules:** Google may limit or not allow automated use of Flow. Read its terms and use this at your own risk. The skill works at a normal pace and never tries to get past a robot check.
- **Uploads:** one picture at a time, 10 MB at most. They go to your own Flow project, under Google's terms. The skill accepts Flow's "Rights to use this image" notice for you, so **you are responsible** for having the rights to what you upload and for fair use.
- **Private by design:** it uses the browser you signed in to. It never reads your password, cookies or sign-in tokens.

## Test it
```bash
uv run --no-project --with playwright --with pillow python tests/check_flow.py
uv run --no-project --with playwright --with pillow python tests/check_upload.py
uv run --no-project --with playwright --with pillow python tests/check_tools.py
uv run --no-project --with playwright --with pillow python tests/check_video.py
uv run --no-project --with playwright --with pillow python tests/check_account.py
uv run --no-project --with playwright --with pillow python tests/check_learn.py
uv run --no-project --with playwright --with pillow python tests/check_safe.py
```
These run the page check, the upload step and the short page commands against pretend pages, and learning in a throwaway copy, and look for code that has no place here, so they need no account. They use Playwright's headless browser; if you don't have it, run `uvx playwright install chromium-headless-shell` first.

## Contributing
Flow changes often. If the check reports `FLOW CHANGED`, a pull request that corrects `flow-page.json` helps everyone. So does a new row for `MISTAKES.md`; keep names, clients and links out of it.

## License
[MIT](LICENSE). This is an unofficial project, not made or endorsed by Google or Anthropic.
