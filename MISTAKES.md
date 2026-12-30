# Mistakes
What went wrong in real runs, and what solved it. `flow.py apply` adds a row when a fix is applied. **Fixed** means the skill now covers it. This file is public: no names, clients, projects, folders or links.

| When | What went wrong | What solved it | Status |
|---|---|---|---|
| 2026-12-26 | Start was clicked while the prompt box was still growing, so 2 of 5 orders were never sent | Wait 2 seconds between typing and Start | Fixed |
| 2026-12-26 | The first Cmd-click after typing only moved the focus, so no reference was attached | Attach first, then type, and count the attached pictures before Start | Fixed |
| 2026-12-26 | Handles went stale after a new picture appeared or a reference was attached | Find them again before each order with a reference | Fixed |
| 2026-12-26 | The page was reloaded to clear a reference, a picture still being made looked lost, and it was made twice. It happened again on 2026-12-28 | Never reload: the reference clears by itself after sending. Wait and list again before ordering again | Fixed |
| 2026-12-26 | 14 pictures were collected at once and only 4 came; the tab was closed with one still missing | 4 square or 5 tall or wide at a time; close the tab only after "still missing: nothing" | Fixed |
| 2026-12-26 | A click by screen position closed the settings panel | Exact steps for changing the shape, by handle | Fixed |
| 2026-12-26 | 12 people were drawn instead of 9 | State the exact number and "nothing else" in the first order | Fixed |
| 2026-12-28 | Faces were too small or weak to read, about 6 redos over three runs | Give the size and strength of the face in the first order | Fixed |
| 2026-12-28 | No empty space was left for something added later | "The top half is completely empty sky" | Fixed |
| 2026-12-28 | Long page scripts were retyped every run, sometimes without part of the check | `flow.py tools`, run once, gives short commands | Fixed |
| 2026-12-28 | Using the same reference twice in a row: the first Cmd-click attached nothing, because the picture was still highlighted from the last order | Count after the click; if it says 0, Cmd-click once more. No reload needed | Fixed |
| 2026-12-28, again 2026-12-28 | A face ordered to fill more than half of the picture came out smaller, with no teeth showing, because the same order also asked for one huge object | One main subject: an extreme close-up of the face first, the huge object only as an edge | Fixed |
| 2026-12-31 | Pictures out of view, or over the size of one answer, were left out without a reason, and a picture Flow had refused was listed as still being made | Collecting scrolls to each picture, says why one is missing and takes several answers at once; the list marks failed ones | Fixed |
| 2026-12-31 | Pictures with a dark background or a dark room were reported as having black bars | Only a strip with a straight inner edge counts, and the message gives its width | Fixed |
| 2026-12-31 | References did not attach: the picture was out of view, still highlighted, or its handle was stale | Attach by name with Flow's own picker, which finds a picture anywhere in the project; Cmd-click is the way back | Fixed |
| 2026-12-31 | A person seen from behind came back facing the camera, and refused characters were ordered again and again | Say which side of the body we see and where the head is; after a refusal reword once, then change the character | Fixed |
