"""v11.5.1 사용자 보고용 화면 — 390×844 체크리스트 위/아래."""
import asyncio, os
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file://" + os.path.join(ROOT, "index.html")
OUT = "/workspace/downloads/pokemon-routine"


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                  has_touch=True, is_mobile=True)
        pg = await ctx.new_page()
        async def block(route):
            await route.abort()
        for pat in ("**/script.google.com/**", "**/firebaseio.com/**", "**/firebasedatabase.app/**",
                    "**/googleapis.com/**", "**/gstatic.com/**"):
            await pg.route(pat, block)
        await pg.goto(URL, wait_until="load", timeout=60000)
        await pg.wait_for_timeout(1600)
        await pg.evaluate("""() => {
          try {
            const p = appData.profiles[0];
            p.quests.forEach((q, i) => { q.completed = i < 2; q.at = nextStamp(); });
            document.querySelectorAll('.modal-overlay.active').forEach(m => m.classList.remove('active'));
            renderBothProfiles();
          } catch (e) {}
        }""")
        await pg.wait_for_timeout(1000)
        await pg.screenshot(path=os.path.join(OUT, "v1151-mobile-top.png"))

        # 스크롤 후 (마지막 미션까지)
        await pg.evaluate("""() => { const ql = document.querySelector('.profile-col.active-col .quest-list'); ql.scrollTop = ql.scrollHeight; }""")
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=os.path.join(OUT, "v1151-mobile-scrolled.png"))
        # 가운데 상태도
        await pg.evaluate("""() => { const ql = document.querySelector('.profile-col.active-col .quest-list'); ql.scrollTop = Math.round((ql.scrollHeight - ql.clientHeight) / 2); }""")
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(OUT, "v1151-mobile-middle.png"))
        print("saved to", OUT)
        await b.close()


asyncio.run(main())
