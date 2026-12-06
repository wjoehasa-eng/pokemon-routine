import asyncio, os, sys, json
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file://" + os.path.join(ROOT, "index.html")
OUT = os.path.join(ROOT, "browser")
TAG = sys.argv[1] if len(sys.argv) > 1 else "x"
os.makedirs(OUT, exist_ok=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
        async def block(route):
            await route.abort()
        await pg.route("**/script.google.com/**", block)
        await pg.route("**/firebaseio.com/**", block)
        await pg.route("**/firebasedatabase.app/**", block)
        await pg.route("**/googleapis.com/**", block)
        await pg.goto(URL, wait_until="load", timeout=60000)
        await pg.wait_for_timeout(1800)

        info = await pg.evaluate("""() => ({
            families: (typeof POKEMON_FAMILIES !== 'undefined') ? POKEMON_FAMILIES.length : -1,
            speciesTotal: (typeof POKEMON_FAMILIES !== 'undefined') ? POKEMON_FAMILIES.reduce((a,f)=>a+f.species.length,0) : -1,
            artSpecies: (typeof POKEMON_FAMILIES !== 'undefined') ? POKEMON_FAMILIES.reduce((a,f)=>a+f.species.filter(s=>s.art).length,0) : -1,
            scene: document.getElementById('stage-0').dataset.scene,
            rank: document.getElementById('stage-0').dataset.rank,
            fab: !!document.querySelector('.stage-feed-fab'),
            actionbar: !!document.querySelector('.stage-actionbar'),
            charW: (()=>{const e=document.getElementById('disp-0'); return e? Math.round(e.getBoundingClientRect().width):0;})()
        })""")
        print("INFO", json.dumps(info, ensure_ascii=False))

        await pg.screenshot(path=os.path.join(OUT, f"v113-mobile-{TAG}.png"))

        # 레벨별 무대 스냅샷
        for lv in (1, 4, 7, 12, 16, 22, 26, 28):
            await pg.evaluate("""(lv) => {
                const p = appData.profiles[0];
                p.partnerId = 'tyranno'; p.growthLevel = lv; p.exp = 10;
                p.quests.forEach(q => q.completed = true);
                renderBothProfiles();
            }""", lv)
            await pg.wait_for_timeout(700)
            await pg.screenshot(path=os.path.join(OUT, f"v113-lv{lv}-{TAG}.png"), clip={"x":0,"y":120,"width":390,"height":560})

        # 미션 체크 연출
        await pg.evaluate("""() => {
            const p = appData.profiles[0];
            p.partnerId='tyranno'; p.growthLevel=12; p.exp=5;
            p.quests.forEach(q=>q.completed=false);
            renderBothProfiles();
        }""")
        await pg.wait_for_timeout(500)
        await pg.evaluate("handleQuestClick(0, appData.profiles[0].quests[0].id)")
        await pg.wait_for_timeout(260)
        await pg.screenshot(path=os.path.join(OUT, f"v113-impact-{TAG}.png"), clip={"x":0,"y":120,"width":390,"height":560})

        # 다른 파트너 아트 로드 확인
        broken = await pg.evaluate("""async () => {
            const ids = ['mixer','crane','tractor','bulldozer','roller','forklift','loader','ambulance','lion','cat_fairy','bunny_angel','mickey','minnie','donald','daisy','goofy','pluto','charmander','pikachu','eevee','squirtle','togepi','bulbasaur','greninja','lucario','snorlax','gengar','mewtwo','fuecoco','sprigatito','tyranno','excavator','dumptruck','firetruck','police'];
            const out = [];
            for (const id of ids) {
                for (const n of [1,2,3]) {
                    const src = `assets/partners/${id}_${n}.svg?v=113`;
                    const ok = await new Promise(res => { const im = new Image(); im.onload=()=>res(im.naturalWidth>0); im.onerror=()=>res(false); im.src = src; });
                    if (!ok) out.push(src);
                }
            }
            return out;
        }""")
        print("BROKEN", json.dumps(broken, ensure_ascii=False))
        print("ERRORS", json.dumps(errs[:10], ensure_ascii=False))
        await b.close()

asyncio.run(main())
