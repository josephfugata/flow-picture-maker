# Switching Google accounts, and when credits run out
Read `SKILL.md` step 2 first: the user approves every account at the start of the run.

## Switch accounts
1. Nothing may be `NOT DONE YET`, and everything made so far is collected: another account cannot open this project.
2. Open `https://accounts.google.com/AccountChooser?continue=https%3A%2F%2Fflow.google.com%2F`. `find` "@" lists the accounts.
3. Click the one the user named, comparing every letter. One marked "Signed out" needs the user's password: show the pane and ask. Never sign out or remove an account, and never pick one the user did not name.
4. Open or make a project there, run the tools script and `await __flow.balance()`: the address must be the one you wanted. Upload the references and start frames again, and do step 3 again.
   - **Stay on its own address.** Google gives the other accounts a number: `flow.google.com/u/1/...`. Plain `flow.google.com` goes back to the first account, so open projects through the links on the page, and read the balance again after any address you typed.
   - **No "Settings trigger", or the box says "Describe your goal":** the Flow Agent is on. Close its side panel, click the "Flow Agent" switch off, and go on.
   - **A welcome screen with choices or terms** means Flow was never used on that account. Those answers are the user's. It is no backup until they are done.
   - Free accounts can get new credits every day (`resets daily at ...`). Count only what the account has now, and say when more comes.

## When credits run out
`FLOW STOP: OUT OF CREDITS`, a cost above the balance, or Flow's own message that the credits or the limit for now are used up. Run `__flow.balance()` once to be sure: a refused video may have been given back. Then:
- **A backup was approved in this run:** switch to it without asking, and run `flow.py account "<address>" --switch --credits N --need <one video>`. `APPROVED`: go on where you stopped. Say it in the last message.
- **None approved, and the user is here:** ask one question: "<address> has N credits, one video costs N, they reset <date>. Is this the right account?" Offer the other accounts, waiting for the reset, or going on without the videos.
- **None approved, and the user is away:** open no question, because it would stop the whole job. Finish everything that costs no credits, use what the project says for a missing video (such as the still), and put the question in the last message with what is waiting for it.
Never buy credits, upgrade or start a trial to get past this.
