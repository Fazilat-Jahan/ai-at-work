# Step 03 notes: Behind the Screen

## How the run was scheduled

Claude Code (the command-line version, in WSL) has no scheduled tasks like Claude Desktop does. So instead of a Desktop scheduled task, I scheduled **one headless run** on my own laptop:

- I saved instruction 7's text, word for word, in `~/copperleaf-schedule/prompt.txt`, outside the repo.
- A background job in WSL (`nohup` and `setsid`, so closing the terminal wouldn't stop it) waited 20 minutes. Then, from the repo folder, it ran `claude -p "$(cat ~/copperleaf-schedule/prompt.txt)"` with only the Read, Glob, Grep and Write tools: no shell, no web and no connectors (`--strict-mcp-config`). It wrote its output to `~/copperleaf-schedule/run.log`.
- It was queued at 10:14:10 on 8 December 2026 and due at about 10:34:09, but it **started at 10:36:20, about 2 minutes late**. The laptop or WSL most likely paused while the timer was waiting. It finished at 10:37:04 with exit code 0 and made one file, `work/reminder-list-run-1.md`.

## What the scheduled run remembered, and what it didn't

**It remembered (or could read):**
- its instruction (the prompt text, which had to say everything)
- the repo's `CLAUDE.md` (which imports `AGENTS.md`) and my `CLAUDE.local.md`, which Claude Code loads in any session started in this folder
- the deny rules in `.claude/settings.local.json` and `~/.claude/settings.json`
- the saved files it opened: `figures.csv` from step 02 and Copperleaf's credit and collections policy

**It didn't remember:**
- this conversation: the lock test, the desk sheet, or what we decided about Rosa's signature
- the chats from my earlier steps, including how `figures.csv` was made in step 02 or why Riverside's payment was left unapplied
- anything not written in a file it read. For example, it didn't open `customers.csv` (the instruction named only two files), so it couldn't tell whether Harbourline's credit limit is above 10,000. It flagged that for a person to check.

So anything a scheduled run must know has to be in its instruction or in a saved file it reads.

## Hours

About 1.5 hours.

## Reflection
- What I learned: An instruction only asks the AI not to do something; a permission is what actually stops it, and I still have to check afterwards that nothing happened. I also learned that a scheduled run starts fresh and only knows what is written in its instruction and saved files.
- What was hard and how I got past it: Claude Code has no scheduled tasks like Claude Desktop, so I scheduled a headless run in WSL instead, and had to restart Claude Code so the new permissions would load.
- What I will learn next on my own: I want to learn more about Claude Code's permission settings, so every job I hand over has a real lock, not just an instruction.
