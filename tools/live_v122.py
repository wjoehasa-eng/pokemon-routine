"""v12.2 라이브(GitHub Pages) 검증 — 새 알 0 시작 · 새로고침 유지 · 1회 탭 · 밥주기 버튼."""
import asyncio, os
from playwright.async_api import async_playwright

URL = "https://wjohaehasa-eng.github.io/pokemon-routine/index.html".replace("haehasa", "ehasa")
SHOTS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "_tmp", "shots_v122"))
os.makedirs(SHOTS, exist_ok=True)
res = []


def check(n, c, d=""):
    res.append(bool(c))
    print(("PASS " if c else "FAIL ") + n + (" | " + str(d) if d else ""))


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for w, h, tag in [(1024, 768, "live-ipad-landscape"), (768, 1024, "live-ipad-portrait")]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, has_touch=True, service_workers="block")
            pg = await ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(URL, wait_until="load", timeout=60000)
            await pg.wait_for_timeout(1500)
            ver = await pg.inner_text("#app-version-chip")
            check(f"[{tag}] 라이브 버전 v12.2", ver.strip() == "v12.2", ver)

            seed = await pg.evaluate("""() => {
              const p = appData.profiles[0];
              p.partnerId = 'tyranno'; p.growthLevel = 3; p.exp = 43; p.berries = 2;
              p.partnerHistory = { tyranno: {partnerId:'tyranno', level:3, exp:43, habitsDone:10,
                firstDate:'2026-12-01', date:'2026-12-01', isChampion:true, at: Date.now()-86400000} };
              p.quests.forEach((q,i)=>{ q.completed = i < 6; q.at = Date.now(); });
              p.stateAt = Date.now() - 4000; p.levelAt = p.stateAt; p.questsAt = p.stateAt;
              appData.sheetsSyncUrl = '';
              saveData(true, true); renderBothProfiles(); openPartnerSelect(0);
              return {exp:p.exp, quests:p.quests.filter(q=>q.completed).length};
            }""")
            check(f"[{tag}] 사전 상태 EXP 43 · 미션 6", seed["exp"] == 43 and seed["quests"] == 6, seed)

            await pg.wait_for_timeout(400)
            await pg.evaluate("""() => { const c = document.querySelector('#select-grid .select-card[data-family="bunny_angel"]');
              if (c) c.scrollIntoView({block:'center'}); }""")
            await pg.wait_for_timeout(250)
            box = await pg.evaluate("""() => { const c = document.querySelector('#select-grid .select-card[data-family="bunny_angel"]');
              const r = c.getBoundingClientRect(); return {x:r.x+r.width/2, y:r.y+r.height/2}; }""")
            await pg.touchscreen.tap(box["x"], box["y"])
            await pg.wait_for_timeout(200)
            st = await pg.evaluate("""() => { const p = appData.profiles[0];
              return {pid:p.partnerId, lv:p.growthLevel, exp:p.exp, b:p.berries, done:p.quests.filter(q=>q.completed).length,
                      expTxt: document.getElementById('exp-cur-0').innerText+'/'+document.getElementById('exp-max-0').innerText,
                      sub: document.getElementById('sub-0').innerText, modal: document.getElementById('select-modal').classList.contains('active')}; }""")
            check(f"[{tag}] 1회 탭 즉시 선택 · 0에서 시작",
                  st["pid"] == "bunny_angel" and not st["modal"] and st["lv"] == 0 and st["exp"] == 0
                  and st["b"] == 0 and st["done"] == 0 and st["expTxt"].startswith("0"), st)
            await pg.screenshot(path=os.path.join(SHOTS, f"{tag}-fresh-egg.png"))

            await pg.reload(wait_until="load")
            await pg.wait_for_timeout(1800)
            rl = await pg.evaluate("""() => { const p = appData.profiles[0];
              return {pid:p.partnerId, lv:p.growthLevel, exp:p.exp, b:p.berries, egg:p.eggStartAt||0}; }""")
            check(f"[{tag}] 새로고침 후에도 0 유지",
                  rl["pid"] == "bunny_angel" and rl["lv"] == 0 and rl["exp"] == 0 and rl["b"] == 0 and rl["egg"] > 0, rl)

            fab = await pg.evaluate("""() => { const f = document.getElementById('feed-fab-0').getBoundingClientRect();
              return {w: Math.round(f.width), h: Math.round(f.height)}; }""")
            check(f"[{tag}] 밥주기 버튼 크기", fab["w"] >= 160 and fab["h"] >= 62 or (fab["w"] >= 260 and fab["h"] >= 62), fab)

            # 밥주기 1회 탭
            await pg.evaluate("() => { const p = appData.profiles[0]; p.berries = 2; p.exp = 0; renderProfile(0); }")
            pos = await pg.evaluate("""() => { const r = document.getElementById('feed-fab-0').getBoundingClientRect();
              return {x: r.x + r.width/2, y: r.y + r.height/2}; }""")
            await pg.touchscreen.tap(pos["x"], pos["y"])
            await pg.wait_for_timeout(1200)
            fd = await pg.evaluate("() => ({b: appData.profiles[0].berries, e: appData.profiles[0].exp})")
            check(f"[{tag}] 밥주기 1회 탭", fd["b"] == 1 and fd["e"] >= 20, fd)
            check(f"[{tag}] 에러 없음", len(errs) == 0, errs[:2])
            await ctx.close()
        await b.close()
    print("\n== %d/%d PASS ==" % (sum(res), len(res)))
    return 0 if all(res) else 1


raise SystemExit(asyncio.run(main()))
