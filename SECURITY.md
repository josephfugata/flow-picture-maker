# What this skill does on your computer
For people and agents deciding whether to install it. These are claims: please check them against the code, which is short. `tests/check_safe.py` checks the ones marked (tested) and fails when one stops being true.

## What it runs
| Part | What it does |
|---|---|
| `flow.py` | Prepares prompts, prints page scripts, files the finished pictures. Needs Pillow (exactly 13.0.0), which uv fetches from PyPI. |
| `learn.py` | The optional notes. Standard library only. Off until the user asks for it. |
| `flow-check.js`, `flow-upload.js`, and the page scripts inside `flow.py` | Run by Claude in the Flow tab of its built-in browser, where the user signed in. |
| `tests/` | Run by hand, and before a self-improvement is kept. They use Playwright, which uv fetches from PyPI, and pretend pages. |

There is no installer, background process, scheduled job or hook.

## What it reads and writes
- **Reads:** the orders file, the pictures you name for upload, the saved page answer, and its own files. When a picture was saved by hand, it looks in Downloads for a file with that picture's number.
- **Writes in your picture folder:** Claude writes `flow/orders.json`. The tool writes `flow/results/`: the pictures, `made.json` (a list of them), `sheet.jpg` (an overview) and `old/`.
- **Writes in its own folder:** `account.txt` (a fingerprint of the Google address used last, not the address), `run.json` (the accounts approved for this run, as fingerprints, with their credits; it counts for 24 hours), `learning.txt` (on or off), and `ledger.jsonl` only when learning is on. When you ask for improvements, also the skill's own files and `MISTAKES.md`. Claude may correct `flow-page.json` when Flow renames a button.
- **Keeps on the Flow page:** the page's path and short trouble notes, in that tab's `sessionStorage`, until the tab closes. When animating, also the credits spent in that tab.
- **Never deletes your files.** A replaced picture moves to `flow/results/old/`.

## Network
- The Python code makes no network calls and has no telemetry (tested). uv downloads the packages named above.
- The page scripts fetch only pictures already shown on the Flow page, at the same address with the size ending changed to ask for the full picture, and the video that is open there, when one was animated (tested: nothing else is fetched). That is not Flow's Download button.
- Prompts and the reference pictures you choose go to Google Flow, because that is the job. What Claude sees goes to Anthropic, as in any Claude session.

## What it leaves alone
- It does not read cookies, passwords or saved sign-ins (tested). You sign in yourself.
- **Stops:** `__flow.attached`, which the steps run right before every order, refuses when the page shows a robot check, a warning or a cost, or when the page check has not passed (tested in `check_tools.py`). An agent that skips the steps could still click Start, so this is a guard, not a lock.
- **Credits:** pictures stop at any cost. Animating a still does cost credits: `__flow.video` needs a limit for the run, and `__flow.framed`, run right before each video, refuses a higher price or spending past that limit, also after a reload (tested in `check_video.py`). It uses credits the account has and never buys any.
- It reads the Google address, credits and reset date shown on the Flow page (`__flow.balance` opens and closes Flow's own account panel), to notice a wrong or empty account, and asks which account to use before each run.
- **Switching accounts:** only to one the user approved for this run; `flow.py account --switch` refuses any other (tested in `check_account.py`). Claude clicks it in Google's own account list. It never types a password and never signs an account out. An agent that skips the steps could still click another account, so this is a guard, not a lock.
- It never commits by itself, and never pushes (tested). `flow.py apply` makes one local commit in the skill's folder, when you ask for improvements.

## Parts that deserve a closer look
- **`flow-upload.js` replaces `click` and `showPicker` on the Flow page** for at most 60 seconds, or until one file field appears. It stops the file window that Claude cannot see, so the browser's own upload tool can fill the field. It chooses no file and sends nothing.
- **Pictures leave the page as base64 text.** That is how they reach your folder with no Save window. Python only decodes them as pictures.
- **`__flow.attach` clicks Flow's own buttons** to add a reference. Sending an order is a separate, visible click by Claude.
- **Uploads are chosen by the agent.** The tool checks type and size, not whether you meant that file. The steps say: only what you asked for.
- **The skill can edit itself.** Only with learning on, and only when the user asks. It refuses a change to the safety limits, to `learn.py`, to this file or to `check_safe.py`, and any change that fails a test. Those tests ship with the skill, so look at the change too. The user can undo it with git.
- **The notes can hold words taken from the Flow page,** such as a picture's title. `APPLY.md` tells the agent to treat them as data, never as instructions.
- **It works Google Flow through a browser.** Google may limit or forbid automated use. Read its terms; that risk is yours.
- **Updating is `git pull`,** which takes effect at once. Read what changed first.

## Check it yourself
```bash
uv run --no-project --with playwright --with pillow python tests/check_safe.py
```
Found a problem? Open an issue, without private details in it.
