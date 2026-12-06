"""v11.5 라이브 확인 — GitHub Pages 실주소에서 200·버전·콘솔 0·합체 토글 동작."""
import asyncio, os, json
from playwright.async_api import async_playwright

URL = "https://wjoehasa-eng.github.io/pokemon-routine/"
OUT = "/workspace/work/_audit/pokemon-routine/browser"


async def main():
    r = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        resp = await pg.goto(URL, wait_until="load", timeout=60000)
        r["http"] = resp.status if resp else None
        await pg.wait_for_timeout(3000)
        r["version"] = await pg.evaluate("() => (typeof APP_VERSION !== 'undefined') ? APP_VERSION : '?'")
        r["sw"] = await pg.evaluate("""async () => {
            if (!('serviceWorker' in navigator)) return 'none';
            const reg = await navigator.serviceWorker.getRegistration();
            return reg ? 'registered' : 'not-yet';
        }""")
        r["banner_on"] = await pg.evaluate("() => getComputedStyle(document.getElementById('synergy-banner')).display")
        await pg.screenshot(path=os.path.join(OUT, "live-v115-main.png"))

        await pg.click("#settings-btn"); await pg.wait_for_timeout(600)
        r["settings"] = await pg.evaluate("() => document.getElementById('sync-modal').classList.contains('active')")
        await pg.click("#sync-modal .switch"); await pg.wait_for_timeout(800)
        await pg.click("#sync-modal .modal-box > button.btn-confirm"); await pg.wait_for_timeout(500)
        r["off_banner"] = await pg.evaluate("() => getComputedStyle(document.getElementById('synergy-banner')).display")
        await pg.reload(wait_until="load"); await pg.wait_for_timeout(2500)
        r["off_after_reload"] = await pg.evaluate("() => ({ banner: getComputedStyle(document.getElementById('synergy-banner')).display, enabled: appData.synergyEnabled })")
        await pg.screenshot(path=os.path.join(OUT, "live-v115-off.png"))

        await pg.click("#settings-btn"); await pg.wait_for_timeout(500)
        await pg.click("#sync-modal .switch"); await pg.wait_for_timeout(800)
        await pg.click("#sync-modal .modal-box > button.btn-confirm"); await pg.wait_for_timeout(500)
        r["on_again"] = await pg.evaluate("() => getComputedStyle(document.getElementById('synergy-banner')).display")

        await pg.click("#quest-list-0 .quest-card"); await pg.wait_for_timeout(900)
        r["quest"] = await pg.evaluate("() => ({ done: appData.profiles[0].quests.filter(q=>q.completed).length, exp: appData.profiles[0].exp })")
        await pg.click("#quest-list-0 .quest-card"); await pg.wait_for_timeout(800)

        # 가로 넘침
        r["overflow"] = await pg.evaluate("() => ({ vw: innerWidth, docOver: document.documentElement.scrollWidth - innerWidth })")
        r["errors"] = errs
        await b.close()
    print(json.dumps(r, ensure_ascii=False, indent=1))


asyncio.run(main())
