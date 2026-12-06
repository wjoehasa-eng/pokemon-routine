"""v11.5.1 진단 — 390×844에서 체크리스트 스크롤 가능 여부 측정."""
import asyncio, os, json
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file://" + os.path.join(ROOT, "index.html")


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, has_touch=True, is_mobile=True)
        pg = await ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))

        async def block(route):
            await route.abort()
        for pat in ("**/script.google.com/**", "**/firebaseio.com/**", "**/firebasedatabase.app/**",
                    "**/googleapis.com/**", "**/gstatic.com/**"):
            await pg.route(pat, block)

        await pg.goto(URL, wait_until="load", timeout=60000)
        await pg.wait_for_timeout(1500)

        info = await pg.evaluate("""() => {
          const out = {};
          const q = document.querySelector('.profile-col.active-col') || document.querySelector('.profile-col');
          const chain = [];
          let el = q;
          while (el && el !== document.documentElement) {
            const cs = getComputedStyle(el);
            chain.push({cls: el.className, h: el.clientHeight, sh: el.scrollHeight,
                        of: cs.overflow, ofy: cs.overflowY, minH: cs.minHeight, flex: cs.flex, pos: cs.position});
            el = el.parentElement;
          }
          out.chain = chain;
          const ql = document.querySelector('.profile-col.active-col .quest-list') || document.querySelector('.quest-list');
          if (ql) {
            const cs = getComputedStyle(ql);
            out.questList = {clientH: ql.clientHeight, scrollH: ql.scrollHeight, overflowY: cs.overflowY,
                             rect: ql.getBoundingClientRect().toJSON()};
            out.cards = [...ql.querySelectorAll('.quest-card')].map(c => {
              const r = c.getBoundingClientRect();
              return {t: c.innerText.replace(/\\n/g,' ').slice(0,24), top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height)};
            });
          }
          out.vv = {h: window.innerHeight, w: window.innerWidth};
          out.bodyScroll = {sh: document.body.scrollHeight, ch: document.body.clientHeight,
                            dsh: document.documentElement.scrollHeight, dch: document.documentElement.clientHeight};
          out.stage = (() => { const s = document.querySelector('.profile-col.active-col .stage'); if(!s) return null;
            const r = s.getBoundingClientRect(); return {top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height)}; })();
          return out;
        }""")
        print(json.dumps(info, ensure_ascii=False, indent=1))

        # 터치 드래그 시도 (quest-list 내부)
        box = await pg.evaluate("""() => {
          const ql = document.querySelector('.profile-col.active-col .quest-list') || document.querySelector('.quest-list');
          const r = ql.getBoundingClientRect();
          return {x: r.left + r.width/2, y: r.top + r.height/2, top: r.top, bottom: r.bottom};
        }""")
        print("quest-list box:", box)
        await pg.mouse.move(box["x"], min(box["y"], 700))
        await pg.mouse.wheel(0, 200)
        await pg.wait_for_timeout(400)
        after_wheel = await pg.evaluate("""() => {
          const ql = document.querySelector('.profile-col.active-col .quest-list') || document.querySelector('.quest-list');
          return {st: ql.scrollTop, winY: window.scrollY, bodyTop: document.body.scrollTop, docTop: document.documentElement.scrollTop}; }""")
        print("after wheel:", after_wheel)

        # 터치 드래그 (CDP)
        cdp = await ctx.new_cdp_session(pg)
        tp = {"x": box["x"], "y": box["bottom"] - 40}
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [tp]})
        for i in range(1, 11):
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": tp["x"], "y": tp["y"] - i*25}]})
            await pg.wait_for_timeout(20)
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        await pg.wait_for_timeout(500)
        after_touch = await pg.evaluate("""() => {
          const ql = document.querySelector('.profile-col.active-col .quest-list') || document.querySelector('.quest-list');
          return {st: ql.scrollTop, winY: window.scrollY, docTop: document.documentElement.scrollTop,
                  lastCardBottom: Math.round([...ql.querySelectorAll('.quest-card')].pop().getBoundingClientRect().bottom)}; }""")
        print("after touch drag:", after_touch)
        print("errors:", errs)
        await pg.screenshot(path=os.path.join(ROOT, "_shots", "diag-before.png"))
        await b.close()


asyncio.run(main())
