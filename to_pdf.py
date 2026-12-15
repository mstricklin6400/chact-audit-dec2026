"""HTML -> PDF via headless Chrome, then copy to Desktop property folder."""
import glob, os, subprocess, sys, shutil, datetime
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROF = r"C:\Users\Mindy\AppData\Local\Temp\chrome_pdf_prof_chact"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
DESKTOP_PROP = r"C:\Users\Mindy\Desktop\01 Properties\CHACT - TownePlace Suites Calhoun\Daily Audit Reports"

ok = 0
htmls = sorted(glob.glob(os.path.join(OUT, "*.html")))
if not htmls:
    print("No HTML files found in", OUT)
    sys.exit(1)

for h in htmls:
    base = os.path.splitext(os.path.basename(h))[0]
    pdf_local = os.path.join(OUT, base + ".pdf")
    cmd = [CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer",
           "--user-data-dir=" + PROF, "--print-to-pdf=" + pdf_local,
           "--print-to-pdf-no-header", "file:///" + h.replace("\\", "/")]
    try:
        subprocess.run(cmd, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        print("  TIMEOUT %s" % os.path.basename(h))
        continue
    if not (os.path.exists(pdf_local) and os.path.getsize(pdf_local) > 4096):
        print("  FAILED  %s" % os.path.basename(h))
        continue

    ok += 1
    print("  %-48s %6.1f KB" % (base + ".pdf", os.path.getsize(pdf_local) / 1024.0))

    # Parse date from filename: TP_Calhoun_FOSSE_Audit_MonDD_YYYY.html
    parts = base.split("_")
    try:
        mon_str = parts[-2][:3]
        day_str = parts[-2][3:]
        year_str = parts[-1]
        mon_map = {"Jan":1,"Feb":2,"Mar":3,"Apr":4,"May":5,"Jun":6,
                   "Jul":7,"Aug":8,"Sep":9,"Oct":10,"Nov":11,"Dec":12}
        m = mon_map[mon_str]
        d = datetime.date(int(year_str), m, int(day_str))
    except (IndexError, KeyError, ValueError):
        print("    (could not parse date for desktop filing)")
        continue

    year_folder = os.path.join(DESKTOP_PROP, str(d.year))
    month_folder = os.path.join(year_folder, f"{d.month:02d} - {datetime.date(d.year, d.month, 1).strftime('%B')}")
    os.makedirs(month_folder, exist_ok=True)

    dest_name = f"{d.year}-{d.month:02d}-{d.day:02d}_CHACT_Audit Report_TP CALHOUN.pdf"
    dest_path = os.path.join(month_folder, dest_name)
    shutil.copy2(pdf_local, dest_path)
    print("    -> %s" % dest_path)

print("\n%d of %d rendered" % (ok, len(htmls)))
