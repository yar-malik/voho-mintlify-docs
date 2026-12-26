#!/usr/bin/env python3
"""Write sitemap.xml and robots.txt into the static docs export.

The Mintlify export has neither, and every page links to /sitemap.xml, so
search engines got a 404. deploy.sh runs this on the VM after copying the
export:  python3 seo-files.py /var/www/docs.voho.ai https://docs.voho.ai

Pages marked noindex (pricing, moved-page stubs) are left out, and so is
/index (a copy of the home page).
"""
import os
import sys

root, base = sys.argv[1], sys.argv[2].rstrip("/")
urls = []
for d, dirs, files in os.walk(root):
    dirs[:] = sorted(x for x in dirs if not x.startswith(("_", ".")))
    if "index.html" not in files:
        continue
    rel = os.path.relpath(d, root).replace(os.sep, "/")
    if rel == "index":
        continue
    with open(os.path.join(d, "index.html"), encoding="utf-8", errors="ignore") as f:
        head = f.read(200_000)
    if 'name="robots" content="noindex' in head:
        continue
    urls.append(base + "/" if rel == "." else f"{base}/{rel}")

urls.sort(key=lambda u: (u != base + "/", u))
with open(os.path.join(root, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    f.writelines(f"  <url><loc>{u}</loc></url>\n" for u in urls)
    f.write("</urlset>\n")
with open(os.path.join(root, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n")
print(f"sitemap.xml: {len(urls)} pages")
