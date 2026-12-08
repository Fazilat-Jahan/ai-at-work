# Step 02 notes: One Job, Three Deliverables

## Where each file was saved

Claude worked on my local folder through the project, so it saved each file straight into this step's `work/claude/` folder. Nothing had to be downloaded.

| File | Where | What it is |
| --- | --- | --- |
| `figures.csv` | `step-02-three-deliverables/work/claude/` | the checked figures: 40 open invoices as of 2 November 2026 |
| `aged-receivables.xlsx` | same folder | the Invoices sheet (filter, oldest first) and the Summary sheet (formulas; grand total in **Summary!C12**) |
| `overdue-memo.docx` | same folder | the one-page memo to Amira, after three review rounds |
| `monday-slides.pptx` | same folder | five slides, with a bar chart and a source footer |
| `memo-rounds.md`, `my-checks.md`, `check.py` | `step-02-three-deliverables/work/` | the review rounds, my checks, and the checker's script |

The optional ChatGPT part and the optional connector were skipped.

## How the checks were done

1. I settled the figures first (instruction 3), then a **separate checker that had not seen my work** wrote `work/check.py` and worked out every figure again from the Copperleaf files and step 01's matches. Its figures equalled mine on every line before any file was made.
2. After the three files were made, the same checker extended `check.py`. It now opens each file, confirms the sheet uses formulas (worked out with pycel, because no spreadsheet app is installed here), and compares every figure in the sheet, memo and slides with its own figures. It also read the memo against the policy.
3. That reading found four policy claims that were only partly right. I fixed only those, ran every check again, and **all 13 checks passed**.
4. Only then did I open "Check your answer". My first total (40,048.40) was 3,170.15 higher, because in Step 01 I held all eight "needs a person" payments.
5. After the decision below, I rebuilt `figures.csv` and all three files, and the checker ran every check again: **all 13 pass**. The total still open is **36,878.25** and the overdue total is **17,765.64**, both equal to the answer box.
6. Still for me to do: open each file in its app to see how it looks, check that the memo fits on one page, and work out the grand total and three ages by hand.

## Decision: match the answer box (7 December 2026)

I decided to apply the parts of three Step 01 "needs a person" payments that the files clearly support: PAY-9035's 50.49 to INV-4247, 281.05 of PAY-9036 to INV-4242 (the 120.00 extra stays unallocated), and PAY-9038 split to INV-4256 and INV-4197, as Westgate's remittance email states. Riverside's 495.46 and the rest stay held. I updated Step 01 (its matches, summary, checks and notes) and rebuilt this step from the new figures. The total owed fell from 40,048.40 to **36,878.25** and the overdue total from 19,442.38 to **17,765.64**. Westgate no longer has an invoice more than 30 days overdue, so the memo and slides no longer discuss it. In real work, Rosa would sign these three applications off before they are posted.

## Hours

Hours this step took me: about 1 hour

## Check yourself scores

| Exam domain | Score | Sections to re-read (if under 70%) |
| --- | --- | --- |
| ____ | ____ | ____ |
| ____ | ____ | ____ |
| ____ | ____ | ____ |

## Reflection

- What I learned: One set of figures can become a sheet, a memo and slides, but the numbers have to match in all three, or nobody will trust any of them. I also learned the Dr. Gilsdorf method: improving work in small rounds and getting an independent review at the end.
- What was hard and how I got past it: Nothing felt really hard in this step. The main thing was being careful that the figures were settled and checked first, before any of the three files were made.
- What I will learn next on my own: I want to see how a connector to Google Drive works, so Claude can read data that changes every week instead of me uploading files again and again.
