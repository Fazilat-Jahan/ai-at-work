# Copperleaf receivables desk: one page for Rosa

*Prepared 8 December 2026 for Step 03. It describes the desk as it is set up today. Policy references are to the Credit and Collections Policy, version 4.0, effective 1 March 2026.*

## Where the work runs

- **On my own computer.** The AI is Claude Code, the command-line version of Claude, running in Linux (WSL) on my Windows laptop. It works in one folder, `/home/fazilat_jahan/ai-at-work`, which is my local copy of the bootcamp. The AI model itself runs on Anthropic's servers, so the text of the files it reads is sent there for each job. The files themselves stay on my laptop, and so does everything it writes.
- **What it writes stays until I decide.** Drafts go into the step's `work/` folder on my laptop. Nothing reaches GitHub until I read it, commit it and push it myself in GitHub Desktop.
- **On a borrowed cloud desk (not used today).** If I started a cloud session, the job would run on a temporary machine in Anthropic's cloud, using a copy of my GitHub fork, not my laptop. That desk is cleared when the job ends. Anything not saved back as a branch on my fork is lost, and the branch still has to be reviewed and merged by me. The cloud desk can reach only what that session is given. **My local locks don't travel with it.** `.claude/settings.local.json`, `CLAUDE.local.md` (with its never-send rule) and my user settings (`~/.claude/settings.json`, with the git denies) are never committed. Only `CLAUDE.md` and `AGENTS.md` go with the fork, so a cloud session would need its own limits set up.
- **The scheduled run** (instruction 7) also runs on my laptop. It starts by itself at a set time, with no person watching, and has only four tools: read files, find files, search files and write a file.

## What it can reach

- **Folder:** the repo folder above. Deny rules in `.claude/settings.local.json` block the AI's file-editing tools from changing anything in `copperleaf/` or any `README.md`. That's a permission, not just an instruction. It covers only the file tools, though. A shell command could still write there, so I read every shell command before approving it.
- **Connectors:** none usable. My claude.ai account has 11 connectors linked (Google Drive, Google Sheets, Claude Docs, Vercel, Stockroom and six practice servers from another bootcamp), plus an artifact-publishing tool. All 12 are on the deny list for this folder. **No email connector exists.** The artifact tool also shows up under a second name, `Artifact`. That name was added to the deny list on 8 December 2026, and the running session lost the tool straight away (see `run-check.md`).
- **The web:** still on. It can search the web and read public pages. It can't send anything that way.
- **Git:** it can read the history. `git commit`, `git push` and `git tag` are denied in my user settings, and commit and push are denied again in the folder's settings.
- **Asking first:** this folder's default permission mode is "ask before acting", so a shell command or file change outside what I've allowed needs my yes. That's only the default. A session can be started in another mode (an automatic mode, for example), and then the deny rules are what still hold. The scheduled run's limits came from its own launch settings: four tools and no connectors.

## What it may never do

From the desk's instructions (`CLAUDE.local.md` and `AGENTS.md`):

- Never send, email, message, pay or delete anything, and never contact a customer. It may only draft, and drafts go in the step's `work/` folder. If a task seems to need any of those actions, it stops and asks me.
- Never commit or push. I review, commit and push.
- Never change a `README.md` file or anything in `copperleaf/`.
- Before any big job, it tells me its plan and waits for my go-ahead.
- Never put real personal or company data into the repo or the apps.

The "never send" rule is an **instruction**. What actually stops sending is a **permission**: there is no email tool, and the connectors are denied. My **check** comes after each job: I read every change in GitHub Desktop.

## Who signs

The AI prepares. A person reads, approves and sends.

- **Section 5.3:** "No reminder may be sent by any tool automatically. A person reads and sends every customer message." So every reminder the desk drafts waits for a person.
- **Section 10.4:** "Every piece of work an AI tool prepares is checked by the person who uses it, who stays responsible for it." So I check every draft before anyone relies on it.
- **Section 11:** sets out who may approve what. You, as Finance Manager, **sign and send the final notice (45 days)**, while Ben drafts it. You also approve credit limits up to 10,000, placing an account on hold (60 days), lifting a hold, credit notes up to 2,500, write-offs up to 250, refunds, and changes of bank or contact details. Larger credit notes and write-offs, and credit limits above 10,000, go on to Amira. Amira is also told the same day when an account whose limit is above 10,000 goes on hold (4.3). That applies now: Harbourline's limit is 25,000, and its INV-4141 is 72 days overdue.

**A correction to my brief.** I was asked to write that you sign before *anything* goes to a customer, citing these three sections. The policy doesn't say quite that. Section 5.1 gives the 7-day and 21-day reminders and the 35-day call to the Credit Controller (Ben), and 5.3 requires only "a person". Your signature is required for the final notice and the decisions listed in section 11. If you want every AI-drafted customer message to need your sign-off, that would be a rule for this desk, stricter than the policy. It's worth deciding, and if you agree, adding it to the policy.
