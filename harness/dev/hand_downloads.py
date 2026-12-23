"""Write bank/hand-downloads.html: the papers whose sites bar automated access, as links for a person to click.

Run from the repo root:  .venv/bin/python harness/dev/hand_downloads.py
Then save each file into the folder the page names, and run `ibee bank fetch` and `ibee bank read`.
"""
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bank  # noqa: E402

rows = []
for p in bank.papers():
    for f, path in bank.paper_files(p):
        if p.get("manual") and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            rows.append(f'<li><a href="{html.escape(f["url"])}" target="_blank" rel="noreferrer">{html.escape(p["title"])}</a>'
                        f'<br><code>{html.escape(str(path.relative_to(bank.ROOT)))}</code></li>')
page = bank.BANK / "hand-downloads.html"
page.write_text("<!doctype html><meta charset=utf-8><title>Papers to download by hand</title>"
                "<style>body{font:16px/1.5 system-ui;max-width:46rem;margin:2rem auto;padding:0 1rem}li{margin:.7rem 0}</style>"
                f"<h1>{len(rows)} papers to download by hand</h1><p>Open each link, then save the PDF under the path below it, "
                f"inside the project folder. The folders already exist.</p><ol>{''.join(rows)}</ol>")
print(f"{len(rows)} files listed in {page}")
