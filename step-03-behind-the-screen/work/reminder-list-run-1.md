Sources: `step-02-three-deliverables/work/claude/figures.csv` (open invoices) and `copperleaf/policies/credit-and-collections-policy.md` **version 4.0** (effective 1 March 2026), section 5.1 (reminder schedule) and section 6.2 (disputes). As of Monday 2 November 2026.

# Draft reminder list, run 1

> **DRAFT. Nothing has been sent and nobody has been contacted.** Under policy 5.2 and 5.3, a person checks each line against the ledger and then sends every reminder themselves.

## Invoices that have reached a reminder stage

The stage is the highest point in section 5.1 that the invoice has reached (7, 21, 35, 45 or 60 days overdue).

| Invoice | Customer | Due date | Open amount | Days overdue | Stage reached | Action (policy 5.1) | Who |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| INV-4141 | Harbourline Hotels Group (C001) | 2026-08-22 | 1,414.76 | 72 | 60 | Account placed on hold (section 4) | Finance Manager (Credit Controller proposes, Finance Manager approves, 4.3) |
| INV-4161 | Harbourline Hotels Group (C001) | 2026-09-05 | 1,115.12 | 58 | 45 | Final notice, signed by the Finance Manager | Finance Manager (Credit Controller drafts, section 11) |
| INV-4193 | Harbourline Hotels Group (C001) | 2026-09-25 | 2,583.78 | 38 | 35 | Phone call to the customer's accounts contact | Credit Controller |
| INV-4196 | Pocket Espresso Bar (C009) | 2026-09-26 | 210.07 | 37 | 35 | Phone call to the customer's accounts contact | Credit Controller |
| INV-4206 | Pocket Espresso Bar (C009) | 2026-10-04 | 129.15 | 29 | 21 | Second reminder, with a statement of the account | Credit Controller |
| INV-4207 | Harbourline Hotels Group (C001) | 2026-10-04 | 2,852.39 | 29 | 21 | Second reminder, with a statement of the account | Credit Controller |
| INV-4217 | Seven Bridges Hostel (C030) | 2026-10-14 | 341.14 | 19 | 7 | Friendly reminder email | Credit Controller |
| INV-4220 | Riverside Deli (C010) | 2026-10-16 | 495.46 | 17 | 7 | Friendly reminder email | Credit Controller |
| INV-4221 | Maple Court Care Home (C024) | 2026-10-17 | 1,487.44 | 16 | 7 | Friendly reminder email | Credit Controller |
| INV-4224 | Westgate College Catering (C019) | 2026-10-18 | 3,037.99 | 15 | 7 | Friendly reminder email | Credit Controller |
| INV-4231 | Westgate College Catering (C019) | 2026-10-24 | 941.00 | 9 | 7 | Friendly reminder email | Credit Controller |
| INV-4234 | Fig & Honey Patisserie (C025) | 2026-10-25 | 187.61 | 8 | 7 | Friendly reminder email | Credit Controller |

12 invoices, 14,795.91 in total.

## Overdue, but no stage reached yet (under 7 days)

| Invoice | Customer | Due date | Open amount | Days overdue | Next stage |
| --- | --- | --- | ---: | ---: | --- |
| INV-4237 | Morning Tide Coffee (C005) | 2026-10-28 | 202.72 | 5 | 7 days on 2026-11-04 |
| INV-4238 | Harbourline Hotels Group (C001) | 2026-10-28 | 2,245.74 | 5 | 7 days on 2026-11-04 |
| INV-4245 | Fig & Honey Patisserie (C025) | 2026-10-31 | 521.27 | 2 | 7 days on 2026-11-07 |

## Left out

| Invoice | Customer | Open amount | Days overdue | Reason |
| --- | --- | ---: | ---: | --- |
| INV-4199 | Brickyard Bistro (C004) | 1,084.06 | 33 | Disputed. Reminders stop until the dispute is settled (6.2). Brickyard's other invoice, INV-4283, is not yet due, so there is nothing else to chase on that account. |

Invoices that are not yet due (24 in `figures.csv`) are not on this list.

## Notes for the person checking

1. **Harbourline hold.** INV-4141 is more than 60 days overdue, so policy 4.1 puts the **whole account** on hold, not just that invoice. If Harbourline's credit limit (in `customers.csv`, which I did not open for this run) is above 10,000, the Owner must be told the same day (4.3).
2. **Stage reached is not the same as reminders sent.** This list shows the highest stage each invoice has reached by its age. I have no record of which earlier reminders were actually sent, so check the account history before going straight to a later stage.
3. **Check against the ledger first (5.2).** `figures.csv` is the step 02 working file, not the ledger. Before anything is sent, confirm that each invoice is still unpaid, not credited and not disputed.
4. **Days overdue** were re-counted from each due date to 2 November 2026, and they match the `days_overdue` column in `figures.csv`.
