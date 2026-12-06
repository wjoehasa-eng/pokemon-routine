"""v11.5 화면 캡처 — 사용자에게 보여 줄 깔끔한 상태(390×844)."""
import asyncio, os
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file://" + os.path.join(ROOT, "index.html")
OUT = "/workspace/downloads/pokemon-routine"


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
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
        await pg.wait_for_timeout(2000)

        await pg.evaluate("""() => {
            const p = appData.profiles[0];
            p.partnerId = 'tyranno'; p.growthLevel = 7; p.exp = 40; p.berries = 5;
            p.levelAt = nextStamp(); p.stateAt = nextStamp();
            p.quests.forEach((q, i) => { q.completed = i < 2; q.at = nextStamp(); });
            q0Done = true;
            const q = appData.profiles[1];
            q.quests.forEach((x, i) => { x.completed = i < 2; x.at = nextStamp(); });
            appData.synergyDate = '';
            setSyncBadge('ok');
            renderBothProfiles();
        }""")
        await pg.wait_for_timeout(1200)
        await pg.evaluate("() => { try { document.querySelectorAll('.modal-overlay.active').forEach(m => m.classList.remove('active')); } catch (e) {} }")
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(OUT, "after-simple.png"))

        # OFF 상태 비교용
        await pg.click("#settings-btn")
        await pg.wait_for_timeout(500)
        await pg.click("#sync-modal .switch")
        await pg.wait_for_timeout(600)
        await pg.click("#sync-modal .modal-box > button.btn-confirm")
        await pg.wait_for_timeout(500)
        await pg.evaluate("() => { document.querySelectorAll('.modal-overlay.active').forEach(m => m.classList.remove('active')); }")
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(OUT, "after-simple-off.png"))

        # 설정 화면
        await pg.click("#settings-btn")
        await pg.wait_for_timeout(600)
        await pg.screenshot(path=os.path.join(OUT, "after-simple-settings.png"))

        print("ERRORS:", errs)
        await b.close()


asyncio.run(main())
