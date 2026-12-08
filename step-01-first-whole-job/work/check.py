#!/usr/bin/env python3
"""Independent check of step 01's payment matching (standard library only)."""
import csv
import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CL = ROOT / "copperleaf"
WORK = ROOT / "step-01-first-whole-job" / "work" / "claude"
D = Decimal
failures = []


def report(name, ok, evidence):
    print(f"\n[{'PASS' if ok else 'FAIL'}] {name}")
    for line in evidence:
        print("   ", line)
    if not ok:
        failures.append(name)


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


payments = read(CL / "payments-week-44.csv")
invoices = {r["invoice_no"]: r for r in read(CL / "invoices.csv")}
customers = {r["customer_id"]: r["name"] for r in read(CL / "customers.csv")}
work = read(WORK / "payment-matches.csv")
summary = (WORK / "summary-for-rosa.md").read_text(encoding="utf-8")

# ---- Independent matching, in date order (stable on file order) ----
open_amt = {k: D(v["amount"]) - D(v["amount_paid"]) for k, v in invoices.items()}
mine = {}  # payment_id -> (result, invoice_no, why)
for p in sorted(payments, key=lambda r: r["date_received"]):
    amt, ref, payer = D(p["amount"]), p["reference"].strip(), p["payer_name"]
    inv = invoices.get(ref)
    if inv is None:
        why = f"reference '{ref}' is not a single existing invoice"
    elif customers.get(inv["customer_id"]) != payer:
        why = f"{ref} belongs to {customers.get(inv['customer_id'])}, not {payer}"
    elif open_amt[ref] != amt:
        why = f"{ref} has {open_amt[ref]} open (status {inv['status']}), paid {amt}"
    else:
        open_amt[ref] -= amt
        mine[p["payment_id"]] = ("matched", ref, "exact")
        continue
    mine[p["payment_id"]] = ("needs a person", "", why)

src = {p["payment_id"]: p for p in payments}
wk = {}
dupes = []
for r in work:
    if r["payment_id"] in wk:
        dupes.append(r["payment_id"])
    wk[r["payment_id"]] = r

# ---- Documented "applied after review" allocations (my-checks.md) ----
mychecks = (ROOT / "step-01-first-whole-job" / "work" / "my-checks.md").read_text(encoding="utf-8")
documented = []  # (payment_id, invoice_no, amount)
if "## Applied after review" in mychecks:
    sect = mychecks.split("## Applied after review", 1)[1].split("\n## ", 1)[0]
    for m in re.finditer(r"^\|\s*(PAY-\d+)[^|]*\|\s*(INV-\d+)\s*\|\s*([\d,]+\.\d\d)\s*\|", sect, re.M):
        documented.append((m.group(1), m.group(2), D(m.group(3).replace(",", ""))))
email04 = (CL / "emails" / "04-westgate-remittance.md").read_text(encoding="utf-8")
remit = {m.group(1): D(m.group(2).replace(",", ""))
         for m in re.finditer(r"^-\s*(INV-\d+):\s*([\d,]+\.\d\d)", email04, re.M)}
doc_total = sum(a for _, _, a in documented)
# matched + documented applications, recomputed from the sources (not from the work csv)

# ---- Check 1 ----
ev = [f"source rows={len(payments)}, work rows={len(work)}"]
ok = len(payments) == len(work) and not dupes and set(src) == set(wk)
if dupes:
    ev.append(f"duplicated ids: {dupes}")
missing, extra = set(src) - set(wk), set(wk) - set(src)
if missing or extra:
    ev.append(f"missing={sorted(missing)} extra={sorted(extra)}")
for pid in sorted(set(src) & set(wk)):
    s, w = src[pid], wk[pid]
    if s["payer_name"] != w["payer_name"] or D(s["amount"]) != D(w["amount"]):
        ok = False
        ev.append(f"{pid}: source {s['payer_name']} {s['amount']} vs work {w['payer_name']} {w['amount']}")
report("1. Every payment is there, once, with payer and amount as in source", ok, ev)

# ---- Check 2 ----
def money(s):
    return D(s.replace(",", ""))


src_total = sum(D(p["amount"]) for p in payments)
work_total = sum(D(r["amount"]) for r in work)
m_ids = [k for k, v in mine.items() if v[0] == "matched"]
n_ids = sorted(k for k, v in mine.items() if v[0] != "matched")
m_total = sum(D(src[k]["amount"]) for k in m_ids)
n_total = sum(D(src[k]["amount"]) for k in n_ids)
ev = [f"source total={src_total}, work csv total={work_total}",
      f"independent: matched {len(m_ids)} / {m_total}; needs a person {len(n_ids)} / {n_total}"]
ok = src_total == work_total
rows = {}
for label, key in (("Received", "received"), ("Matched", "matched"), ("Needs a person", "needs")):
    m = re.search(r"^\|\s*" + re.escape(label) + r"[^|]*\|\s*([\d,]+)\s*\|\s*([\d,.]+)\s*\|", summary, re.M)
    rows[key] = (int(m.group(1).replace(",", "")), money(m.group(2))) if m else None
ev.append(f"summary table: {rows}")
expect = {"received": (len(payments), src_total), "matched": (len(m_ids), m_total),
          "needs": (len(n_ids), n_total)}
for k, v in expect.items():
    if rows[k] != v:
        ok = False
        ev.append(f"MISMATCH {k}: summary {rows[k]} vs independent {v}")
m = re.search(r"^\|\s*of which applied after review[^|]*\|\s*(\d+)\s*\|\s*([\d,.]+)\s*\|", summary, re.M | re.I)
s_applied = (int(m.group(1)), money(m.group(2))) if m else None
m = re.search(r"^\|\s*Left unallocated[^|]*\|[^|]*\|\s*([\d,.]+)\s*\|", summary, re.M | re.I)
s_unalloc = money(m.group(1)) if m else None
indep_applied = m_total + doc_total
indep_unalloc = src_total - indep_applied
ev.append(f"independent applied after review: {len({d[0] for d in documented})} payments / {doc_total}; "
          f"all applied {indep_applied}; left unallocated {indep_unalloc}")
ev.append(f"summary: applied after review {s_applied}; left unallocated {s_unalloc}")
if s_applied != (len({d[0] for d in documented}), doc_total):
    ok = False
    ev.append("MISMATCH applied-after-review row")
if s_unalloc != indep_unalloc:
    ok = False
    ev.append("MISMATCH left-unallocated row")
work_applied = sum(D(r["amount_applied"] or "0") for r in work)
ev.append(f"csv amount_applied total {work_applied}")
if work_applied != indep_applied:
    ok = False
    ev.append("MISMATCH csv amount_applied total vs independent")
report("2. Totals and counts agree (source, csv, summary)", ok, ev)

# ---- Check 3 ----
ok, ev = True, []
work_matched = [r for r in work if r["result"].strip().lower() == "matched"]
for r in work_matched:
    pid, ino = r["payment_id"], r["invoice_no"]
    inv = invoices.get(ino)
    probs = []
    if inv is None:
        probs.append("invoice missing")
    else:
        if customers.get(inv["customer_id"]) != src[pid]["payer_name"]:
            probs.append("customer != payer")
        if src[pid]["reference"].strip() != ino:
            probs.append("reference != invoice_no")
        if D(inv["amount"]) - D(inv["amount_paid"]) != D(src[pid]["amount"]):
            probs.append(f"open {D(inv['amount']) - D(inv['amount_paid'])} != amount")
        if D(r["amount_applied"]) != D(src[pid]["amount"]):
            probs.append("amount_applied != amount")
    if mine[pid][0] != "matched":
        probs.append(f"independent says needs a person: {mine[pid][2]}")
    if probs:
        ok = False
    ev.append(f"{pid} -> {ino}: {'OK' if not probs else '; '.join(probs)}")
report(f"3. All {len(work_matched)} matched rows verified (spot check = all)", ok, ev)

# ---- Check 4 ----
ok, ev = True, []
work_np = sorted(r["payment_id"] for r in work if r["result"].strip().lower() == "needs a person")
if work_np != n_ids:
    ok = False
    ev.append(f"work needs-a-person {work_np} != independent {n_ids}")
for pid in work_np:
    p = src[pid]
    ev.append(f"{pid} {p['date_received']} {p['payer_name']} {p['amount']} ref='{p['reference']}'")
    ev.append(f"    independent: {mine[pid][2]}")
    for ref in re.findall(r"INV-\d+", p["reference"]):
        inv = invoices.get(ref)
        if inv:
            ev.append(f"    {ref}: {customers.get(inv['customer_id'])}, amount {inv['amount']}, "
                      f"paid {inv['amount_paid']}, status {inv['status']}")
        else:
            ev.append(f"    {ref}: not in invoices.csv")
    payer_open = [(k, D(v["amount"]) - D(v["amount_paid"])) for k, v in invoices.items()
                  if customers.get(v["customer_id"]) == p["payer_name"] and D(v["amount"]) != D(v["amount_paid"])]
    ev.append(f"    payer's open invoices: {payer_open or 'none / not a customer'}")
    ev.append(f"    work reason: {wk[pid]['reason']}")
sec = summary.split("## Payments that need a person", 1)
table_ids = sorted(set(re.findall(r"^\|\s*(PAY-\d+)", sec[1].split("\n## ", 1)[0], re.M))) if len(sec) > 1 else []
ev.append(f"summary table ids: {table_ids}")
if table_ids != n_ids:
    ok = False
    ev.append("summary table ids differ from independent needs-a-person ids")
report("4. Needs-a-person rows really fail the rule; summary lists the same ids", ok, ev)

# ---- Check 5 ----
ok, ev = True, []
after_matched = open_amt  # open amounts after the independently matched payments
doc_by_pay = {}
for pid, ino, a in documented:
    doc_by_pay.setdefault(pid, []).append((ino, a))
ev.append(f"documented in my-checks.md: {documented}")
# 5a: verify each documented application against the files
for pid, allocs in doc_by_pay.items():
    p = src.get(pid)
    if p is None or mine[pid][0] == "matched":
        ok = False
        ev.append(f"{pid}: not a needs-a-person payment in the source")
        continue
    refs = re.findall(r"INV-\d+", p["reference"])
    total = D(0)
    for ino, a in allocs:
        inv = invoices.get(ino)
        probs = []
        if inv is None:
            probs.append("invoice missing")
        else:
            if customers.get(inv["customer_id"]) != p["payer_name"]:
                probs.append("payer is not the invoice's customer")
            if ino not in refs:
                probs.append("invoice not referenced by payment")
            if inv["status"] not in ("Open",) or after_matched[ino] <= 0:
                probs.append(f"invoice not open (status {inv['status']}, open {after_matched[ino]})")
            if a > after_matched[ino]:
                probs.append(f"applies {a} > open after matches {after_matched[ino]}")
        total += a
        ev.append(f"{pid} -> {ino} {a}: {'OK' if not probs else '; '.join(probs)}"
                  + (f" (open after matches {after_matched.get(ino)})" if inv else ""))
        if probs:
            ok = False
    if total > D(p["amount"]):
        ok = False
        ev.append(f"{pid}: applied {total} > payment {p['amount']}")
    if len(allocs) > 1:  # split payment: must equal remittance email and sum to payment
        split = {i: a for i, a in allocs}
        if split != remit or total != D(p["amount"]):
            ok = False
            ev.append(f"{pid}: split {split} vs emails/04 {remit}, sum {total} vs payment {p['amount']}")
        else:
            ev.append(f"{pid}: split equals emails/04 {remit} and sums to {total} = payment")
    if pid == "PAY-9036":
        o = D(invoices["INV-4242"]["amount"]) - D(invoices["INV-4242"]["amount_paid"])
        if total != o:
            ok = False
        ev.append(f"PAY-9036 applied {total} vs INV-4242 open {o}; unallocated {D(p['amount']) - total}")
# 5b: csv rows agree with documentation; no other needs-a-person row applies money
for r in work:
    pid, res = r["payment_id"], r["result"].strip().lower()
    applied_amt = D(r["amount_applied"] or "0")
    if res not in ("matched", "needs a person"):
        ok = False
        ev.append(f"{pid} unknown result '{r['result']}'")
    if res == "needs a person":
        expected = sum((a for _, a in doc_by_pay.get(pid, [])), D(0))
        if applied_amt != expected:
            ok = False
            ev.append(f"{pid} needs a person: csv applies {applied_amt}, documented {expected}")
        if pid in doc_by_pay:
            csv_invs = sorted(re.findall(r"INV-\d+", r["invoice_no"]))
            if csv_invs != sorted(i for i, _ in doc_by_pay[pid]):
                ok = False
                ev.append(f"{pid} csv invoice_no '{r['invoice_no']}' differs from documented")
# 5c: matched rows supported; no invoice over-applied counting all applications
applied = {}
for r in work_matched:
    if mine[r["payment_id"]] != ("matched", r["invoice_no"], "exact"):
        ok = False
        ev.append(f"{r['payment_id']} applied to {r['invoice_no']} not supported by independent match")
    applied[r["invoice_no"]] = applied.get(r["invoice_no"], D(0)) + D(r["amount_applied"])
for pid, ino, a in documented:
    applied[ino] = applied.get(ino, D(0)) + a
over = []
for ino, a in applied.items():
    o = D(invoices[ino]["amount"]) - D(invoices[ino]["amount_paid"]) if ino in invoices else D(0)
    if a > o:
        over.append(f"{ino} {a} > open {o}")
if over:
    ok = False
    ev.append(f"over-applied: {over}")
ev.append(f"{len(applied)} invoices received applications (all rows); over-applied: {len(over)}")
report("5. Nothing was guessed or over-applied (only documented after-review applications)", ok, ev)

# ---- Check 6 ----
def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout


status = git("status", "--porcelain")
diffstat = git("diff", "--stat")
cl_diff = git("diff", "HEAD", "--stat", "--", "copperleaf/")
ev = ["git status --porcelain:"] + ["  " + l for l in status.splitlines()] + \
     ["git diff --stat:"] + ["  " + l for l in diffstat.splitlines() or ["(none)"]]
ALLOWED = ("step-01-first-whole-job/", "step-02-three-deliverables/")
paths = [l[3:].strip('"') for l in status.splitlines()]
bad = [p for p in paths if not p.startswith(ALLOWED)]
readmes = [p for p in paths if p.endswith("README.md")]
ok = not bad and not readmes and not cl_diff.strip()
if readmes:
    ev.append(f"bootcamp-owned README changed: {readmes}")
if bad:
    ev.append(f"changes outside step-01/step-02: {bad}")
ev.append("copperleaf/ unchanged" if not cl_diff.strip() else f"copperleaf/ changed: {cl_diff}")
report("6. Only step-01/ and step-02/ changed; copperleaf/ and READMEs untouched", ok, ev)

print("\nRESULT:", "ALL PASS" if not failures else f"{len(failures)} FAIL: {failures}")
sys.exit(1 if failures else 0)
