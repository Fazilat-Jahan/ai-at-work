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
for r in work:
    if r["result"].strip().lower() != "matched" and D(r["amount_applied"] or "0") != 0:
        ok = False
        ev.append(f"{r['payment_id']} needs a person but applied {r['amount_applied']}")
    if r["result"].strip().lower() not in ("matched", "needs a person"):
        ok = False
        ev.append(f"{r['payment_id']} unknown result '{r['result']}'")
applied = {}
for r in work_matched:
    if mine[r["payment_id"]] != ("matched", r["invoice_no"], "exact"):
        ok = False
        ev.append(f"{r['payment_id']} applied to {r['invoice_no']} not supported by independent match")
    applied[r["invoice_no"]] = applied.get(r["invoice_no"], D(0)) + D(r["amount_applied"])
for ino, a in applied.items():
    o = D(invoices[ino]["amount"]) - D(invoices[ino]["amount_paid"]) if ino in invoices else D(0)
    if a > o:
        ok = False
        ev.append(f"{ino} over-applied: {a} > open {o}")
ev.append(f"{len(applied)} invoices received applications; none over-applied" if ok else "see above")
report("5. Nothing was guessed or over-applied", ok, ev)

# ---- Check 6 ----
def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout


status = git("status", "--porcelain")
diffstat = git("diff", "--stat")
cl_diff = git("diff", "HEAD", "--stat", "--", "copperleaf/")
ev = ["git status --porcelain:"] + ["  " + l for l in status.splitlines()] + \
     ["git diff --stat:"] + ["  " + l for l in diffstat.splitlines() or ["(none)"]]
bad = [l for l in status.splitlines() if not l[3:].strip('"').startswith("step-01-first-whole-job/")]
ok = not bad and not cl_diff.strip()
if bad:
    ev.append(f"changes outside step-01: {bad}")
ev.append("copperleaf/ unchanged" if not cl_diff.strip() else f"copperleaf/ changed: {cl_diff}")
report("6. Only step-01-first-whole-job/ changed; copperleaf/ untouched", ok, ev)

print("\nRESULT:", "ALL PASS" if not failures else f"{len(failures)} FAIL: {failures}")
sys.exit(1 if failures else 0)
