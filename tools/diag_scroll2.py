"""v11.5.1 진단2 — 컬럼 내부 높이 분배 측정."""
import asyncio, os, json
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file://" + os.path.join(ROOT, "index.html")


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        pg = await ctx.new_page()
        async def block(route):
            await route.abort()
        for pat in ("**/script.google.com/**", "**/firebaseio.com/**", "**/firebasedatabase.app/**",
                    "**/googleapis.com/**", "**/gstatic.com/**"):
            await pg.route(pat, block)
        await pg.goto(URL, wait_until="load", timeout=60000)
        await pg.wait_for_timeout(1500)
        out = await pg.evaluate("""() => {
          const col = document.querySelector('.profile-col.active-col') || document.querySelector('.profile-col');
          const rows = [];
          const walk = (el, depth) => {
            const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
            rows.push({d: depth, tag: el.tagName, cls: (el.className||'').toString().slice(0,40),
                       id: el.id, top: Math.round(r.top), h: Math.round(r.height),
                       ch: el.clientHeight, sh: el.scrollHeight,
                       flex: cs.flex, minH: cs.minHeight, disp: cs.display, pos: cs.position, ov: cs.overflowY});
            if (depth < 3) [...el.children].forEach(c => { if (c.tagName !== 'SCRIPT' && c.tagName !== 'STYLE') walk(c, depth+1); });
          };
          walk(col, 0);
          return {col: {top: Math.round(col.getBoundingClientRect().top), h: col.clientHeight, sh: col.scrollHeight}, rows};
        }""")
        for r in out["rows"]:
            print("  " * r["d"] + f'{r["tag"]}.{r["cls"]}#{r["id"]} top={r["top"]} h={r["h"]} ch={r["ch"]} sh={r["sh"]} flex={r["flex"]} minH={r["minH"]} disp={r["disp"]} ov={r["ov"]}')
        print("COL:", out["col"])
        await b.close()


asyncio.run(main())
