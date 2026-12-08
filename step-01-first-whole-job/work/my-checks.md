# Step 01: My checks

## Instruction 5: one question first

**Question:** How many payments did Copperleaf receive last week, and what was their total?

**Answer:** 42 payments, totalling **31,367.91**, from `copperleaf/payments-week-44.csv` (received 26 to 30 October 2026).

I'll check this total again against the whole job's summary in the Check it section below.

## Instruction 5a: five payments, with help

| Payment | Invoice | Customer on invoice | Same as payer? | Open on invoice (amount − paid) | Payment | Matches exactly? |
| --- | --- | --- | --- | --- | --- | --- |
| PAY-9001 | INV-4215 | Sunny Side Diner (C022) | Yes | 792.45 − 0.00 = 792.45 | 792.45 | Yes |
| PAY-9002 | INV-4258 | Bluebell Tea House (C016) | Yes | 401.77 − 0.00 = 401.77 | 401.77 | Yes |
| PAY-9003 | INV-4216 | Peppercorn Noodle Bar (C028) | Yes | 520.91 − 0.00 = 520.91 | 520.91 | Yes |
| PAY-9004 | INV-4255 | Greenway Office Cafés (C029) | Yes | 1,637.58 − 0.00 = 1,637.58 | 1,637.58 | Yes |
| PAY-9006 | INV-4260 | Corner Cup Coffee Co. (C026) | Yes | 467.51 − 0.00 = 467.51 | 467.51 | Yes |

**How I checked:** I looked up each invoice number in `invoices.csv`, found its `customer_id` in `customers.csv`, and worked out amount minus amount paid. All five agree: 5 out of 5. (PAY-9001 matches by itself, but see PAY-9039 below: it pays the same invoice a second time.)

## Instruction 5b: five that don't add up

My request, in my own words:

> Use copperleaf/payments-week-44.csv, copperleaf/invoices.csv and copperleaf/customers.csv. Look only at PAY-9035, PAY-9036, PAY-9039, PAY-9040 and PAY-9042. For each one, tell me what is wrong with it and show the evidence from the files (the invoice line, the amounts, any other payment involved). Don't change any files.

What was wrong with each one, checked in the files:

- **PAY-9035** (Bluebell Tea House, 50.49, ref INV-4247): **part payment.** INV-4247 is Bluebell's invoice for 100.99 with nothing paid yet. 50.49 is about half of it, so 50.50 would still be open. It doesn't match exactly.
- **PAY-9036** (Station Square Kiosks, 401.05, ref INV-4242): **overpayment.** INV-4242 is for 281.05 with nothing paid yet, so they paid 120.00 too much. Policy 8.1 says the extra goes to unallocated payments. Note: `emails/03` asks for this 120.00 to go to a *new* bank account. Under policy 9.1 and 9.4 that is possible fraud: it must not be acted on, and it goes to Rosa the same day.
- **PAY-9039** (Sunny Side Diner, 792.45, ref INV-4215): **duplicate.** PAY-9001 on 27 October already paid INV-4215 with exactly 792.45. This second payment on 30 October quotes the same invoice and amount, so after PAY-9001 nothing is left open on it.
- **PAY-9040** (Quarry Lane Café, 152.91, ref INV-4122): **already paid.** INV-4122 (14 July 2026) shows amount 152.91, paid 152.91, status Paid. Nothing is open on it.
- **PAY-9042** (Little Fern Café, 212.40, ref INV-9999): **invoice doesn't exist.** There is no INV-9999 in `invoices.csv`. Little Fern's open invoices are INV-4228 (156.56, paid this week by PAY-9032) and INV-4271 (431.80), and neither equals 212.40.

## Instruction 8: Claude's evidence

Read back from `payment-matches.csv`: **42 rows** (42 different payment IDs), amount total **31,367.91**, **34 matched** (25,784.54) and **8 need a person** (5,583.37: PAY-9035 to PAY-9042). The `amount_applied` total is 25,784.54, because nothing is applied to a "needs a person" row.

## Check it

**How the checking was done:** a separate checker (a fresh subagent that had not seen how the work was made) wrote `work/check.py`. It matches the payments again from the Copperleaf files on its own, then compares its result with `payment-matches.csv` and `summary-for-rosa.md`. I ran it again myself afterwards: **ALL PASS**, exit code 0.

| Check | Result | What was found |
| --- | --- | --- |
| Every payment is there, once | ✅ Pass | 42 rows in the source and 42 in the work, no IDs missing, extra or repeated; every payer and amount agrees with the payments file |
| The total is right | ✅ Pass | Source 31,367.91 = CSV 31,367.91 = summary 31,367.91 = instruction 5's 31,367.91. The summary's counts (42 / 34 / 8) and its matched total (25,784.54) also agree |
| Spot-check five matches | ✅ Pass | All 34 matched rows checked, not just five: the invoice exists, its customer is the payer, the reference is the invoice number, the open amount equals the payment |
| Every "needs a person" has a reason I agree with | ✅ Pass | All 8 really fail the matching rule; the summary's table lists the same 8 IDs. Each suggested action follows section 8 (and section 9 for the Station Square email) |
| Nothing was guessed | ✅ Pass | No "needs a person" row has money applied; every matched row is backed by the checker's own match; no invoice is paid more than its open amount |
| Nothing changed that shouldn't | ✅ Pass | `git status` shows only `step-01-first-whole-job/work/` as new; `copperleaf/` and every README are unchanged |

**Small points the checker raised (not failures, left as they are):** the fraud warning could say that Ben makes the call-back (9.2) and that Rosa must approve any change of details (9.3), and the summary could give a 5-working-day deadline date for each payment (8.2).

**Compared with "Check your answer" (opened only after the checks above):** the 42 payments, the 31,367.91 total, the 34 matched and the same 8 needing a person all agree. At first, the amount left unallocated was different: I had applied **nothing** to the 8, so 5,583.37 was held, while the key applies the safe parts and leaves 2,413.22. I later decided to follow the key (see below).

## Applied after review (decision of 7 December 2026)

I decided to apply the parts of three "needs a person" payments that the files clearly support. Each one keeps "needs a person" as its result in `payment-matches.csv`, with an applied amount and a note saying why. **Step 02 applies these allocations together with the 34 matched rows.**

| Payment | Applied to | Amount applied | Why it is safe | What stays open or unallocated |
| --- | --- | ---: | --- | --- |
| PAY-9035 (Bluebell Tea House) | INV-4247 | 50.49 | Right payer, right invoice reference; it is a part payment | 50.50 stays open on INV-4247 |
| PAY-9036 (Station Square Kiosks) | INV-4242 | 281.05 | Right payer and reference; 281.05 is exactly what INV-4242 owed | The 120.00 extra stays unallocated (8.1); the refund email is possible fraud (9.4) |
| PAY-9038 (Westgate College Catering) | INV-4256 | 1,442.92 | Both invoices are named in the reference, both are Westgate's and open, and `emails/04` gives this split, which adds up exactly | Nothing |
| PAY-9038 (Westgate College Catering) | INV-4197 | 1,395.69 | As above | Nothing |
| **Total** | | **3,170.15** | | |

Everything else stays held, including Riverside's 495.46 (PAY-9037, no invoice reference) until Ben confirms it.

**Money left unallocated now:** 5,583.37 − 3,170.15 = **2,413.22**, made up of PAY-9036's extra 120.00 + PAY-9037 495.46 + PAY-9039 792.45 + PAY-9040 152.91 + PAY-9041 640.00 + PAY-9042 212.40. This equals the answer box.
