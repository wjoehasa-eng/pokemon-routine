import asyncio, sys, json, os
from playwright.async_api import async_playwright

URL = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        ctx = await b.new_context(viewport={"width": 430, "height": 932}, device_scale_factor=2)
        pg = await ctx.new_page()
        errors, logs = [], []
        pg.on("console", lambda m: (errors.append(m.text) if m.type == "error" else logs.append(m.text)))
        pg.on("pageerror", lambda e: errors.append("PAGEERROR: " + str(e)))
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await pg.goto(URL, wait_until="load", timeout=60000)
        await pg.wait_for_timeout(2500)

        info = await pg.evaluate("""() => ({
            ver: (typeof APP_VERSION!=='undefined')?APP_VERSION:'?',
            events: (typeof EVENTS!=='undefined')?EVENTS.length:0,
            focus: (typeof V111_FOCUS_SHARE!=='undefined')?V111_FOCUS_SHARE:0,
            cats: (typeof EVENTS_BY_CAT!=='undefined')?Object.fromEntries(Object.entries(EVENTS_BY_CAT).map(([k,v])=>[k,v.length])):null,
            fx: (typeof FX_DEF!=='undefined')?Object.keys(FX_DEF).length:0,
            webp: Array.from(document.images).filter(i=>i.src.includes('.webp')).map(i=>i.src),
            svgImgs: Array.from(document.images).filter(i=>i.src.includes('.svg')).map(i=>i.src),
            stageTier: document.getElementById('stage-0') ? document.getElementById('stage-0').dataset.tier : null,
            name0: (document.getElementById('name-0')||{}).innerText
        })""")
        print(json.dumps(info, ensure_ascii=False, indent=1))

        await pg.screenshot(path=os.path.join(OUT, "v111-main-mobile.png"))

        # stage 2 티라노 (도감에도 기록)
        await pg.evaluate("""(() => {
            const p = appData.profiles[0];
            p.partnerId='tyranno'; p.growthLevel=6; p.exp=30; p.levelAt=nextStamp(); p.stateAt=nextStamp();
            ensurePartnerHistory(p); renderBothProfiles();
        })()""")
        await pg.wait_for_timeout(1200)
        await pg.evaluate("try{closeEvoModal()}catch(e){}")
        await pg.wait_for_timeout(600)
        await pg.screenshot(path=os.path.join(OUT, "v111-tyrano-stage2.png"))

        # 밥주기 3연타 연출
        await pg.evaluate("appData.profiles[0].berries = 9; renderProfile(0)")
        await pg.wait_for_timeout(300)
        for i in range(3):
            await pg.evaluate("feedPokemon(0)")
            await pg.wait_for_timeout(700)
        await pg.screenshot(path=os.path.join(OUT, "v111-feed.png"))

        # 도감 (여러 파트너 기록 심기)
        await pg.evaluate("""(() => {
            const p = appData.profiles[0]; ensurePartnerHistory(p);
            [['tyranno',12],['excavator',7],['dumptruck',8],['firetruck',3],['police',2]].forEach(([fid,lv])=>{
              p.partnerHistory[fid] = { partnerId: fid, level: lv, exp: 20, habitsDone: 12, firstDate: getTodayStr(), date: getTodayStr(), isChampion: lv>=6, at: nextStamp() };
            });
            renderProfile(0);
        })()""")
        await pg.wait_for_timeout(300)
        await pg.evaluate("openHallOfFame(0)")
        await pg.wait_for_timeout(900)
        await pg.screenshot(path=os.path.join(OUT, "v111-codex.png"))
        await pg.evaluate("closeHallOfFame()")

        # 진화 컷인 (시퀀스 중간 캡처)
        await pg.wait_for_timeout(400)
        await pg.evaluate("""(() => {
            const p = appData.profiles[0];
            p.growthLevel=19; p.exp=(getStageSpec(19,p).maxExp)-2; p.levelAt=nextStamp(); p.stateAt=nextStamp();
            renderBothProfiles();
        })()""")
        await pg.wait_for_timeout(500)
        await pg.evaluate("addExp(0, 10)")
        await pg.screenshot(path=os.path.join(OUT, "v111-evolve-1.png"))
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=os.path.join(OUT, "v111-evolve-2.png"))
        await pg.wait_for_timeout(800)
        await pg.screenshot(path=os.path.join(OUT, "v111-evolve.png"))
        await pg.wait_for_timeout(2600)
        await pg.evaluate("try{closeEvoModal()}catch(e){}")
        await pg.wait_for_timeout(700)
        await pg.screenshot(path=os.path.join(OUT, "v111-tyrano-king.png"))

        # 데스크톱
        pg2 = await ctx.new_page()
        await pg2.set_viewport_size({"width": 1440, "height": 960})
        await pg2.goto(URL, wait_until="load")
        await pg2.wait_for_timeout(2600)
        await pg2.screenshot(path=os.path.join(OUT, "v111-desktop.png"))

        print("ERRORS:", json.dumps(errors, ensure_ascii=False))
        print("LOGS:", json.dumps(logs[-8:], ensure_ascii=False))
        await b.close()

asyncio.run(main())
