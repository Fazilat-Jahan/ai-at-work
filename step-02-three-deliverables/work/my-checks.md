# Step 02: My checks

## How the checking was done

- **By script:** a separate checker (a fresh subagent that had not seen how the figures or files were made) wrote `work/check.py`. It works out every figure again from `copperleaf/invoices.csv` and `copperleaf/customers.csv`. It applies step 01's 34 "matched" payments plus the allocations in step 01's `my-checks.md` table "Applied after review", cross-checked against `payment-matches.csv`. Then it opens the three files and compares them with its own figures.
- **By reading:** the checker also read the memo against the policy, section by section, and gave its judgement. That part is a person-style review, not a script.
- **Result of the final run (after the rebuild):** all 13 checks **PASS**, and the script exits with code 0.
- **By hand (still to do by me):** the checklist asks for the grand total and three ages worked out by me. The script prints every step of its working, so I can check them by hand in my spreadsheet.

## The figures (as of Monday 2 November 2026)

They come from the 34 matched payments plus three applied after review in step 01: PAY-9035 50.49 to INV-4247, PAY-9036 281.05 to INV-4242, and PAY-9038 split to INV-4256 and INV-4197. Riverside's 495.46 (PAY-9037) and the other held payments are **not** applied.

| Band | Invoices | Amount open |
| --- | ---: | ---: |
| Not yet due | 24 | 18,028.55 |
| 1 to 30 days | 11 | 12,441.91 |
| 31 to 60 days | 3 | 3,908.97 |
| 61 to 90 days | 1 | 1,414.76 |
| Over 90 days | 0 | 0.00 |
| Disputed (INV-4199, on its own line) | 1 | 1,084.06 |
| **Total still open** | **40** | **36,878.25** |

Overdue (1 to 30 and older, disputed left out): **17,765.64**.

The five customers who owe most: Harbourline Hotels Group 10,211.79 · The Lantern Room 6,484.91 · Westgate College Catering 4,699.53 · Maple Court Care Home 2,417.84 · Saltmarsh Inn 2,157.01.

The checker's figures equal mine on every line, and its comparison of all 40 invoices one by one (amount open, days overdue, age band) found 0 differences.

## Check it

| Check | Result | Done by | What was found |
| --- | --- | --- | --- |
| The grand total | ✅ Pass | Script (hand check: me, to do) | Sum of `figures.csv` = 36,878.25 = the sheet's grand total in **Summary!C12** (worked out from its formula) |
| Three ages | ✅ Pass | Script (hand check: me, to do) | INV-4247: due 4 Nov → −2 days, not yet due. INV-4224: due 18 Oct → 15 days, 1–30. INV-4141: due 22 Aug → 72 days, 61–90 (the oldest) |
| The payments really were applied | ✅ Pass | Script | INV-4240 (PAY-9020) and INV-4227 (PAY-9023) don't appear as open. INV-4242, INV-4256 and INV-4197, cleared by the reviewed payments, don't appear either; INV-4247 shows 50.50 still open |
| The disputed invoice is on its own line | ✅ Pass | Script | INV-4199 (Brickyard, 1,084.06) has band "disputed" and is in no age band; bands 35,794.19 + disputed 1,084.06 = 36,878.25 |
| The sheet uses formulas | ✅ Pass | Script | Band, disputed, overdue and grand totals are formulas (`SUMIF` over the Invoices sheet, `=SUM(C5:C10)`). Excel isn't installed here, so they were worked out by pycel (a Python formula engine): each equals the figures to the cent |
| All three agree | ✅ Pass | Script | Total owed, overdue, disputed and each band are the same in the sheet, the memo (text and table) and the slides (slide 2 text, slide 3 chart data, slide 4 table). Every money figure in the memo and slides is traced to a source |
| Every policy claim in the memo is right | ✅ Pass | Script + reading | The script confirmed every cited section exists (3.2, 4.1–4.4, 5.1, 5.3, 6.2, 6.3), no customer is over its limit, and every age and date is right. On reading, nothing in the memo goes beyond the policy |
| Each file opens without errors | ✅ Pass | Script | xlsx (sheets Invoices and Summary), docx (memo with 2 tables), pptx (5 slides) all open with their libraries. Slides 2 to 5 carry the source and date footer |
| Nothing changed that shouldn't | ✅ Pass | Script | Changes only under `step-01-first-whole-job/` and `step-02-three-deliverables/`; no README changed; `copperleaf/` unchanged |

**Not checked by anyone yet:** how the files *look* when opened in Excel, Word and PowerPoint, and whether the memo fits on one page. No office app is installed on this computer, so I need to open each file myself (instruction 8).

**Gaps the reading found (not wrong claims, left as they are):** the memo doesn't mention PAY-9036's 120.00 unallocated and the possible-fraud refund email (9.4), Riverside's 495.46 waiting to be confirmed (8.2), or when the Brickyard dispute was logged (6.1). These belong to step 01's summary for Rosa, which covers them.

## Fixes along the way

**First build: four policy claims fixed.** Reading the first memo against the policy found four claims the policy only partly supports:

- 4.4 was narrowed: the memo said a hold could be lifted once "the invoice is paid", but the policy says once the cause in 4.1 is cleared.
- 8.1 and 8.2: the memo said Rosa confirms Westgate's split, but 8.2 gives that contact to Ben.
- 5.2 was stretched to an unconfirmed payment.
- Some wording.

All four were fixed. The script's date check also wrongly failed a correct date (Thu 5 Nov = INV-4161's due date + 61 days, the first day it is more than 60 days overdue), so that check was widened.

**Rebuild after the step 01 decision.** Westgate's INV-4197 is now paid, so Westgate no longer has an invoice more than 30 days overdue. Its paragraph, its line in the decisions table and its line on slide 5 were removed. Every check was run again: all 13 pass.

**Round 4 and the independent review.** The memo then had a fourth review round (bottom line first, Harbourline split into labelled parts, the 48% scale line) and an independent review by a fresh Claude subagent that saw only the memo and `figures.csv`. It found no wrong figures; four of its six points were applied (see `memo-rounds.md`). The new numbers (INV-4207 2,852.39 at 29 days, INV-4238 2,245.74 at 5 days, 5,098.13, Brickyard 33 days) were each traced by the script. Every check was run again after these changes: **all 13 pass**.

## Compared with "Check your answer" (opened only after my own checks)

At first my figures were 3,170.15 higher than the answer box (40,048.40 against 36,878.25), because in step 01 I had held all eight "needs a person" payments. I then decided to apply the three safe parts (see step 01's `my-checks.md` and this step's `NOTES.md`) and rebuilt everything. Now:

| | Mine | Answer box |
| --- | ---: | ---: |
| Not yet due | 18,028.55 | 18,028.55 |
| 1 to 30 days | 12,441.91 | 12,441.91 |
| 31 to 60 days | 3,908.97 | 3,908.97 |
| 61 to 90 days | 1,414.76 | 1,414.76 |
| Over 90 days | 0.00 | 0.00 |
| Disputed | 1,084.06 | 1,084.06 |
| **Total still open** | **36,878.25** | **36,878.25** |
| **Overdue** | **17,765.64** | **17,765.64** |

Every line agrees. Riverside's 495.46 is left unapplied, as in the answer box's main case.
