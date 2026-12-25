"""Update canonical URLs and sitemap: python3 tools/seo.py [https://example.ru/]."""
from pathlib import Path
from urllib.parse import urlsplit
from xml.sax.saxutils import escape
import json
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "seo.json"
config = json.loads(CONFIG.read_text())
old = config["base_url"]
base = sys.argv[1].rstrip("/") + "/" if len(sys.argv) > 1 else old
parts = urlsplit(base)
if parts.scheme != "https" or not parts.netloc or parts.query or parts.fragment or parts.username:
    raise SystemExit("Укажите полный HTTPS-адрес сайта без параметров и фрагмента")
for name in ("index.html", "ddu.html"):
    path = ROOT / name
    data = path.read_bytes()
    path.write_bytes(data.replace(old.encode(), base.encode()))
config["base_url"] = base
CONFIG.write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n")
urls = [base, base + "ddu.html"]
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{escape(url)}</loc></url>\n" for url in urls)
    + "</urlset>\n"
)
(ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: " + base + "sitemap.xml\n")
