---
name: flow-picture-maker
description: Makes a set of pictures in Google Flow through Claude's built-in browser, from a list of picture orders: sends the prompts, attaches references so characters stay the same, collects the full-size files with no Save window, and names them. Use when the user asks to make pictures with Google Flow or Nano Banana, to fulfil a flow/orders.json, or to keep one character the same across many pictures.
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

`flow.py plan <folder>` prints what is missing, in waves, each prompt as one JSON string.

## 2. Open Flow
1. Open `https://flow.google.com` in the built-in browser and set the page to 1280x900 with `resize_window`. The user may resize the panel while you work, and Flow then rearranges itself.
2. A sign-in page: show the pane and let the user sign in. Never type for them.
3. Make a new project. Leave the user's other projects alone.

## 3. Settings and page check
1. Click "Settings trigger" and choose Image, the shape, the model, the thinking level and x1. The defaults here are Nano Banana 2.1 and Medium. For another choice, change `model` and `chosen` in `flow-page.json`.
2. **With the panel still open,** run the script printed by `flow.py check 16:9` (the shape in use) with `javascript_tool`. It makes nothing.
   - `FLOW OK`: press Escape until the panel closes, then send.
   - `FLOW CHANGED`: send nothing yet. A choice that is not selected: select it and check again. Anything else: "When Flow changes" below.
   - `FLOW STOP`: a cost, a robot check or a warning. Stop and tell the user.
3. Check again at each change of shape, and after the first picture of a new project, since only then can it test collecting.

## 4. Send
- For each order: `form_input` the whole prompt into the box "What do you want to create?", then click "Start generation". Don't wait between orders of one wave; put several in one `browser_batch`, about 4 seconds apart.
- **References:** Cmd-click (Ctrl-click on Windows) the finished picture on the page. A small copy must show in the prompt box before you fill in the prompt.
- **Click by handle (`ref_...`), never by screen position.** Handles change after clearing, attaching or resizing, so find them again right before each click.

### A reference from the user's computer
For a picture that is not in the Flow project yet, such as a sheet made earlier or a photo the user gave you. It goes to the user's Google account, so upload only what they asked for.
1. `flow.py upload <picture>` checks the file (a picture, 10 MB at most) and prints a page script.
2. Click "Add media menu", run the script with `javascript_tool`, then click "Upload" once, by handle. Always in this order: without the script, Upload opens a file window that you cannot see.
3. `find` the field `flow-upload-field` and give its handle, the origin `https://flow.google.com` and the picture's full path to `file_upload`.
4. Wait about 10 seconds. The picture appears under its own file name. Attach it with Cmd-click like any other, and say in the prompt what it shows and what to copy.

One picture at a time: run the script again before each click on Upload. No `flow-upload-field`: stop and tell the user a file window may be open and needs Cancel. Never paste through the user's clipboard, because that wipes what they copied. If Flow asks the user to accept terms or confirm rights, that answer is theirs.

## 5. Collect
1. List what is there: `[...document.querySelectorAll('img[data-media-id]')].map(i=>i.dataset.mediaId.slice(0,8)+' '+i.closest('[role=group]')?.getAttribute('aria-label'))`. Look at the page to match each one to its order.
2. Run the script printed by `flow.py js` (or `flow.py js ID ID` for some) with `javascript_tool`, alone in its message. The answer is too long to show, so Claude Code saves it to a file and names it. About 6 pictures fit at once.
3. In the next message: `flow.py file <folder> 01-baker-sheet=0830a5bf ... --from <that file>`. It refuses cut-off files, wrong shapes and small previews, files the rest in `flow/results/`, keeps old versions, and makes `sheet.jpg`.
4. Avoid Flow's own Download button: it can ask the user to click Save for each picture. The right-click Copy gives lower quality.

## 6. Look, then repair
Look at every picture against its order: number of people, hands, true sizes, stray writing, the same face and clothes as the sheet. To redo one, reword the order first (the same words repeat the same fault), then `flow.py plan <folder> --redo ID`. Close the tab when done.

## Limits you keep
- A robot check, a warning about unusual activity, or a request to pay: stop and tell the user. Never try to get past it.
- Keep a normal pace, never loop, and never buy credits.
- Never use Flow's hidden web calls, the user's cookies or sign-in, or a hidden browser.

## When Flow changes
You read the buttons live, so a moved or restyled button needs nothing. Relearn only what the check names:
1. Read the page and find what replaced it. Never guess at a button that could spend credits, share, publish or delete.
2. Correct `flow-page.json` and its `checked` date, and any step here that works differently. If the chosen model is gone, ask the user which to use.
3. Make **one** picture, collect it and look at it. Only then send the rest.
4. Run `tests/check_flow.py` and `tests/check_upload.py`; their pretend pages may need the new names. Tell the user in one line what changed.

Still not working after two honest tries: stop and tell the user.
