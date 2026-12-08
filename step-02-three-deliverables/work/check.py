#!/usr/bin/env python3
"""Independent check of step 02's aged-debt figures (work/claude/figures.csv).

Recomputes the open ledger from copperleaf/invoices.csv plus the matched
payments in step-01's payment-matches.csv, then compares. Python 3 stdlib only.
Add more checks as functions and register them in CHECKS at the bottom.
"""
import csv
import re
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INVOICES = ROOT / "copperleaf" / "invoices.csv"
CUSTOMERS = ROOT / "copperleaf" / "customers.csv"
MATCHES = ROOT / "step-01-first-whole-job" / "work" / "claude" / "payment-matches.csv"
MY_CHECKS = ROOT / "step-01-first-whole-job" / "work" / "my-checks.md"
FIGURES = ROOT / "step-02-three-deliverables" / "work" / "claude" / "figures.csv"
OUTDIR = ROOT / "step-02-three-deliverables" / "work" / "claude"
XLSX = OUTDIR / "aged-receivables.xlsx"
DOCX = OUTDIR / "overdue-memo.docx"
PPTX = OUTDIR / "monday-slides.pptx"
POLICY = ROOT / "copperleaf" / "policies" / "credit-and-collections-policy.md"
PAYMENTS = ROOT / "copperleaf" / "payments-week-44.csv"
AS_OF = date(2026, 11, 2)
BANDS = ["not yet due", "1-30", "31-60", "61-90", "over 90"]


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def money(s):
    return Decimal(s.strip() or "0")


def band_for(days):
    if days <= 0:
        return "not yet due"
    if days <= 30:
        return "1-30"
    if days <= 60:
        return "31-60"
    if days <= 90:
        return "61-90"
    return "over 90"


def norm_band(s):
    s = s.strip().lower().replace("–", "-").replace(" days", "")
    return {"90+": "over 90", ">90": "over 90", "current": "not yet due"}.get(s, s)


# ---------- independent computation ----------

def parse_applied_after_review():
    """Rows (payment_id, invoice_no, amount) from the 'Applied after review' table in my-checks.md."""
    rows, in_sec = [], False
    for line in MY_CHECKS.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            in_sec = "applied after review" in line.lower()
            continue
        if not in_sec or not line.startswith("|"):
            continue
        cells = [c.strip().strip("*").strip() for c in line.strip("|").split("|")]
        pid = re.match(r"PAY-\d{4}", cells[0])
        inv = re.match(r"INV-\d{4}$", cells[1]) if len(cells) > 2 else None
        if pid and inv:
            rows.append((pid.group(0), inv.group(0), Decimal(cells[2].replace(",", ""))))
    return rows


def build_ledger():
    """Return (ledger dict, applied list, problems list)."""
    names = {r["customer_id"]: r["name"] for r in read_csv(CUSTOMERS)}
    ledger = {}
    for r in read_csv(INVOICES):
        ledger[r["invoice_no"]] = {
            "invoice_no": r["invoice_no"],
            "customer_id": r["customer_id"],
            "customer": names.get(r["customer_id"], "?UNKNOWN?"),
            "invoice_date": r["invoice_date"],
            "due_date": r["due_date"],
            "status": r["status"],
            "open_before": money(r["amount"]) - money(r["amount_paid"]),
        }
    for inv in ledger.values():
        inv["open"] = inv["open_before"]
    applied, problems = [], []
    matches = read_csv(MATCHES)
    reviewed = parse_applied_after_review()
    allocations = []  # (payment_id, invoice_no, amount)
    for m in matches:
        pid, res = m["payment_id"], m["result"].strip().lower()
        if res == "matched":
            allocations.append((pid, m["invoice_no"].strip(), money(m["amount_applied"])))
            continue
        mine = [r for r in reviewed if r[0] == pid]
        csv_amt = money(m["amount_applied"])
        tbl_amt = sum((r[2] for r in mine), Decimal("0"))
        if csv_amt != tbl_amt:
            problems.append(f"{pid}: payment-matches.csv amount_applied {csv_amt} but my-checks.md table applies {tbl_amt}")
        for r in mine:
            if r[1] not in m["invoice_no"].split():
                problems.append(f"{pid}: my-checks.md applies to {r[1]} but payment-matches.csv invoice_no is {m['invoice_no']!r}")
            allocations.append(r)
    unknown = {r[0] for r in reviewed} - {m["payment_id"] for m in matches}
    for u in sorted(unknown):
        problems.append(f"{u} is in my-checks.md table but not in payment-matches.csv")
    for pid, inv_no, amt in allocations:
        if inv_no not in ledger:
            problems.append(f"{pid} applied to unknown invoice {inv_no}")
            continue
        inv = ledger[inv_no]
        if amt > inv["open"]:
            problems.append(f"{pid} applies {amt} to {inv_no} but only {inv['open']} open")
        inv["open"] -= amt
        applied.append((pid, inv_no, amt, inv["open_before"], inv["open"]))
    for inv in ledger.values():
        d = (AS_OF - date.fromisoformat(inv["due_date"])).days
        inv["days"] = d
        inv["band"] = "disputed" if inv["status"] == "Disputed" else band_for(d)
    return ledger, applied, problems


def open_invoices(ledger):
    return {k: v for k, v in ledger.items() if v["open"] > 0}


def summarise(open_inv):
    total = sum((v["open"] for v in open_inv.values()), Decimal("0"))
    bands = {b: [0, Decimal("0")] for b in BANDS}
    disputed = [0, Decimal("0")]
    owed = {}
    for v in open_inv.values():
        tgt = disputed if v["band"] == "disputed" else bands[v["band"]]
        tgt[0] += 1
        tgt[1] += v["open"]
        owed[v["customer"]] = owed.get(v["customer"], Decimal("0")) + v["open"]
    overdue = sum((bands[b][1] for b in BANDS[1:]), Decimal("0"))
    top5 = sorted(owed.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    return {"total": total, "bands": bands, "disputed": disputed, "overdue": overdue, "top5": top5}


# ---------- checks (each returns True/False and prints evidence) ----------

def check_ledger_inputs(ctx):
    rev = parse_applied_after_review()
    print(f"Allocations applied: {len(ctx['applied'])} (34 expected matched + {len(rev)} from my-checks.md table)")
    for r in rev:
        print(f"  after review: {r[0]} {r[2]} -> {r[1]}")
    for p in ctx["problems"]:
        print(f"  PROBLEM: {p}")
    ok = not ctx["problems"]
    print("PASS" if ok else "FAIL", "- allocations apply cleanly; my-checks.md table agrees with payment-matches.csv; other needs-a-person rows apply 0.00")
    return ok


def report_independent(ctx):
    s = ctx["summary"]
    print(f"Open invoices: {len(ctx['open'])}   Total still open: {s['total']}")
    for b in BANDS:
        n, amt = s["bands"][b]
        print(f"  {b:<12} count {n:>3}  total {amt:>10}")
    print(f"  {'disputed':<12} count {s['disputed'][0]:>3}  total {s['disputed'][1]:>10}  (outside bands)")
    print(f"Total overdue (1-30 and older, excl. disputed): {s['overdue']}")
    print("Top five customers by amount owed (incl. disputed):")
    for i, (name, amt) in enumerate(s["top5"], 1):
        print(f"  {i}. {name:<30} {amt:>10}")
    return True


def find_col(header, *candidates):
    low = {h.strip().lower(): h for h in header}
    for c in candidates:
        if c in low:
            return low[c]
    for c in candidates:
        for k, h in low.items():
            if c in k:
                return h
    raise KeyError(f"no column like {candidates} in {header}")


def load_figures():
    rows = read_csv(FIGURES)
    header = list(rows[0].keys()) if rows else []
    cols = {
        "inv": find_col(header, "invoice_no", "invoice"),
        "open": find_col(header, "amount_open", "amount still open", "open"),
        "days": find_col(header, "days_overdue", "days"),
        "band": find_col(header, "age_band", "band"),
    }
    return rows, cols


def check_compare_figures(ctx):
    rows, c = ctx["fig_rows"], ctx["fig_cols"]
    print(f"figures.csv columns used: {c}")
    fig = {r[c["inv"]].strip(): r for r in rows}
    ok = True
    if len(fig) != len(rows):
        print(f"  FAIL duplicate invoice rows in figures.csv ({len(rows)} rows, {len(fig)} unique)")
        ok = False
    mine = ctx["open"]
    missing, extra = sorted(set(mine) - set(fig)), sorted(set(fig) - set(mine))
    print(f"  Invoices: mine {len(mine)}, figures.csv {len(fig)}; missing {missing or 'none'}; extra {extra or 'none'}")
    ok &= not missing and not extra
    mism = []
    for k in sorted(set(mine) & set(fig)):
        v, r = mine[k], fig[k]
        exp_band = v["band"]
        got = (money(r[c["open"]]), int(r[c["days"]]), norm_band(r[c["band"]]))
        if got != (v["open"], v["days"], exp_band):
            mism.append(f"{k}: expected ({v['open']}, {v['days']}, {exp_band}) got {got}")
    for m in mism:
        print(f"  MISMATCH {m}")
    print(f"  Per-invoice amount/days/band mismatches: {len(mism)}")
    ok &= not mism
    print("PASS" if ok else "FAIL", "- figures.csv matches independent recomputation")
    return ok


def check_grand_total(ctx):
    rows, c = ctx["fig_rows"], ctx["fig_cols"]
    fig_total = sum((money(r[c["open"]]) for r in rows), Decimal("0"))
    mine = ctx["summary"]["total"]
    ok = fig_total == mine
    print(f"(1) Sum of figures.csv {c['open']}: {fig_total}; independent total: {mine}")
    print("PASS" if ok else "FAIL", "- grand total equals sum of figures.csv amount column")
    return ok


def check_three_ages(ctx):
    op = ctx["open"]
    nyd = [v for v in op.values() if v["band"] == "not yet due"]
    b130 = [v for v in op.values() if v["band"] == "1-30"]
    banded = [v for v in op.values() if v["band"] != "disputed"]
    picks = []
    if nyd:
        picks.append(min(nyd, key=lambda v: v["days"] * -1))  # nearest to due
    if b130:
        picks.append(b130[len(b130) // 2])
    if banded:
        picks.append(max(banded, key=lambda v: v["days"]))
    ok = len(picks) == 3
    fig = {r[ctx["fig_cols"]["inv"]].strip(): r for r in ctx["fig_rows"]}
    c = ctx["fig_cols"]
    print("(2) Three ages worked out (as of 2026-11-02):")
    for v in picks:
        r = fig.get(v["invoice_no"])
        fb = f"figures.csv says {r[c['days']]} / {r[c['band']]}" if r else "NOT in figures.csv"
        print(f"  {v['invoice_no']} due {v['due_date']}: 2026-11-02 - {v['due_date']} = {v['days']} days -> {v['band']}  ({fb})")
        if not r or int(r[c["days"]]) != v["days"] or norm_band(r[c["band"]]) != v["band"]:
            ok = False
    print("PASS" if ok else "FAIL", "- three ages agree")
    return ok


def check_paid_not_open(ctx):
    fig_invs = {r[ctx["fig_cols"]["inv"]].strip() for r in ctx["fig_rows"]}
    cleared = [a for a in ctx["applied"] if a[4] == 0][:2]
    ok = len(cleared) == 2
    print("(3) Invoices paid by a matched payment last week:")
    for pid, inv, amt, before, after in cleared:
        present = inv in fig_invs
        print(f"  {pid} applied {amt} to {inv}: open {before} -> {after}; in figures.csv: {present}")
        ok &= not present
    leaked = [a[1] for a in ctx["applied"] if a[4] == 0 and a[1] in fig_invs]
    print(f"  All fully-cleared invoices found in figures.csv: {leaked or 'none'}")
    ok &= not leaked
    print("PASS" if ok else "FAIL", "- paid invoices do not appear as open")
    return ok


def check_disputed(ctx):
    c = ctx["fig_cols"]
    disputed = [v for v in ctx["open"].values() if v["status"] == "Disputed"]
    ok = bool(disputed)
    print("(4) Disputed invoices:")
    fig = {r[c["inv"]].strip(): r for r in ctx["fig_rows"]}
    for v in disputed:
        r = fig.get(v["invoice_no"])
        fb = norm_band(r[c["band"]]) if r else None
        in_band = fb in BANDS
        print(f"  {v['invoice_no']} {v['customer']} {v['open']} (due {v['due_date']}, {v['days']} days): "
              f"figures.csv band = {fb!r}; counted in an age band: {in_band}")
        ok &= r is not None and not in_band
    s = ctx["summary"]
    banded_sum = sum((s["bands"][b][1] for b in BANDS), Decimal("0"))
    print(f"  Bands {banded_sum} + disputed {s['disputed'][1]} = {banded_sum + s['disputed'][1]} (total {s['total']})")
    ok &= banded_sum + s["disputed"][1] == s["total"]
    print("PASS" if ok else "FAIL", "- disputed shown on its own and kept out of bands")
    return ok


# ---------- step 02 deliverables: xlsx, docx, pptx ----------

MONEY_RE = re.compile(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d{2})?(?![\d])|(?<![\w.,])\d+\.\d{2}(?![\d])")
MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def D(x):
    """Decimal from a number or a '1,234.56' string, rounded to the cent."""
    if isinstance(x, str):
        x = x.replace(",", "").strip()
    return Decimal(str(x)).quantize(Decimal("0.01"))


def customer_totals(ctx):
    t = {}
    for v in ctx["open"].values():
        t[v["customer"]] = t.get(v["customer"], Decimal("0")) + v["open"]
    return t


def load_deliverables(ctx):
    """D. Open each file with its library; store the parsed objects in ctx."""
    import openpyxl, docx, pptx
    ok = True
    for key, path, opener in [
        ("wb", XLSX, lambda p: openpyxl.load_workbook(p)),
        ("doc", DOCX, lambda p: docx.Document(p)),
        ("prs", PPTX, lambda p: pptx.Presentation(p)),
    ]:
        try:
            ctx[key] = opener(path)
            print(f"  opened {path.name}")
        except Exception as e:
            print(f"  FAIL cannot open {path.name}: {e!r}")
            ctx[key] = None
            ok = False
    if ctx.get("wb"):
        print(f"  xlsx sheets: {ctx['wb'].sheetnames}")
    if ctx.get("doc"):
        print(f"  docx: {len(ctx['doc'].paragraphs)} paragraphs, {len(ctx['doc'].tables)} tables")
    if ctx.get("prs"):
        n = len(ctx["prs"].slides)
        print(f"  pptx slides: {n} (need exactly 5)")
        ok &= n == 5
    print("PASS" if ok else "FAIL", "- all three files open; pptx has 5 slides")
    return ok


def find_label_row(ws, text):
    for row in ws.iter_rows():
        c = row[0]
        if isinstance(c.value, str) and c.value.strip().lower().startswith(text):
            return c.row
    return None


def check_xlsx(ctx):
    """E. Formulas on Summary, evaluated with pycel; Invoices sheet contents, order, autofilter."""
    from pycel import ExcelCompiler
    wb, s = ctx["wb"], ctx["summary"]
    ok = True
    ws = wb["Summary"]
    xl = ExcelCompiler(filename=str(XLSX))
    targets = {b: s["bands"][b][1] for b in BANDS}
    targets["disputed"] = s["disputed"][1]
    counts = {b: s["bands"][b][0] for b in BANDS}
    counts["disputed"] = s["disputed"][0]
    rows = {}
    for b in BANDS + ["disputed"]:
        rows[b] = find_label_row(ws, b)
    rows["overdue"] = find_label_row(ws, "overdue")
    rows["grand"] = find_label_row(ws, "grand total")
    targets["overdue"] = s["overdue"]
    targets["grand"] = s["total"]
    ctx["sheet_vals"] = {}
    print("  Summary cell | formula | pycel value | expected")
    for k, r in rows.items():
        if r is None:
            print(f"  FAIL no Summary row labelled {k!r}")
            ok = False
            continue
        cell = f"C{r}"
        f = ws[cell].value
        is_f = isinstance(f, str) and f.startswith("=")
        val = D(xl.evaluate(f"Summary!{cell}"))
        ctx["sheet_vals"][k] = val
        good = is_f and val == targets[k]
        line = f"  {cell:<4} {str(f)[:60]:<60} {val:>10} {targets[k]:>10}"
        if k in counts:
            bc = xl.evaluate(f"Summary!B{r}")
            line += f"  count {bc} vs {counts[k]}"
            good &= int(bc) == counts[k]
        print(line + ("" if good else "  <-- FAIL"))
        ok &= good
    print(f"  Grand total is in Summary!C{rows['grand']}")
    # top-five customers block on Summary (if present)
    tops = []
    for row in ws.iter_rows(min_row=1):
        a, b = row[0], row[1] if len(row) > 1 else None
        if b is not None and isinstance(b.value, str) and b.value.startswith("=SUMIF") and "$C$" in b.value:
            tops.append((a.value, D(xl.evaluate(f"Summary!{b.coordinate}")), b.coordinate))
    ctx["sheet_top"] = tops[:5]
    for (name, amt, coord), (ename, eamt) in zip(tops[:5], s["top5"]):
        good = name == ename and amt == eamt
        print(f"  {coord} {name}: {amt} vs {ename}: {eamt}" + ("" if good else "  <-- FAIL"))
        ok &= good
    if len(tops) < 5:
        print("  WARN fewer than five customer rows on Summary")
    # Invoices sheet
    wi = wb["Invoices"]
    hdr = [c.value for c in wi[1]]
    ci = {h: i for i, h in enumerate(hdr)}
    inv_col = next(i for h, i in ci.items() if h and "invoice" == h.strip().lower())
    amt_col = next(i for h, i in ci.items() if h and "amount" in h.lower())
    days_col = next(i for h, i in ci.items() if h and "days" in h.lower())
    data = [r for r in wi.iter_rows(min_row=2, values_only=True) if r[inv_col]]
    sheet = {r[inv_col]: D(r[amt_col]) for r in data}
    mine = {k: v["open"] for k, v in ctx["open"].items()}
    diff = sorted(set(sheet.items()) ^ set(mine.items()))
    print(f"  Invoices sheet: {len(sheet)} invoices (mine {len(mine)}); invoice/amount differences: {diff or 'none'}")
    ok &= not diff and len(data) == len(mine)
    days = [r[days_col] for r in data]
    sorted_ok = all(days[i] >= days[i + 1] for i in range(len(days) - 1))
    print(f"  Sorted by days overdue, oldest first: {sorted_ok} (first {days[:3]}, last {days[-3:]})")
    af = wi.auto_filter.ref
    af_ok = bool(af) and af.split(":")[0].rstrip("0123456789") == "A" and af.split(":")[0][1:] == "1"
    print(f"  Autofilter: {af!r} (must start at header row 1)")
    ok &= sorted_ok and af_ok
    print("PASS" if ok else "FAIL", "- sheet totals are formulas and evaluate to the independent figures")
    return ok


def memo_text(doc):
    parts = [p.text for p in doc.paragraphs]
    for t in doc.tables:
        for r in t.rows:
            parts.append(" | ".join(c.text for c in r.cells))
    for sec in doc.sections:
        for p in sec.footer.paragraphs + sec.header.paragraphs:
            parts.append(p.text)
    return "\n".join(x for x in parts if x.strip())


def slide_texts(prs):
    out = []
    for i, sl in enumerate(prs.slides, 1):
        parts, chart = [], []
        for sh in sl.shapes:
            if sh.has_text_frame:
                parts.append(sh.text_frame.text)
            if getattr(sh, "has_table", False) and sh.has_table:
                for r in sh.table.rows:
                    parts.append(" | ".join(c.text for c in r.cells))
            if getattr(sh, "has_chart", False) and sh.has_chart:
                cats = list(sh.chart.plots[0].categories)
                for se in sh.chart.series:
                    chart.append((se.name, list(zip(cats, se.values))))
        out.append({"n": i, "text": "\n".join(parts), "chart": chart})
    return out


def num_after(text, pattern):
    m = re.search(pattern, text, re.I | re.S)
    return D(m.group(1)) if m else None


def check_agree(ctx):
    """F. Sheet, memo and slides agree with the independent figures; scan stray money numbers."""
    s = ctx["summary"]
    exp = {"total": s["total"], "overdue": s["overdue"], "disputed": s["disputed"][1]}
    memo = memo_text(ctx["doc"])
    slides = slide_texts(ctx["prs"])
    ok, warn = True, False
    found = {"sheet": {"total": ctx["sheet_vals"].get("grand"), "overdue": ctx["sheet_vals"].get("overdue"),
                       "disputed": ctx["sheet_vals"].get("disputed")}}
    found["memo"] = {
        "total": num_after(memo, r"owe Copperleaf ([\d,]+\.\d{2})"),
        "overdue": num_after(memo, r"([\d,]+\.\d{2}) is overdue"),
        "disputed": num_after(memo, r"([\d,]+\.\d{2})[^.\n]*is disputed"),
    }
    # memo band table
    for t in ctx["doc"].tables:
        hdr = [c.text.strip().lower() for c in t.rows[0].cells]
        if "total" in hdr and len(t.rows) > 1:
            vals = [c.text for c in t.rows[1].cells]
            row = dict(zip(hdr, vals))
            found["memo table"] = {"total": D(row["total"]), "disputed": D(row.get("disputed", "0"))}
            band_map = {"not yet due": "not yet due", "1-30 days": "1-30", "31-60 days": "31-60",
                        "61-90 days": "61-90", "over 90": "over 90"}
            for h, b in band_map.items():
                if h in row:
                    good = D(row[h]) == s["bands"][b][1]
                    print(f"  memo table {h}: {row[h]} vs {s['bands'][b][1]}" + ("" if good else "  <-- FAIL"))
                    ok &= good
    st = "\n".join(x["text"] for x in slides)
    found["slides"] = {
        "total": num_after(st, r"Total owed\s*\n\s*([\d,]+\.\d{2})"),
        "overdue": num_after(st, r"Overdue\s*\n\s*([\d,]+\.\d{2})"),
        "disputed": num_after(st, r"Disputed[^\n]*\n\s*([\d,]+\.\d{2})"),
    }
    for x in slides:
        for name, pts in x["chart"]:
            cd = {str(c).lower(): D(v) for c, v in pts}
            tot = sum(cd.values(), Decimal("0"))
            found[f"slide {x['n']} chart"] = {"total": tot, "disputed": cd.get("disputed")}
            band_map = {"not yet due": "not yet due", "1-30 days": "1-30", "31-60 days": "31-60",
                        "61-90 days": "61-90", "over 90 days": "over 90"}
            for h, b in band_map.items():
                good = cd.get(h) == s["bands"][b][1]
                print(f"  chart {h}: {cd.get(h)} vs {s['bands'][b][1]}" + ("" if good else "  <-- FAIL"))
                ok &= good
    for src, d in found.items():
        for k, v in d.items():
            good = v == exp[k]
            print(f"  {src:<15} {k:<9} {v} vs {exp[k]}" + ("" if good else "  <-- FAIL"))
            ok &= good
    # top five on slides / sheet
    for x in slides:
        rows = [ln.split(" | ") for ln in x["text"].splitlines() if " | " in ln]
        if rows and "customer" in rows[0][0].lower():
            got = [(r[0], D(r[1])) for r in rows[1:]]
            good = got == [(n, a) for n, a in s["top5"]]
            print(f"  slide {x['n']} top five: {got}" + ("" if good else "  <-- FAIL"))
            ok &= good
    # memo customer balances "X (owes N)"
    ct = customer_totals(ctx)
    for name, amt in re.findall(r"([A-Z][\w&'. ]+?) \(owes ([\d,]+\.\d{2})", memo):
        good = ct.get(name.strip()) == D(amt)
        print(f"  memo '{name.strip()} owes {amt}' vs {ct.get(name.strip())}" + ("" if good else "  <-- FAIL"))
        ok &= good
    # stray money scan
    known = {}
    for k, v in ctx["open"].items():
        known.setdefault(v["open"], f"open amount {k}")
    for n, a in ct.items():
        known.setdefault(a, f"customer total {n}")
    for b in BANDS:
        known.setdefault(s["bands"][b][1], f"band {b}")
    known.setdefault(s["total"], "grand total")
    known.setdefault(s["overdue"], "overdue total")
    known.setdefault(s["disputed"][1], "disputed total")
    for r in read_csv(CUSTOMERS):
        known.setdefault(D(r["credit_limit"]), f"credit limit {r['name']}")
    for r in read_csv(PAYMENTS):
        known.setdefault(D(r["amount"]), f"payment {r['payment_id']}")
    policy_nums = {D(x) for x in re.findall(r"\*\*([\d,]+)\*\*", POLICY.read_text(encoding="utf-8"))}
    for p in policy_nums:
        known.setdefault(p, "policy threshold")
    base = list(known.items())
    print("  Money-like numbers in memo and slides:")
    for src, text in [("memo", memo)] + [(f"slide {x['n']}", x["text"]) for x in slides]:
        for m in MONEY_RE.finditer(text):
            v = D(m.group(0))
            why = known.get(v)
            if not why:
                for i, (a, wa) in enumerate(base):
                    for b, wb_ in base[i:]:
                        if a + b == v:
                            why = f"sum: {wa} + {wb_}"
                        elif a - b == v or b - a == v:
                            why = f"difference: {wa} - {wb_}" if a > b else f"difference: {wb_} - {wa}"
                        if why:
                            break
                    if why:
                        break
            if why:
                print(f"    {src}: {m.group(0):>10}  = {why}")
            else:
                ctxt = text[max(0, m.start() - 50): m.end() + 30].replace("\n", " ")
                print(f"    WARN {src}: {m.group(0)} unexplained: ...{ctxt}...")
                warn = True
    print("PASS" if ok else "FAIL", "- sheet, memo and slides agree with the independent figures")
    return ok if not ok else ("WARN" if warn else True)


def policy_sections():
    """Map '5.1' -> its text, including any bullet list or table that follows it."""
    secs, cur = {}, None
    for line in POLICY.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(\d+\.\d+) (.*)", line)
        if m:
            cur = m.group(1)
            secs[cur] = m.group(2)
        elif line.startswith("#"):
            cur = None
        elif cur and line.startswith(("- ", "|")):
            secs[cur] += "\n" + line
    return secs


SECTION_RE = re.compile(r"(?<![\d,.])(\d{1,2}\.\d)(?![\d.])")


def check_policy(ctx):
    """G. Print every policy reference in the memo next to the policy text; check stated days and dates."""
    memo = memo_text(ctx["doc"])
    secs = policy_sections()
    ok = True
    sentences = re.split(r"(?<=[.:])\s+(?=[A-Z])|\n", memo)
    refs_seen = set()
    print("  --- Policy references (memo sentence | policy text) ---")
    for sent in sentences:
        refs = SECTION_RE.findall(sent)
        if not refs:
            continue
        print(f"  MEMO: {sent.strip()}")
        for r in dict.fromkeys(refs):
            refs_seen.add(r)
            print(f"    [{r}] {secs.get(r, 'NOT IN POLICY')}".replace("\n", "\n         "))
    unknown = refs_seen - set(secs)
    if unknown:
        print(f"  FAIL memo cites sections not in the policy: {sorted(unknown)}")
        ok = False
    print(f"  Sections cited: {sorted(refs_seen)}")
    # credit-limit claim: nobody over limit, closest customer
    limits = {r["name"]: D(r["credit_limit"]) for r in read_csv(CUSTOMERS)}
    ct = customer_totals(ctx)
    over = [(n, a, limits[n]) for n, a in ct.items() if a > limits[n]]
    closest = max(ct.items(), key=lambda kv: kv[1] / limits[kv[0]])
    print(f"  Customers over their customers.csv limit: {over or 'none'}; closest: {closest[0]} "
          f"{closest[1]} of {limits[closest[0]]} ({closest[1] / limits[closest[0]] * 100:.1f}%)")
    if over:
        ok &= "No customer is over" not in memo
    if "closest is The Lantern Room" in memo:
        ok &= closest[0] == "The Lantern Room"
    # days and dates stated in memo and slides
    print("  --- Days and dates stated ---")
    texts = [("memo", memo)] + [(f"slide {x['n']}", x["text"]) for x in slide_texts(ctx["prs"])]
    for src, text in texts:
        for sent in re.split(r"(?<=[.;:])\s+|\n|•", text):
            invs = re.findall(r"INV-\d{4}", sent)
            for m in re.finditer(r"(\d+) days", sent):
                if re.search(r"(over|more than|past|after)\s*$", sent[:m.start()]):
                    continue  # a policy threshold, not an invoice's age
                before = re.findall(r"INV-\d{4}", sent[:m.start()])
                inv = before[-1] if before else (invs[0] if invs else None)
                if not inv or inv not in ctx["ledger"]:
                    continue
                exp = ctx["ledger"][inv]["days"]
                good = int(m.group(1)) == exp
                print(f"    {src}: {inv} '{m.group(0)}' vs due {ctx['ledger'][inv]['due_date']} -> {exp} days"
                      + ("" if good else "  <-- FAIL"))
                ok &= good
        # dates: tie each to the last invoice named before it in the same paragraph or bullet
        for para in re.split(r"\n|•", text):
            for m in re.finditer(r"(Mon|Tue|Wed|Thu|Fri|Sat|Sun)\w* (\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)", para):
                before = re.findall(r"INV-\d{4}", para[:m.start()])
                stated = date(2026, MONTHS[m.group(3).lower()], int(m.group(2)))
                if stated == AS_OF:
                    continue  # the report date itself
                if not before:
                    print(f"    WARN {src}: date '{m.group(0)}' not tied to an invoice")
                    continue
                # A date may be a policy milestone for any invoice named before it in the same
                # paragraph: the 45-day final notice (5.1) or the first day "more than 60 days"
                # overdue (4.1), i.e. due + 61.
                good, shown = False, None
                for inv in reversed(before):
                    due = date.fromisoformat(ctx["ledger"][inv]["due_date"])
                    for label, n in (("45 days (final notice, 5.1)", 45), ("61 days (more than 60, 4.1)", 61)):
                        d = due + timedelta(days=n)
                        if stated == d and stated.strftime("%a") == m.group(1)[:3]:
                            good, shown = True, (inv, due, label, d)
                            break
                    if good:
                        break
                if not shown:
                    inv = before[-1]; due = date.fromisoformat(ctx["ledger"][inv]["due_date"])
                    shown = (inv, due, "45 days", due + timedelta(days=45))
                inv, due, label, d = shown
                print(f"    {src}: {inv} '{m.group(0)}' = {stated} {stated.strftime('%a')}; due {due} + {label} = "
                      f"{d} {d.strftime('%a')}" + ("" if good else "  <-- FAIL"))
                ok &= good
    print("PASS" if ok else "FAIL", "- cited sections exist, limit claim and stated days/dates are right "
          "(policy wording above is for a person to judge)")
    return ok


def check_footers(ctx):
    """H. Slides 2-5 have a footer naming the source file and the date."""
    ok = True
    for i, sl in enumerate(ctx["prs"].slides, 1):
        if i < 2:
            continue
        hits = [sh.text_frame.text for sh in sl.shapes if sh.has_text_frame
                and re.search(r"\w+\.(csv|xlsx)", sh.text_frame.text)
                and re.search(r"2 November 2026|2026-11-02|2 Nov 2026", sh.text_frame.text)]
        print(f"  slide {i}: {hits[0] if hits else 'NO FOOTER'}")
        ok &= bool(hits)
    print("PASS" if ok else "FAIL", "- slides 2-5 name the source file and the date")
    return ok


def check_git(ctx):
    """I. Only step-02 changes; copperleaf unchanged."""
    import subprocess
    st = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=all"],
                        capture_output=True, text=True).stdout.splitlines()
    allowed = ("step-01-first-whole-job/", "step-02-three-deliverables/")
    outside = [l for l in st if not l[3:].startswith(allowed) or l.rstrip().endswith("README.md")]
    cl = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", "copperleaf"],
                        capture_output=True, text=True).stdout.strip()
    print(f"  changed paths: {len(st)}; outside step-01/02 or README: {outside or 'none'}; copperleaf changes: {cl or 'none'}")
    for l in st:
        print(f"    {l}")
    ok = not outside and not cl
    print("PASS" if ok else "FAIL", "- only step-01/step-02 changed, no README.md; copperleaf untouched")
    return ok


CHECKS = [
    ("Ledger inputs", check_ledger_inputs),
    ("A. Independent figures", report_independent),
    ("B. Compare with figures.csv", check_compare_figures),
    ("C1. Grand total", check_grand_total),
    ("C2. Three ages", check_three_ages),
    ("C3. Paid invoices not open", check_paid_not_open),
    ("C4. Disputed on its own", check_disputed),
    ("D. Files open", load_deliverables),
    ("E. Spreadsheet formulas and Invoices sheet", check_xlsx),
    ("F. All three agree", check_agree),
    ("G. Policy references, days and dates", check_policy),
    ("H. Slide footers", check_footers),
    ("I. Git status", check_git),
]


def main():
    ledger, applied, problems = build_ledger()
    op = open_invoices(ledger)
    fig_rows, fig_cols = load_figures()
    ctx = {"ledger": ledger, "applied": applied, "problems": problems, "open": op,
           "summary": summarise(op), "fig_rows": fig_rows, "fig_cols": fig_cols}
    results = []
    for title, fn in CHECKS:
        print(f"\n=== {title} ===")
        try:
            results.append((title, fn(ctx)))
            if results[-1][1] is None:
                results[-1] = (title, False)
        except Exception as e:  # a crashing check is a failing check
            print(f"FAIL - error: {e!r}")
            results.append((title, False))
    print("\n=== Summary ===")
    for title, ok in results:
        print(f"  {'WARN' if ok == 'WARN' else ('PASS' if ok else 'FAIL')}  {title}")
    failed = [t for t, ok in results if not ok]
    print("ALL CHECKS PASSED" if not failed else f"{len(failed)} CHECK(S) FAILED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
