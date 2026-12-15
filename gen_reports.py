#!/usr/bin/env python3
"""
gen_reports.py — Render CHACT FOSSE 16-item audit HTML from per-night JSON records.

Usage:  python gen_reports.py
Reads every CHACT_*.json in records\ and writes one HTML per night to out\.
"""
import json, os, glob, datetime, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
REC_DIR = os.path.join(HERE, "records")
OUT_DIR = os.path.join(HERE, "out")
os.makedirs(OUT_DIR, exist_ok=True)

MONFULL = {1:"January",2:"February",3:"March",4:"April",5:"May",6:"June",
           7:"July",8:"August",9:"September",10:"October",11:"November",12:"December"}
MONABBR = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
           7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
DOW = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

ITEM_NAMES = {
    1:  "Cash Deposit Slip",
    2:  "Daily Closing Report Summary",
    3:  "Meeting Room Revenue",
    4:  "Credit Card Activity Report",
    5:  "Final Shift Audit Report",
    6:  "Authorization Status / Exception",
    7:  "Q45 / Advance Deposit Report",
    8:  "Revenue Report",
    9:  "Guest Tax Exempt Report",
    10: "Room Transfer Report",
    11: "Condensed Rooms / Room Status",
    12: "Registered Guest Ledger",
    13: "Daily Cash Log",
    14: "Chargeback Report",
    15: "A/R Aging Detail",
    16: "CLC Folios & Settlement",
}

LOG_QUOTES = {
    1:  "Scan cash deposit slip behind this page if cash/check taken and scan separate check deposit slip pasted on copy of check. Email all controllers on the day check deposited, to confirm credit in bank.",
    2:  'Attach "Daily Closing Report Summary" report. The cash and checks should equal the total deposit amount on the deposit log. Payment postings will show in parentheses if refund was given. Must include copy of check.',
    3:  '"Daily Closing" report — Meeting Room — attach payment posted folio with charge, attach meeting room contract.',
    4:  'Attach "Credit Card Activity" report. Should balance with the Daily Closing Report and Shift Audit report.',
    5:  'Attach "Final Shift Audit Report." Ensure that there are no fraudulent refunds. Must attach adjustment form, folio and approval for any refunds.',
    6:  'Attach "Authorization Status/Exception" report. Under authorization codes, check for manual authorization or authorization denied. These require a paid folio showing charges and payment. If the card remains declined, the folio will be blank. "Under Swiped" — make sure that all cards are swiped. If not, it is a violation.',
    7:  "Attach Q45/Advance Deposit report.",
    8:  'Attach "Revenue Report" — highlight out of order rooms, comp rooms, day use, GNS, and cancellation. Attach NIM approval for OOO and comp rooms. Attach paid day use and GNS folios.',
    9:  '"Guest Tax Exempt Report" — must attach tax exempt form for the guest. You can only remove "Sales Tax" for guests qualified for tax exemptions and all other taxes must remain on the folio. After 30 consecutive days of stay they are exempt from "Sales Tax" and "City/Occupancy Tax." After 90 consecutive days of stay they are exempt from "Sales, City/Occupancy/$5 Tax." Prepaid OTAs are all tax exempt per OTA contract. Booking.com is NEVER ever tax exempt.',
    10: '"Room Transfer" report. Provide a reason for all room moves.',
    11: "Condensed Rooms report.",
    12: 'Registered Guest Ledger by name report. Balance always should be below $500. Any balance over $500, provide folio showing payment posted. Check for any guest in HSE (house accounts). If it has an open balance noted in the Outstanding $ column, GM is to collect payment or provide NIM\'s approval to move balance to HSE account. Close all 0 balance HSE accounts.',
    13: "Daily Cash Log: make sure all shifts are filled out and no blank spaces. Only for properties that take/have cash (not required if cashless).",
    14: "Chargeback report — if there is a chargeback, then you must provide everything you are sending to the credit card company in the e-audit pack. Must submit a chargeback report for AMEX, Visa, MC, Discover daily in the e-audit pack.",
    15: "Aging Detail AR report. Explain below in notes section any amounts over 60 days and what has been done to collect balance.",
    16: "Attach CLC folios and CLC settlement statement for the date.",
}

SOP_QUOTES = {
    1:  "Cash deposit slip scanned behind deposit log page; controllers emailed on day of check deposit.",
    2:  "DCR Summary reviewed; cash + checks reconcile to deposit log total.",
    3:  "Meeting room revenue: paid folio with charge and meeting room contract attached if revenue posted.",
    4:  "Credit Card Activity report balances with DCR and Shift Audit report.",
    5:  "Final Shift Audit reviewed; no fraudulent refunds; adjustment form, folio, and approval attached for any refunds.",
    6:  "Authorization Status/Exception reviewed; manual auth or denied cards require paid folio; all cards must show as swiped.",
    7:  "Q45/Advance Deposit report attached.",
    8:  "Revenue Report attached; OOO, comp, day use, GNS, and cancellation highlighted; NIM approval for OOO/comps.",
    9:  "Tax exempt forms attached for all exempted guests; OTA contracts honored; Booking.com never exempt; 30/90-day extended stay rules applied.",
    10: "Room Transfer report attached with reason for each move.",
    11: "Condensed Rooms or Room Status report attached.",
    12: "Guest Ledger balances below $500; over $500 requires paid folio; HSE accounts checked; 0-balance HSE accounts closed.",
    13: "Daily Cash Log — all shifts filled out, no blank spaces. Not required if cashless.",
    14: "Chargeback screenshots submitted for AMEX, Visa, MC, Discover daily in e-audit pack.",
    15: "A/R Aging — amounts over 60 days explained with collection efforts documented.",
    16: "CLC folios and settlement statement attached for the date.",
}

CSS = """
*{box-sizing:border-box}
body{margin:0;background:#eef1f4;font-family:'Segoe UI',Arial,Helvetica,sans-serif;color:#1c2530;}
.wrap{max-width:900px;margin:0 auto;background:#fff;}
.hdr{background:#1a1a2e;color:#fff;padding:26px 34px;}
.hdr .brand{font-size:12px;letter-spacing:3px;text-transform:uppercase;color:#9fb6d6;margin-bottom:6px;}
.hdr h1{margin:0;font-size:24px;font-weight:600;}
.hdr .sub{margin-top:6px;font-size:14px;color:#cdd9ea;}
.meta{display:table;width:100%;border-collapse:collapse;}
.meta .cell{display:table-cell;padding:14px 34px;font-size:13px;border-bottom:1px solid #e3e8ee;background:#f7f9fb;}
.meta .cell b{display:block;color:#5a6b80;font-size:11px;text-transform:uppercase;letter-spacing:1px;margin-bottom:3px;font-weight:600;}
.score{padding:20px 34px;border-bottom:3px solid #1a1a2e;}
.score table{width:100%;border-collapse:collapse;}
.score .pct{font-size:38px;font-weight:700;line-height:1;}
.score .lbl{font-size:13px;color:#5a6b80;}
.bar{height:14px;background:#e3e8ee;border-radius:7px;overflow:hidden;margin-top:8px;}
.bar > div{height:100%;border-radius:7px;}
.note{margin:0 34px 0;padding:11px 14px;background:#eef4fb;border-left:4px solid #2E5C8A;font-size:12.5px;line-height:1.6;color:#1c3a5c;}
.note.ok{background:#e7f6ec;border-left-color:#1c7a3e;color:#14532b;}
.gm-notice{margin:12px 34px 0;padding:12px 14px;background:#fdeaea;border:2px solid #b3261e;border-radius:6px;font-weight:700;color:#b3261e;font-size:13px;}
.items{padding:8px 34px 24px;}
.item{border:1px solid #e3e8ee;border-radius:8px;margin-top:14px;overflow:hidden;}
.item .top{display:table;width:100%;}
.item .num{display:table-cell;width:46px;background:#1a1a2e;color:#fff;text-align:center;vertical-align:middle;font-weight:700;font-size:15px;}
.item .ttl{display:table-cell;padding:11px 14px;vertical-align:middle;font-weight:600;font-size:14px;}
.item .badge{display:table-cell;width:140px;text-align:center;vertical-align:middle;font-size:11px;font-weight:700;letter-spacing:.5px;}
.ok{background:#e7f6ec;color:#1c7a3e;}
.bad{background:#fdeaea;color:#b3261e;}
.na{background:#f0f2f5;color:#5a6b80;}
.item .body{padding:12px 16px;font-size:13px;line-height:1.65;border-top:1px solid #eef1f4;}
.logreq{display:block;font-style:italic;color:#5a6b80;font-size:11.5px;border-left:3px solid #c8d2df;padding:4px 10px;margin:0 0 6px;background:#f7f9fb;}
.logreq b{font-style:normal;color:#1a1a2e;}
.mgmt{margin-top:12px;padding:12px 14px;background:#fff8f8;border:1px dashed #e0a0a0;border-radius:6px;font-size:12.5px;line-height:1.7;}
.mgmt b{color:#5a6b80;}
.blank{display:inline-block;border-bottom:1px solid #99a6b6;min-width:280px;height:16px;margin-left:6px;}
.ftr{padding:16px 34px 28px;font-size:11px;color:#8492a3;border-top:1px solid #e3e8ee;}
"""


def bar_color(pct):
    if pct >= 90: return "#1c7a3e"
    if pct >= 80: return "#c8a020"
    if pct >= 70: return "#e65100"
    return "#b3261e"


def badge_class(status):
    if status == "COMPLIANT": return "ok"
    if status in ("NON-COMPLIANT", "MISSING"): return "bad"
    return "na"


def item_html(n, status, note):
    bc = badge_class(status)
    lq = LOG_QUOTES.get(n, "")
    sq = SOP_QUOTES.get(n, "")
    req_html = ""
    if lq:
        req_html += f'<div class="logreq"><b>Deposit log requires:</b> {lq}</div>'
    if sq:
        req_html += f'<div class="logreq"><b>SOP states:</b> {sq}</div>'
    mgmt = ""
    if status in ("NON-COMPLIANT", "MISSING"):
        mgmt = ('<div class="mgmt"><b>Management Response:</b><br>'
                '<b>Corrective Action:</b><span class="blank"></span><br>'
                '<b>GM Signature:</b><span class="blank"></span> '
                '<b>Date:</b><span class="blank"></span></div>')
    return (f'<div class="item"><div class="top">'
            f'<div class="num">{n}</div>'
            f'<div class="ttl">{ITEM_NAMES[n]}</div>'
            f'<div class="badge {bc}">{status}</div></div>'
            f'<div class="body">{req_html}{note}{mgmt}</div></div>')


def render(rec):
    d = datetime.date.fromisoformat(rec["business_date"])
    dow = DOW[d.weekday()]
    fdate = f"{MONFULL[d.month]} {d.day}, {d.year}"
    prop = rec.get("property_name", rec["property"].split(" - ", 1)[-1] if " - " in rec["property"] else rec["property"])

    if "scoring" in rec:
        sc = rec["scoring"]
        comp = sc["compliant"]
        denom = sc["denominator"]
        pct = sc["percent"]
        viol = sc["non_compliant"]
    else:
        comp = rec["score_compliant"]
        denom = rec["denominator"]
        pct = rec["score_pct"]
        viol = denom - comp
    col = bar_color(pct)

    rows_raw = rec.get("rows", rec.get("items", {}))
    if isinstance(rows_raw, list):
        rows = {str(r["row"]): r for r in rows_raw}
    else:
        rows = rows_raw
    items_parts = []
    for n in range(1, 17):
        row = rows.get(str(n), {})
        st = row.get("status", "N/A")
        nt = row.get("note", "")
        items_parts.append(item_html(n, st, nt))
    items_html = "\n".join(items_parts)

    viol_items = []
    for n in range(1, 17):
        row = rows.get(str(n), {})
        if row.get("status") in ("NON-COMPLIANT", "MISSING"):
            viol_items.append(n)

    if viol == 0:
        summary = f"All {comp} applicable items compliant. No violations."
        note_cls = "note ok"
    else:
        vnames = ", ".join(f"Item {n} ({ITEM_NAMES[n]})" for n in viol_items)
        summary = f"{viol} violation(s): {vnames}."
        note_cls = "note"

    fn = rec.get("source_pack", rec.get("pack_file", ""))
    npages = rec.get("pack_pages", "")

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Marriott FOSSE Audit &mdash; {prop} &mdash; {fdate}</title>
<style>{CSS}</style></head>
<body><div class="wrap">

<div class="hdr">
  <div class="brand">Marriott FOSSE &middot; Daily ePack Compliance Audit</div>
  <h1>{prop}</h1>
  <div class="sub">Horizon Hospitality Management Inc. | Audit Date: {dow}, {fdate}</div>
</div>

<div class="meta">
  <div class="cell"><b>System</b>Marriott FOSSE (16-item deposit log)</div>
  <div class="cell"><b>Cashless Property</b>YES &mdash; Items 1 &amp; 13 N/A</div>
  <div class="cell"><b>E-Pack File</b>{fn} {("&middot; " + str(npages) + " pp") if npages else ""}</div>
</div>

<div class="score">
  <table><tr>
    <td><div class="pct" style="color:{col}">{comp} / {denom}</div><div class="lbl">Compliance / Compliance Possibility</div>
      <div class="bar"><div style="width:{pct}%;background:{col}"></div></div></td>
    <td style="text-align:right;vertical-align:top">
      <div class="lbl" style="font-size:15px;margin-top:8px">{viol} item(s) non-compliant</div></td>
  </tr></table>
</div>

<div class="{note_cls}">{summary}</div>

<div class="items">
{items_html}
</div>

<div class="ftr">{prop} | Marriott FOSSE Audit | {dow}, {fdate}</div>
</div></body></html>"""


if __name__ == "__main__":
    recs = sorted(glob.glob(os.path.join(REC_DIR, "CHACT_*.json")))
    if not recs:
        print("No records found in", REC_DIR)
        sys.exit(1)
    for rp in recs:
        rec = json.load(open(rp, encoding="utf-8"))
        html = render(rec)
        d = datetime.date.fromisoformat(rec["business_date"])
        outname = f"TP_Calhoun_FOSSE_Audit_{MONABBR[d.month]}{d.day}_{d.year}.html"
        outpath = os.path.join(OUT_DIR, outname)
        with open(outpath, "w", encoding="utf-8") as f:
            f.write(html)
        sc = rec.get('scoring', {})
        c = sc.get('compliant', rec.get('score_compliant', '?'))
        dn = sc.get('denominator', rec.get('denominator', '?'))
        print(f"  {outname}  ({c}/{dn})")
    print(f"\n{len(recs)} reports -> {OUT_DIR}")
