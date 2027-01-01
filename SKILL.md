---
name: flow-picture-maker
description: Makes a set of pictures in Google Flow through Claude's built-in browser, from a list of picture orders: sends the prompts, attaches references so characters stay the same, collects the full-size files with no Save window, and names them. Also animates a still into a short video that starts on that picture, within a credit limit. Use when the user asks to make pictures with Google Flow or Nano Banana, to animate a still frame or picture in Flow, to fulfil a flow/orders.json, or to keep one character the same across many pictures.
---

# Flow Picture Maker

You make the pictures; the user only signs in. Needs Claude Code with the built-in browser (`mcp__Claude_Browser__*`), the user's own Google account in Flow, and [uv](https://docs.astral.sh/uv/). In the commands, `flow.py` is the file in this skill's folder: use its full path (on Windows, `uv run --script <path>/flow.py`).

## Work without asking
Once this is running, the user should not be needed. Ask nothing you can decide, look up or repair yourself.
- **Decide, don't ask:** the number of pictures, shape, style, wording, order and names. Take them from the request, then from the user's files, then the defaults here. Say in your last message what you chose.
- **Problems are yours:** use `flow.py known`, then the steps below. At most two redos of one picture; then keep the best and say what is still off.
- **A refused subject or a missing model:** take the closest one that Flow accepts at 0 credits, go on with the rest, and say so at the end.
- **Don't end your turn while pictures are being made.** Wait in the browser and look again.
- **Only these need the user:** saying which Google account to use and which may take over (step 2, always, before anything else), signing in or switching to it, a robot check or warning, a credit cost (except an animation they or their project's rules asked for, within its limit), and Flow's own terms or rights questions. Say it in one line, finish whatever can go on without it, and never work around it.

**Asked to animate a still, or to make a video from a picture?** Follow [ANIMATE.md](ANIMATE.md): how to direct the shot, the prompt, the spending limit, collecting and the edit.

## 1. Write the orders
`<folder>/flow/orders.json`, shaped like `example/flow/orders.json`:
- Whole file: `size` (default shape), `style` and `avoid` (added to every prompt), `orders`.
- Each order: `id` (like `03-street`), `prompt`, and optional `size`, `attach` (ids of EARLIER orders to copy from) and `ref`.
- **Characters first:** one sheet per person, a few poses side by side, flat pale background. Repeat the person's age, hair and clothes in every later prompt and attach the sheet.
- **`ref`** is needed on every order that others attach. Say what the picture shows and what to copy, never "the first picture": attachments have no fixed order.
- Leave writing out of pictures and add it later in the edit.
- **Say these in the FIRST order,** because they caused most redos:
  - A face or feeling that must read at a glance: put it first and alone ("extreme close-up of one face, it fills the picture from top to bottom"), say how strong ("both rows of clenched teeth showing"), and let anything else show only at an edge.
  - The exact number of people or things, and "nothing else".
  - Room for something added later: "the top half is completely empty sky".
  - Changing a person in a photo: say which side of the body we see. From behind: "his back is to the camera; no face and no chest visible". Give the place of the head in percent of the width and height. Otherwise the new figure turns to face the camera.
  - A picture to cut out: plain light grey background, no shadow, whole subject inside the frame, solid parts with no gaps.

`flow.py plan <folder>` prints what is missing, in waves, each prompt as one JSON string.

## 2. Open Flow
1. Open `https://flow.google.com` in the built-in browser and set the page to 1280x900 with `resize_window`. The user may resize the panel while you work, and Flow then rearranges itself.
2. **The right Google account, with enough credits. Do this first, before the long work,** so the user can answer and leave. In a bigger job (a batch of videos, a run while the user is away) do it at the very start of that job, before research or editing.
   1. Work out what the WHOLE job needs: pictures 0, each video its price times two (one redo). Nothing known yet: 18 per video of 3 seconds.
   2. Open any project (none: make one), run the script from `flow.py tools`, then `await __flow.balance()`. It answers with the address, the credits and the reset date, and spends nothing. Then `flow.py account "<that address>" --credits N --need N --resets "..."`.
   3. **Always ask, once per run, in ONE question,** and wait: which account to use, and which one may take over if its credits run out. Show the address, its credits, what the job needs and the reset date. Offer: this account; this account plus a backup; another account. Name the others from Google's account list (see "Switch accounts"). `NOT ENOUGH CREDITS`: say so first and recommend the switch or a backup. `SAME` and `ENOUGH` are not an answer.
      Don't ask again only when the user named the account in this request, or the project's own rules name it, and its credits are enough. Then say which one you are using. Named, but not enough: ask.
   4. Record the answer: the main account with `--use --credits N --need N`.
   5. **Test each backup now, while the user is here:** switch to it, `__flow.balance()`, and for a job with videos also choose the video settings and run `__flow.video` (it sends nothing, and shows whether that account has the model). Signed out, or Flow shows terms: the user does that now. Then `flow.py account "<address>" --backup --credits N`, and switch back to the main account. It adds the accounts up and says whether the whole job fits.
3. **A sign-in page:** show the pane, say in one line which account to sign in to, and never type for them. Then keep looking every 30 seconds for up to 10 minutes and go on by yourself once they are in; they don't have to tell you. The browser keeps the sign-in, so this is normally once.
4. Make a new project. Leave the user's other projects alone.

### Switch accounts
1. Nothing may be `NOT DONE YET`, and everything made so far is collected: another account cannot open this project.
2. Open `https://accounts.google.com/AccountChooser?continue=https%3A%2F%2Fflow.google.com%2F`. `find` "@" lists the accounts.
3. Click the one the user named, comparing every letter. One marked "Signed out" needs the user's password: show the pane and ask. Never sign out or remove an account, and never pick one the user did not name.
4. Open or make a project there, run the tools script and `await __flow.balance()`: the address must be the one you wanted. Upload the references and start frames again, and do step 3 again: the settings belong to the account.

### When credits run out
`FLOW STOP: OUT OF CREDITS`, a cost above the balance, or Flow's own message that the credits or the limit for now are used up. Run `__flow.balance()` once to be sure: a refused video may have been given back. Then:
- **A backup was approved in this run:** switch to it without asking, and run `flow.py account "<address>" --switch --credits N --need <one video>`. `APPROVED`: go on where you stopped. Say it in the last message.
- **None approved, and the user is here:** ask one question: "<address> has N credits, one video costs N, they reset <date>. Is this the right account?" Offer the other accounts, waiting for the reset, or going on without the videos.
- **None approved, and the user is away:** open no question, because it would stop the whole job. Finish everything that costs no credits, use what the project says for a missing video (such as the still), and put the question in the last message with what is waiting for it.
Never buy credits, upgrade or start a trial to get past this.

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

**Orders with no reference:** several in one `browser_batch`. For each: `form_input` the whole prompt into "What do you want to create?", **wait 2 seconds**, run `__flow.attached(0)`, click "Start generation", wait 2 seconds. The box grows after typing and moves the button, so a click made too soon is lost. Don't wait for one picture before sending the next.

**Orders with a reference, one at a time:**
1. `find` the prompt box, fill in the prompt and wait 2 seconds.
2. Run `await __flow.attach('NAME')`, once per reference. It uses Flow's own "Add ingredients" picker, so the picture may be anywhere in the project. NAME is a part of the name that only this picture has: the file name of an uploaded one, or the name in `__flow.list()` without its "…". It waits for an upload that is still arriving.
3. Run `__flow.attached(1)` (or the number the order needs) in the same batch, right before Start. It stops the batch when the number is wrong, a cost or robot check shows up, or the page check has not passed.
4. Click "Start generation".

**If `attach` stops:** press Escape and look at the page. No picker, or several pictures with one name: attach by hand instead. `find` the picture (handles go stale after every send), `scroll_to` it, wait 1 second, Cmd-click it (Ctrl-click on Windows), wait 2 seconds and run `__flow.attached(1)`. At 0, Cmd-click once more: a picture used in the order before needs two. Then `find` the prompt box again, because this way rebuilds it, and fill in the prompt.
**A reference whose order Flow refused** may not attach again: upload a copy under a new file name and attach that.

**Never reload the page to clear a reference:** it clears by itself after sending, even though the picture keeps its highlight. A reload hides pictures still being made, and they get ordered twice. **Before ordering any picture again,** run `__flow.list()`: `NOT DONE YET` names the ones still being made, so wait for those. `FAILED` ones never come: read Flow's reason on the picture.

### A reference from the user's computer
For a picture that is not in the Flow project yet, such as a sheet made earlier or a photo the user gave you. It goes to the user's Google account, so upload only what they asked for.
1. `flow.py upload <picture>` checks the file (a picture, 10 MB at most) and prints a page script.
2. Click "Add media menu", run the script with `javascript_tool`, then click "Upload" once, by handle. Always in this order: without the script, Upload opens a file window that you cannot see.
3. `find` the field `flow-upload-field` and give its handle, the origin `https://flow.google.com` and the picture's full path to `file_upload`.
4. Wait about 10 seconds. The picture appears under its own file name. Attach it by its file name like any other, and say in the prompt what it shows and what to copy.

One picture at a time: run the script again before each click on Upload. No `flow-upload-field`: stop and tell the user a file window may be open and needs Cancel. Never paste through the user's clipboard, because that wipes what they copied. If Flow asks the user to accept terms or confirm rights, that answer is theirs.

**Flow refuses an order** (`FAILED`, such as "third-party content providers"): change the wording once, describing the clothes instead of giving a character's name. Refused again: choose another character or subject. Repeating the same order mostly gets the same refusal.

## 5. Collect
1. Run `__flow.list()` until nothing is `NOT DONE YET`. Look at the page to match each one to its order.
2. Run `await __flow.pics('ID','ID')` with `javascript_tool`, 4 pictures at a time; for more, up to three of these calls in one `browser_batch`. It scrolls to pictures that are out of view by itself. The answer is too long to show, so Claude Code saves it to a file and names it. That "exceeds maximum" message is success; don't open the file.
3. In the next message: `flow.py file <folder> 01-baker-sheet=0830a5bf ... --from <that file> <another file>`. It refuses cut-off files, wrong shapes and small previews, files the rest in `flow/results/`, keeps old versions, and makes `sheet.jpg`. A `NOT FILED` line says why; "the answer was full" only means: collect that one again.
   Don't write your own page script for collecting: the tool cannot read its answer.
4. **Close the tab only after `flow.py file` says `still missing: nothing`,** never in the same message.
5. Avoid Flow's own Download button: it can ask the user to click Save for each picture. The right-click Copy gives lower quality.

## 6. Look, then repair
**Before a second try at anything that failed,** in any step: `flow.py known "a few words about it"`. It gives the fix that worked before, in a line or two, and saves guessing.

Look at every picture against its order: number of people, hands, true sizes, stray writing, the same face and clothes as the sheet, and for a changed photo, facing the same way as the person in it: compare the two side by side. To redo one, reword the order first (the same words repeat the same fault), then `flow.py plan <folder> --redo ID`. For one small fault in a good picture, attach that picture and order "Edit the attached picture. Change only this: ...".

## 7. Learning (only if the user wants it)
This copy can note its own trouble and get better from it. **It is off until the user asks for it.** When the tool says `MENTION LEARNING`, which it does once, add this to your last message as a statement, not a question:
> This skill can learn from its own mistakes. The notes stay on your computer. To use it, say "turn on learning for flow-picture-maker".

They ask for it: `flow.py learning on`. To stop: `flow.py learning off`. Never switch it on by yourself.

**When it is on,** the tool notes what it can see. Add what you alone saw (a lost click, a duplicate, a bad picture, an unclear step, a script you had to write yourself), all in one command, together with your last filing or closing step:
`flow.py caught "what went wrong" "what solved it" --why "the cause" --tries 3`
- `--tries` is how many tries failed first. Leave out what you don't know; never guess a cause. Not solved: leave the fix empty and say in `--why` what you tried.
- General words only: no names, clients, projects, folders, links or prompts.
- `EXPLAIN` after the last picture names trouble the tool noted without a cause. Answer in one command.

**Never change this skill during a run** (only `flow-page.json`, when Flow changed). When the user asks to apply the mistakes, follow [APPLY.md](APPLY.md).

## Limits you keep
- A robot check, a warning about unusual activity, or a request to pay: stop and tell the user. Never try to get past it.
- Keep a normal pace, never loop, and never buy credits.
- Never use Flow's hidden web calls, the user's cookies or sign-in, or a hidden browser.
- The notes stay on this computer. Never send, post or push them.

## When Flow changes
You read the buttons live, so a moved or restyled button needs nothing. Relearn only what the check names:
1. Read the page and find what replaced it. Never guess at a button that could spend credits, share, publish or delete.
2. Correct `flow-page.json` and its `checked` date, and note the rest with `flow.py caught`. If the chosen model is gone, choose the closest one at 0 credits.
3. Make **one** picture, collect it and look at it. Only then send the rest.
4. Run the scripts in `tests/`; their pretend pages may need the new names. Tell the user in one line what changed.

Still not working after two honest tries: stop and tell the user.
