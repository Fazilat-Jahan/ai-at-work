# Overdue memo: review rounds (the Dr. Gilsdorf method)

The memo is `work/claude/overdue-memo.docx`. Each round reviews it as Amira, Copperleaf's owner, would read it, gives a grade out of 10 and lists the three changes that would raise the grade most. After each round the memo was improved in one small step. No figure was changed: every number comes from `work/claude/figures.csv`.

> A grade is an opinion, not a check. The figures and policy sections are checked separately in `work/my-checks.md`.

## Grades

| Round | Grade | Changes made after it |
| --- | --- | --- |
| Round 1 | 6.5 / 10 | Changes 1 and 2 |
| Round 2 | 8 / 10 | Changes 1, 2 and 3 |
| Round 3 | 9 / 10 | Changes 1, 2 and 3 |
| Round 4 (rebuilt memo, new figures) | 8.5 / 10 | Changes 1, 2 and 3 |
| Fresh Claude review (independent) | 8.5 / 10 | Points 1, 2, 3 and 5 (not 4 and 6) |

## Round 1: 6.5 / 10

Clear headline figures and a useful band table, but some advice could make Copperleaf act wrongly.

1. **Westgate is misleading.** It says a phone call is due on INV-4197, but last week's held payment PAY-9038 (2,838.61) and Westgate's remittance email say INV-4197 has been paid. Chasing it would annoy a customer who has paid. Link it to the held payment and say not to chase until Rosa confirms (5.2, 8.1).
2. **Harbourline is too vague.** Give the action for each invoice (final notice for INV-4141 and INV-4161, a phone call for INV-4193), what a hold means (4.2), and how it can be lifted (4.4). Mention Harbourline's email asking for a payment plan and for deliveries to continue, because that is the real decision.
3. **The decisions have no owner or date.** Turn "Decisions needed" into a table: decision, who decides, policy section, by when.

**Made:** changes 1 and 2.

## Round 2: 8 / 10

Westgate and Harbourline are now accurate and useful. What still holds it back:

1. **The decisions list is wrong on one point and thin.** It gives the payment-plan decision to Amira, but the policy gives lifting a hold to Rosa (4.4, section 11). Make it a table with who decides, the policy section and by when.
2. **Add the dates that fall this week:** Harbourline's INV-4193 reaches the 45-day final notice on Mon 9 Nov, and Pocket Espresso's INV-4196 on Tue 10 Nov.
3. **Brickyard:** say what the dispute is about and who can approve the credit note (6.3). Its amount is not in the files.

**Made:** changes 1, 2 and 3.

## Round 3: 9 / 10

A clear one-page memo: the totals first, each late account with the action and section, and a decisions table that says who decides. Last improvements:

1. **Say that no account is over its credit limit** (customer list, 3.2), so age is the only reason for a hold. The Lantern Room is the closest, at 6,484.91 of 7,000.
2. **Add that a person sends every reminder and notice**, never a tool (5.3). Amira will want that reassurance.
3. **Trim the Harbourline paragraph**, so the memo stays on one page.

**Made:** changes 1, 2 and 3. Final version: about 520 words at 10 pt with narrow margins, which should fit one page. This was not confirmed in Word, because no word processor was available to open it; check it when you open the file.

## After the checks (not a graded round)

The 9/10 memo still had four policy claims that were only partly right (4.4, 8.1/8.2, 5.2 and some wording); the details are in `my-checks.md`. A grade of 9 didn't catch them, but checking against the policy did. They were fixed, and every check passed again.

## Rebuilt with the new figures (not a graded round)

After the Step 01 decision, the memo's figures were updated: total 36,878.25, overdue 17,765.64, band table. The Westgate paragraph and its decision line were removed, because INV-4197 is now paid. The three rounds above graded the earlier figures; the wording is otherwise unchanged. The checks were run again and all pass. The independent review below should be done on this version.

## Round 4: 8.5 / 10 (the rebuilt memo, with the new figures)

Accurate, and the decisions table is clear, but it reads as a list of facts rather than a note to the owner.

1. **Open with the bottom line for Amira.** Nothing needs her approval this week; she will be told of the Harbourline hold the same day once Rosa approves it (4.3). Everything else is Rosa's or Ben's.
2. **Break up the Harbourline paragraph.** It mixes the status, the policy and the customer's email in one block. Label the parts: where it stands, what the policy calls for, what Harbourline says, what it means.
3. **Give a sense of scale.** 17,765.64 overdue is nearly half (48%) of what is owed, and most of it (12,441.91) is only 1 to 30 days late.

**Made:** changes 1, 2 and 3. No figure changed: 48% is 17,765.64 ÷ 36,878.25, and every amount is taken from `figures.csv`. All checks passed again.

## Fresh Claude review (independent)

A fresh Claude subagent that had never seen the memo, the grades or the conversation was given only `overdue-memo.docx` and `figures.csv`, and the prompt from instruction 6a: *"Review this memo for Copperleaf's owner. Grade it out of 10 and list what would most improve it. Say if any figure doesn't match figures.csv. Review only, don't change any files."* It is a fresh chat, not a different AI company, so it counts as "Fresh Claude chat" under instruction 6a.

**Its grade:** 8.5 / 10

**Its review (summarised faithfully):**

- **Figures:** every figure that can be checked against `figures.csv` matches: the total 36,878.25 over 40 invoices, every band, overdue 17,765.64 (48.2%, so "nearly half (48%)" is right), the customer balances, each invoice's amount and days, and the dates (Thu 5 Nov = more than 60 days; Mon 9 Nov and Tue 10 Nov = 45 days). **No wrong numbers.**
- **Couldn't check (outside the two files):** the credit limits, "34 matched and three more", Harbourline's and Brickyard's emails, and the policy sections. It said these should be traced to the policy, the customer list and the emails before the memo goes to Amira.
- **Does well:** bottom line first; short; every decision has an owner, a policy reference and a deadline; the disputed invoice is kept out of overdue; it says that people send reminders.
- **What would most improve it:**
  1. Call out Harbourline's full exposure: 10,211.79 is 28% of what customers owe, and the memo never mentions INV-4207 (2,852.39) and INV-4238 (2,245.74), which make up 5,098.13 of it.
  2. Back up "figures checked": say how they were checked, or cite the check file.
  3. Rewrite "so both invoices would need paying": say it is about lifting the hold.
  4. Say what currency the figures are in, and consider a "% of total" row under the age table.
  5. Show that Brickyard's disputed invoice is 33 days past due but kept out of the 31–60 band, so the bands visibly add up.
  6. Add one sentence on cash timing, for example what Harbourline's "end of November" promise would mean.

**What was applied, and what wasn't:**

| Point | Applied? | Why |
| --- | --- | --- |
| 1. Harbourline's full exposure | ✅ Applied | True and important for an owner. Added "28% of everything customers owe" and the other two invoices (2,852.39 at 29 days, 2,245.74 at 5 days = 5,098.13) |
| 2. Back up "figures checked" | ✅ Applied | The From line and the source line now say the figures were re-worked from the files by an independent script (`work/check.py`) |
| 3. The vague sentence | ✅ Applied | It now says lifting the hold would need both INV-4141 and INV-4161 paid, or a written plan covering both (4.4) |
| 4. Currency and a % row | ❌ Not applied | No Copperleaf file names a currency, so adding one would be inventing a fact. The 48% line already gives the scale |
| 5. Brickyard's 33 days | ✅ Applied | "33 days past its due date ... so it is kept out of the age bands" |
| 6. Cash timing | ❌ Not applied | It would rest on Harbourline's unverified promise, not on our figures, and would push the memo past one page |

No figure changed: every new number is an invoice amount, days overdue or a sum taken from `figures.csv`, and the checker's script traced each one. **All 13 checks passed again.** The memo is now about 600 words, so check in Word that it still fits on one page.

## Independent review (different AI)

*Optional: a review from a different AI company (ChatGPT or Codex) can still be added here.*
