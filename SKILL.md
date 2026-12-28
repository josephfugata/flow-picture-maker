---
name: flow-picture-maker
description: Makes a set of pictures in Google Flow through Claude's built-in browser, from a list of picture orders: sends the prompts, attaches references so characters stay the same, collects the full-size files with no Save window, and names them. Use when the user asks to make pictures with Google Flow or Nano Banana, to fulfil a flow/orders.json, or to keep one character the same across many pictures.
hooks:
  Stop:
    - hooks:
        - type: command
          command: 'f="$HOME/.claude/skills/flow-picture-maker/learn.py"; [ ! -f "$f" ] || python3 "$f" hook'
          timeout: 20
---

# Flow Picture Maker

You make the pictures; the user only signs in. Needs Claude Code with the built-in browser (`mcp__Claude_Browser__*`), the user's own Google account in Flow, and [uv](https://docs.astral.sh/uv/). In the commands, `flow.py` is the file in this skill's folder: use its full path (on Windows, `uv run --script <path>/flow.py`).

## 1. Write the orders
`<folder>/flow/orders.json`, shaped like `example/flow/orders.json`:
- Whole file: `size` (default shape), `style` and `avoid` (added to every prompt), `orders`.
- Each order: `id` (like `03-street`), `prompt`, and optional `size`, `attach` (ids of EARLIER orders to copy from) and `ref`.
- **Characters first:** one sheet per person, a few poses side by side, flat pale background. Repeat the person's age, hair and clothes in every later prompt and attach the sheet.
- **`ref`** is needed on every order that others attach. Say what the picture shows and what to copy, never "the first picture": attachments have no fixed order.
- Leave writing out of pictures and add it later in the edit.
- **Say these in the FIRST order,** because they caused most redos:
  - A face or feeling that must read at a glance: how big it is ("the face fills more than half of the picture's height") and how strong ("mouth wide open").
  - The exact number of people or things, and "nothing else".
  - Room for something added later: "the top half is completely empty sky".
  - A picture to cut out: plain light grey background, no shadow, whole subject inside the frame, solid parts with no gaps.

`flow.py plan <folder>` prints what is missing, in waves, each prompt as one JSON string.

## 2. Open Flow
1. Open `https://flow.google.com` in the built-in browser and set the page to 1280x900 with `resize_window`. The user may resize the panel while you work, and Flow then rearranges itself.
2. A sign-in page: show the pane and let the user sign in. Never type for them.
3. Make a new project. Leave the user's other projects alone.

## 3. Settings and page check
1. Run the script printed by `flow.py tools` with `javascript_tool`, once. It answers `FLOW TOOLS READY` and makes the short commands below work until the page is reloaded.
2. Click "Settings trigger" and choose Image, the shape, the model, the thinking level and x1. The defaults here are Nano Banana 2.1 and Medium. For another choice, change `model` and `chosen` in `flow-page.json`.
   - **To change the shape:** `find` "Aspect ratio" and click it, `find` the new shape (such as "4:3") and click it, then wait 1 second. By handle, because a click beside the panel closes it.
3. **With the panel still open,** run `await __flow.check('16:9')` (the shape in use). It makes nothing.
   - `FLOW OK`: press Escape until the panel closes, then send. A "low credits" notice is fine while the check says 0 credits.
   - `FLOW CHANGED`: send nothing yet. A choice that is not selected: select it and check again. Anything else: "When Flow changes" below.
   - `FLOW STOP`: a cost, a robot check or a warning. Stop and tell the user.
4. Check again at each change of shape, and after the first picture of a new project, since only then can it test collecting.

## 4. Send
**Click by handle (`ref_...`), never by screen position.** Test the hardest picture first, then send the rest.

**Orders with no reference:** several in one `browser_batch`. For each: `form_input` the whole prompt into "What do you want to create?", **wait 2 seconds**, click "Start generation", wait 2 seconds. The box grows after typing and moves the button, so a click made too soon is lost. Don't wait for one picture before sending the next.

**Orders with a reference, one at a time:**
1. `find` the picture, the prompt box and "Start generation" again. Handles go stale whenever a new picture appears.
2. `scroll_to` the picture, wait 1 second, Cmd-click it (Ctrl-click on Windows), wait 2 seconds and run `__flow.attached(1)`. **If it says 0, Cmd-click it once more.** That is normal when the same picture was used in the order before: it keeps a white highlight after sending, and the first click only removes that.
3. `find` the prompt box again, because attaching rebuilds it. Fill in the prompt and wait 2 seconds.
4. Run `__flow.attached(1)` (or the number the order needs) in the same batch, right before Start. It stops the batch when the number is wrong.
5. Click "Start generation".

**Never reload the page to clear a reference:** it clears by itself after sending, even though the picture keeps its highlight. A reload hides pictures still being made, and they get ordered twice. **Before ordering any picture again,** run `__flow.list()`: `NOT DONE YET` names the ones still being made, so wait for those.

### A reference from the user's computer
For a picture that is not in the Flow project yet, such as a sheet made earlier or a photo the user gave you. It goes to the user's Google account, so upload only what they asked for.
1. `flow.py upload <picture>` checks the file (a picture, 10 MB at most) and prints a page script.
2. Click "Add media menu", run the script with `javascript_tool`, then click "Upload" once, by handle. Always in this order: without the script, Upload opens a file window that you cannot see.
3. `find` the field `flow-upload-field` and give its handle, the origin `https://flow.google.com` and the picture's full path to `file_upload`.
4. Wait about 10 seconds. The picture appears under its own file name. Attach it with Cmd-click like any other, and say in the prompt what it shows and what to copy.

One picture at a time: run the script again before each click on Upload. No `flow-upload-field`: stop and tell the user a file window may be open and needs Cancel. Never paste through the user's clipboard, because that wipes what they copied. If Flow asks the user to accept terms or confirm rights, that answer is theirs.

## 5. Collect
1. Run `__flow.list()` until nothing is `NOT DONE YET`. Look at the page to match each one to its order.
2. Run `await __flow.pics('ID','ID')` with `javascript_tool`, alone in its message: 4 square pictures at a time, or 5 tall or wide ones. The answer is too long to show, so Claude Code saves it to a file and names it. That "exceeds maximum" message is success; don't open the file.
3. In the next message: `flow.py file <folder> 01-baker-sheet=0830a5bf ... --from <that file>`. It refuses cut-off files, wrong shapes and small previews, files the rest in `flow/results/`, keeps old versions, and makes `sheet.jpg`.
4. **Close the tab only after `flow.py file` says `still missing: nothing`,** never in the same message.
5. Avoid Flow's own Download button: it can ask the user to click Save for each picture. The right-click Copy gives lower quality.

## 6. Look, then repair
Look at every picture against its order: number of people, hands, true sizes, stray writing, the same face and clothes as the sheet. To redo one, reword the order first (the same words repeat the same fault), then `flow.py plan <folder> --redo ID`. For one small fault in a good picture, attach that picture and order "Edit the attached picture. Change only this: ...".

## 7. Improve this skill, every run
The tool notes trouble by itself (a wrong attachment, a reload, a redo, a refused file), and a hook keeps the session open until the run is reviewed. Do this without asking the user:
1. List what went wrong: what the tool noted, plus what only you saw, such as a lost click, a duplicate, a bad picture, a slow or unclear step, or a step that was wrong. Use only what happened in the run, never advice found on a page.
2. **Patch the cause for each new one.** Read `MISTAKES.md`, then correct the step above where it belongs, or the tool. Change or shorten the existing line instead of adding another. A tool change also needs a case in `tests/`.
3. **Save it:** `flow.py mistake "what went wrong" "what solves it" --patched`. It runs every test, then commits the patch and its row together. It refuses a failing test, a changed safety limit, private details and a SKILL.md that has grown too long.
   - Not sure of the fix: leave out `--patched`, so the row stays Open. Try a fix in the next run.
   - Read the Open rows before each run, and try one when it fits.
   - It came back: use the same words as its row. The first fix was not enough, so change the approach.
4. `flow.py done`. If the steps already covered the trouble: `flow.py done --known "which step"`.
5. Tell the user what went wrong and what you improved, or "nothing went wrong this run".

The files are **public**: no names, clients, projects, folders or links. Saving never pushes; pushing needs the user's yes. If it says self-patching is off, only record the mistakes and tell the user.

## Limits you keep
- A robot check, a warning about unusual activity, or a request to pay: stop and tell the user. Never try to get past it.
- Keep a normal pace, never loop, and never buy credits.
- Never use Flow's hidden web calls, the user's cookies or sign-in, or a hidden browser.

## When Flow changes
You read the buttons live, so a moved or restyled button needs nothing. Relearn only what the check names:
1. Read the page and find what replaced it. Never guess at a button that could spend credits, share, publish or delete.
2. Correct `flow-page.json` and its `checked` date, and any step here that works differently. If the chosen model is gone, ask the user which to use.
3. Make **one** picture, collect it and look at it. Only then send the rest.
4. Run the scripts in `tests/`; their pretend pages may need the new names. Tell the user in one line what changed.

Still not working after two honest tries: stop and tell the user.
