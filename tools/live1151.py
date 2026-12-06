"""v11.5.1 라이브(실주소) 검증 — 390×844에서 체크리스트 스크롤·마지막 미션 클릭."""
import asyncio, json
from playwright.async_api import async_playwright

URL = "https://wjoehasa-eng.github.io/pokemon-routine/"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True,
                                  device_scale_factor=2)
        pg = await ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append("CONSOLE " + m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        resp = await pg.goto(URL, wait_until="load", timeout=90000)
        print("HTTP:", resp.status if resp else None, "| url:", pg.url)
        await pg.wait_for_timeout(4000)
        await pg.evaluate("() => { try { document.querySelectorAll('.modal-overlay.active').forEach(m => m.classList.remove('active')); } catch (e) {} }")
        await pg.wait_for_timeout(800)

        info = await pg.evaluate("""() => {
          const col = document.querySelector('.profile-col.active-col') || document.querySelector('.profile-col');
          const ql = col.querySelector('.quest-list');
          const cards = [...ql.querySelectorAll('.quest-card')];
          return {version: (document.getElementById('app-version-chip')||{}).textContent,
                  build: (document.getElementById('app-version-label')||{}).textContent,
                  list: {clientH: ql.clientHeight, scrollH: ql.scrollHeight, top: Math.round(ql.getBoundingClientRect().top),
                         bottom: Math.round(ql.getBoundingClientRect().bottom)},
                  col: {ch: col.clientHeight, sh: col.scrollHeight},
                  cardCount: cards.length,
                  lastText: cards.length ? cards[cards.length-1].innerText.replace(/\\n/g,' ') : null,
                  lastVisible: cards.length ? cards[cards.length-1].getBoundingClientRect().bottom <= window.innerHeight : null,
                  overflowX: document.documentElement.scrollWidth - window.innerWidth,
                  sw: !!navigator.serviceWorker && navigator.serviceWorker.controller ? 'controlled' : 'none'};
        }""")
        print("START:", json.dumps(info, ensure_ascii=False))

        box = await pg.evaluate("""() => { const ql = document.querySelector('.profile-col.active-col .quest-list');
            const r = ql.getBoundingClientRect();
            return {x: r.left + r.width/2, yTop: r.top + 10, yBottom: Math.min(r.bottom, window.innerHeight) - 15}; }""")
        cdp = await ctx.new_cdp_session(pg)
        for _ in range(3):
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": box["x"], "y": box["yBottom"]}]})
            for i in range(1, 11):
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": box["x"], "y": box["yBottom"] - i * 14}]})
                await pg.wait_for_timeout(16)
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            await pg.wait_for_timeout(500)

        after = await pg.evaluate("""() => {
          const ql = document.querySelector('.profile-col.active-col .quest-list');
          const cards = [...ql.querySelectorAll('.quest-card')];
          const last = cards[cards.length-1].getBoundingClientRect();
          return {scrollTop: Math.round(ql.scrollTop), lastTop: Math.round(last.top), lastBottom: Math.round(last.bottom),
                  lastVisible: last.top >= 0 && last.bottom <= window.innerHeight,
                  progress: (document.getElementById('progress-0')||{}).textContent};
        }""")
        print("AFTER DRAG:", json.dumps(after, ensure_ascii=False))
        await pg.screenshot(path="/workspace/downloads/pokemon-routine/v1151-live-mobile-bottom.png")

        # 마지막 미션 클릭
        await pg.click(".profile-col.active-col .quest-list .quest-card:last-child", timeout=8000)
        await pg.wait_for_timeout(900)
        clicked = await pg.evaluate("""() => { const ql = document.querySelector('.profile-col.active-col .quest-list');
            const c = ql.querySelector('.quest-card:last-child');
            return {completed: c.classList.contains('completed'), progress: (document.getElementById('progress-0')||{}).textContent}; }""")
        print("AFTER CLICK:", clicked)

        print("ERRORS:", errs)
        await b.close()


asyncio.run(main())
