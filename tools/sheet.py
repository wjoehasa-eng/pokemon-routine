#!/usr/bin/env python3
"""Render SVG contact sheet for visual QA."""
import sys, os, asyncio
from playwright.async_api import async_playwright

files = sys.argv[1:-1]
out = sys.argv[-1]
imgs = "".join(
    f'<figure><img src="file://{os.path.abspath(f)}"><figcaption>{os.path.basename(f)}</figcaption></figure>'
    for f in files
)
html = f"""<html><body style="margin:0;background:#f4f5f8;font:12px sans-serif">
<div style="display:flex;flex-wrap:wrap;gap:4px;padding:8px">{imgs}</div>
<style>figure{{margin:0;background:#fff;padding:6px;border-radius:8px;box-shadow:0 1px 4px #0002}}
img{{width:340px;height:340px;object-fit:contain;display:block}}</style>
</body></html>"""
open("/tmp/sheet.html", "w").write(html)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1450, "height": 900}, device_scale_factor=2)
        await pg.goto("file:///tmp/sheet.html")
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=out, full_page=True)
        await b.close()


asyncio.run(main())
print(out)
