# Flow Picture Maker

A skill for [Claude Code](https://claude.com/claude-code). Give it a list of pictures, and Claude makes them in [Google Flow](https://flow.google.com) with your own Google account: it types the prompts, attaches the references, and saves the full-size files under the right names.

![A character sheet of a baker, and the same baker in her shop window](docs/example.jpg)

*The two pictures in `example/`: Claude made the sheet on the left, then attached it so the scene on the right shows the same woman.*

## What it does
- **Keeps characters the same.** It makes a character sheet first and attaches it to every later picture of that person.
- **Uses your own pictures.** Give it a photo or an older character sheet and Claude uploads it to Flow as a reference, with no file window and without touching your clipboard.
- **Works side by side.** It sends orders without waiting for each one. In our test, four pictures took about a minute.
- **No Save window.** It collects the full-size pictures through the open page, about six at a time.
- **Checks before it spends.** A quick page check stops if pictures cost credits, the wrong model or shape is chosen, or a robot check appears.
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

## Good to know
- **Tested** on December 26, 2026, on a Mac, with Nano Banana 2.1 at medium thinking, in 16:9, 9:16 and 1:1. Uploading was tested with two JPEGs of under 1 MB. Other shapes, other picture types, Windows and Linux are not tested yet.
- **Cost:** Flow showed 0 credits per picture on the account we used. Yours may differ. The skill stops and asks if Flow shows a cost.
- **Another model:** change `model` and `chosen` in `flow-page.json`.
- **Google's rules:** Google may limit or not allow automated use of Flow. Read its terms and use this at your own risk. The skill works at a normal pace and never tries to get past a robot check.
- **Uploads:** one picture at a time, 10 MB at most. They go to your own Flow project, under Google's terms.
- **Private by design:** it uses the browser you signed in to. It never reads your password, cookies or sign-in tokens.

## Test it
```bash
uv run --no-project --with playwright --with pillow python tests/check_flow.py
uv run --no-project --with playwright --with pillow python tests/check_upload.py
```
These run the page check and the upload step against pretend pages, so they need no account. They use Playwright's headless browser; if you don't have it, run `uvx playwright install chromium-headless-shell` first.

## Contributing
Flow changes often. If the check reports `FLOW CHANGED`, a pull request that corrects `flow-page.json` helps everyone.

## License
[MIT](LICENSE). This is an unofficial project, not made or endorsed by Google or Anthropic.
