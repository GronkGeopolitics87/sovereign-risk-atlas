"""run_all.py - builds every map and the tabbed site in one go, then opens it.
Put this file in the SAME folder as the other .py files and sovereign_debt_database.xlsx, open it in IDLE and press F5.
(Or in Terminal:  python3 run_all.py   or   python3 run_all.py /path/to/folder)"""
import runpy
import sys
import time
import webbrowser
from pathlib import Path

folder = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd())
if not (folder / "sovereign_debt_database.xlsx").exists():
    raise SystemExit("sovereign_debt_database.xlsx is not in " + str(folder) + ". Put it next to run_all.py.")
sys.path.insert(0, str(folder))
real_open = webbrowser.open
webbrowser.open = lambda *a, **k: True          # each script would open its own browser tab; we open the site once at the end
SCRIPTS = ["sovereign_debt_map.py", "ww2_extraction_map.py", "wars_map.py", "scorecard_map.py"]
for s in SCRIPTS:
    t = time.time()
    print("\n=== " + s, flush=True)
    sys.argv = [s, str(folder)]
    try:
        runpy.run_path(str(folder / s), run_name="__main__")
        print("    done in", round(time.time() - t), "s")
    except SystemExit as e:
        print("    stopped:", e)
    except Exception as e:
        print("    FAILED:", type(e).__name__, e)
webbrowser.open = real_open
from mapsite import build_site
idx = build_site(folder)
print("\nSite:", idx)
real_open(idx.as_uri())
