# Step 01 notes: Your First Whole Job

## Model

**Opus 5.5**, at the default effort. It is the model Claude recommends for most work. This job reads four files, applies a rule to 42 payments and must not guess, so a capable model was worth it; a fast model would be fine for a short rewrite, but not here. (The optional ChatGPT part was skipped.)

## What Rosa would still need to check every Monday

- **The totals:** the number of payments and their total match the bank statement for the week.
- **Every "needs a person" payment:** read the reason, decide what to do and sign it off. Part payments, overpayments, duplicates, payments with no reference or for two invoices, unknown payers and invoices that don't exist are never applied by guesswork (policy 8.1).
- **Any proposed allocation** (like Riverside's "OCT STATEMENT" or Westgate's split) before it is applied.
- **Refunds:** only to the bank account already on file, and only with her approval (8.3).
- **Suspicious emails:** any request to change bank or contact details is possible fraud (9.1, 9.4): Ben calls back on the number on file, and nothing changes without her approval.
- **That Ben contacts each customer within 5 working days** (8.2).
- **A few matched rows**, spot-checked against the invoices, because the AI's report is not a check.

## How the checking was done

1. I worked out instructions 5, 5a and 5b from the files and checked each answer against `invoices.csv` and `customers.csv`.
2. After the whole job, a **separate checker that had not seen the work** wrote `work/check.py`. It matches every payment again from the Copperleaf files on its own and runs all six checks from Check it.
3. All six passed, and I ran the script again myself to confirm. Nothing failed, so nothing was fixed.
4. Only then did I compare with "Check your answer". The counts and the eight payments agree; at first the unallocated amount differed, because I held all eight until a person confirms. After the change below, it agrees (2,413.22).

## Change after review (7 December 2026)

I first held all 8 "needs a person" payments. While doing Step 02, I decided to apply the three parts our files clearly support: PAY-9035's 50.49 to INV-4247 (part payment), 281.05 of PAY-9036 to INV-4242 (the 120.00 extra stays unallocated), and PAY-9038 split to INV-4256 and INV-4197, as Westgate's email confirms. Riverside's 495.46 and the rest stay held, so 2,413.22 is left unallocated. The details are in `work/my-checks.md`, and the checks were run again.

## Hours

Hours this step took me: about 1 hour

## Check yourself scores

| Exam domain | Score | Sections to re-read (if under 70%) |
| --- | --- | --- |
| ____ | ____ | ____ |
| ____ | ____ | ____ |
| ____ | ____ | ____ |

## Reflection

- **What I learned:** a whole job with a clear brief gives a finished result, but I must still check it against the files.
- **What was hard and how I got past it:** some payments looked right but were not, like the duplicate; I checked each one against the invoices.
- **What I will learn next on my own:** how to write my own briefs, so the AI knows exactly what "finished" means.
