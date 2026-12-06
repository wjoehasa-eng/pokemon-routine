"""v11.5 검증 — 형제 합체 ON/OFF · 상단 메뉴 단순화 · 주요 동작 회귀 확인."""
import asyncio, os, sys, json
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file://" + os.path.join(ROOT, "index.html")
OUT = os.path.join(ROOT, "browser")
TAG = sys.argv[1] if len(sys.argv) > 1 else "v115"
os.makedirs(OUT, exist_ok=True)

REPORT = {}

async def overflow(pg):
    return await pg.evaluate("""() => {
        const vw = window.innerWidth;
        const docOver = document.documentElement.scrollWidth - vw;
        const wide = [];
        document.querySelectorAll('body *').forEach(el => {
            if (el.closest('#super-cutin,#evo-burst,#event-layer,#event-hero,#fx-popups')) return;
            const r = el.getBoundingClientRect();
            if (r.width > 0 && r.right > vw + 1.5) {
                const cs = getComputedStyle(el);
                if (cs.position === 'fixed') return;
                wide.push((el.id ? '#' + el.id : el.tagName + '.' + (el.className || '').toString().split(' ')[0]) + ' right=' + Math.round(r.right));
            }
        });
        return { vw, docOver, wide: wide.slice(0, 8), wideCount: wide.length };
    }""")


async def clear_modals(pg):
    await pg.evaluate("() => { try { document.querySelectorAll('.modal-overlay.active').forEach(m => m.classList.remove('active')); } catch (e) {} }")
    await pg.wait_for_timeout(250)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        pg = await ctx.new_page()
        errs, logs = [], []
        pg.on("console", lambda m: (errs.append(m.text) if m.type == "error" else logs.append(m.text)))
        pg.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
        pg.on("dialog", lambda d: asyncio.ensure_future(d.accept()))

        async def block(route):
            await route.abort()
        for pat in ("**/script.google.com/**", "**/firebaseio.com/**", "**/firebasedatabase.app/**",
                    "**/googleapis.com/**", "**/gstatic.com/**"):
            await pg.route(pat, block)

        await pg.goto(URL, wait_until="load", timeout=60000)
        await pg.wait_for_timeout(2000)

        REPORT["version"] = await pg.evaluate("() => (typeof APP_VERSION !== 'undefined') ? APP_VERSION : '?'")
        REPORT["start"] = await pg.evaluate("""() => ({
            bannerShown: (() => { const e = document.getElementById('synergy-banner'); if (!e) return null;
                return getComputedStyle(e).display !== 'none'; })(),
            headerIcons: Array.from(document.querySelectorAll('.top-icon-row .top-icon-btn')).map(b => b.id),
            headerButtons: document.querySelectorAll('.header-bar button').length,
            colBtns0: document.querySelectorAll('#col-0 .col-stats-row button').length,
            stageHud0: document.querySelectorAll('#col-0 .stage-hud-btn').length,
            synergyEnabled: appData.synergyEnabled
        })""")
        REPORT["overflow_mobile_start"] = await overflow(pg)
        await pg.screenshot(path=os.path.join(OUT, f"{TAG}-mobile-main.png"))

        # ── 설정 진입 → 형제 합체 OFF
        await pg.click("#settings-btn")
        await pg.wait_for_timeout(500)
        REPORT["settings_open"] = await pg.evaluate("() => document.getElementById('sync-modal').classList.contains('active')")
        REPORT["toggle_checked_initial"] = await pg.evaluate("() => document.getElementById('synergy-enable-toggle').checked")
        await pg.screenshot(path=os.path.join(OUT, f"{TAG}-settings.png"))

        await pg.click("#sync-modal .switch")
        await pg.wait_for_timeout(600)
        REPORT["after_off"] = await pg.evaluate("""() => ({
            enabled: appData.synergyEnabled,
            bannerDisplay: getComputedStyle(document.getElementById('synergy-banner')).display,
            bodyClass: document.body.classList.contains('synergy-off')
        })""")
        await pg.click("#sync-modal .modal-box > button.btn-confirm")
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(OUT, f"{TAG}-mobile-off.png"))
        REPORT["overflow_mobile_off"] = await overflow(pg)

        # 빈 공간(레이아웃 깨짐) 확인 — 탭 줄 아래 첫 요소
        REPORT["gap_after_tabs"] = await pg.evaluate("""() => {
            const tabs = document.querySelector('.portrait-tabs');
            const q = document.querySelector('#col-0 .col-header');
            if (!tabs || !q) return null;
            const a = tabs.getBoundingClientRect(), c = q.getBoundingClientRect();
            return Math.round(c.top - a.bottom);
        }""")

        # ── 새로고침 후에도 OFF 유지
        await pg.reload(wait_until="load")
        await pg.wait_for_timeout(1800)
        REPORT["after_reload_off"] = await pg.evaluate("""() => ({
            enabled: appData.synergyEnabled,
            bannerDisplay: getComputedStyle(document.getElementById('synergy-banner')).display,
            toggle: document.getElementById('synergy-enable-toggle') ? document.getElementById('synergy-enable-toggle').checked : null
        })""")

        # ── 다시 ON
        await pg.click("#settings-btn")
        await pg.wait_for_timeout(400)
        await pg.click("#sync-modal .switch")
        await pg.wait_for_timeout(600)
        REPORT["after_on"] = await pg.evaluate("""() => ({
            enabled: appData.synergyEnabled,
            bannerDisplay: getComputedStyle(document.getElementById('synergy-banner')).display,
            title: (document.getElementById('synergy-title') || {}).innerText
        })""")
        await pg.click("#sync-modal .modal-box > button.btn-confirm")
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(OUT, f"{TAG}-mobile-on.png"))

        # ── 주요 동작: 미션 체크 → 해제(레벨 재계산)
        await pg.evaluate("""() => {
            const p = appData.profiles[0];
            p.growthLevel = 3; p.exp = 10; p.berries = 3; p.levelAt = nextStamp(); p.stateAt = nextStamp();
            p.quests.forEach(q => q.completed = false);
            renderBothProfiles();
        }""")
        await pg.wait_for_timeout(400)
        REPORT["before_quest"] = await pg.evaluate("() => ({ lv: appData.profiles[0].growthLevel, exp: appData.profiles[0].exp, berries: appData.profiles[0].berries, done: appData.profiles[0].quests.filter(q=>q.completed).length })")
        before = REPORT["before_quest"]
        await pg.click("#quest-list-0 .quest-card")
        await pg.wait_for_timeout(900)
        REPORT["after_quest_check"] = await pg.evaluate("() => ({ lv: appData.profiles[0].growthLevel, exp: appData.profiles[0].exp, berries: appData.profiles[0].berries, done: appData.profiles[0].quests.filter(q=>q.completed).length })")
        await pg.click("#quest-list-0 .quest-card")
        await pg.wait_for_timeout(900)
        REPORT["after_quest_uncheck"] = await pg.evaluate("() => ({ lv: appData.profiles[0].growthLevel, exp: appData.profiles[0].exp, berries: appData.profiles[0].berries, done: appData.profiles[0].quests.filter(q=>q.completed).length, levelOK: (appData.profiles[0].growthLevel + '|' + appData.profiles[0].exp) })")

        # 미션 여러 개 → 레벨업 → 해제 시 레벨 재계산
        await pg.evaluate("""() => { const p = appData.profiles[0]; p.quests.forEach(q => q.completed = false); p.growthLevel = 2; p.exp = 0; renderBothProfiles(); }""")
        await pg.wait_for_timeout(300)
        for i in range(3):
            await pg.click(f"#quest-list-0 .quest-card:nth-child({i+1})")
            await pg.wait_for_timeout(500)
        lv_after_3 = await pg.evaluate("() => ({ lv: appData.profiles[0].growthLevel, exp: appData.profiles[0].exp })")
        for i in range(3):
            await pg.click(f"#quest-list-0 .quest-card:nth-child({i+1})")
            await pg.wait_for_timeout(500)
        lv_back = await pg.evaluate("() => ({ lv: appData.profiles[0].growthLevel, exp: appData.profiles[0].exp })")
        REPORT["level_recalc"] = {"after3": lv_after_3, "back": lv_back}

        # ── 밥주기
        await pg.evaluate("() => { appData.profiles[0].berries = 3; renderProfile(0); }")
        await pg.wait_for_timeout(200)
        await pg.click("#col-0 .stage-feed-fab")
        await pg.wait_for_timeout(900)
        REPORT["feed"] = await pg.evaluate("() => ({ berries: appData.profiles[0].berries })")
        await pg.screenshot(path=os.path.join(OUT, f"{TAG}-mobile-feed.png"))

        # ── 무대 HUD(탐험·파트너) 버튼 → 모달
        await pg.click("#col-0 .stage-hud-btn[aria-label='탐험']")
        await pg.wait_for_timeout(600)
        REPORT["explore_modal"] = await pg.evaluate("() => document.getElementById('explore-modal').classList.contains('active')")
        await pg.evaluate("() => { const m = document.getElementById('explore-modal'); m.classList.remove('active'); }")
        await pg.click("#col-0 .stage-hud-btn[aria-label='파트너']")
        await pg.wait_for_timeout(700)
        REPORT["partner_modal"] = await pg.evaluate("() => document.getElementById('select-modal').classList.contains('active')")
        await pg.evaluate("try{closePartnerSelect()}catch(e){ try{document.getElementById('select-modal').classList.remove('active')}catch(_){} }")
        await pg.wait_for_timeout(300)

        # ── 미션 관리 모달 + 오늘 미션 새로고침 버튼
        await clear_modals(pg)
        await pg.click("#col-0 .btn-manage")
        await pg.wait_for_timeout(500)
        REPORT["manage_modal"] = await pg.evaluate('''() => ({
            active: document.getElementById('manage-modal').classList.contains('active'),
            resetBtn: !!Array.from(document.querySelectorAll('#manage-modal button')).find(b => b.innerText.includes('새로고침'))
        })''')
        await pg.evaluate("() => { const p = appData.profiles[0]; p.quests.forEach(q => q.completed = true); renderProfile(0); renderManageList(); }")
        await pg.wait_for_timeout(200)
        await pg.click("#manage-modal button:has-text('새로고침')")
        await pg.wait_for_timeout(600)
        REPORT["manage_reset"] = await pg.evaluate("() => ({ done: appData.profiles[0].quests.filter(q=>q.completed).length })")
        await pg.evaluate("() => document.getElementById('manage-modal').classList.remove('active')")
        await pg.wait_for_timeout(300)

        # ── 도감
        await clear_modals(pg)
        await pg.click("#col-0 .col-trophy-btn")
        await pg.wait_for_timeout(600)
        REPORT["codex"] = await pg.evaluate("() => document.getElementById('hof-modal').classList.contains('active')")
        await pg.evaluate("try{closeHallOfFame()}catch(e){}")
        await pg.wait_for_timeout(300)

        # ── 설정 빠른 메뉴(통계·소원상자·관리자)
        await clear_modals(pg)
        await pg.click("#settings-btn")
        await pg.wait_for_timeout(400)
        await pg.click(".settings-quick-btn:nth-child(1)")
        await pg.wait_for_timeout(600)
        REPORT["stats_modal"] = await pg.evaluate("() => document.getElementById('stats-modal').classList.contains('active')")
        await pg.evaluate("() => document.getElementById('stats-modal').classList.remove('active')")
        await pg.click("#settings-btn")
        await pg.wait_for_timeout(400)
        await pg.click(".settings-quick-btn:nth-child(3)")
        await pg.wait_for_timeout(700)
        REPORT["admin_modal"] = await pg.evaluate("() => document.getElementById('admin-modal').classList.contains('active')")
        await pg.screenshot(path=os.path.join(OUT, f"{TAG}-admin.png"))
        await pg.evaluate("try{closeAdminModal()}catch(e){}")

        # ── 진화 화면 (레벨업 컷인/모달)
        await pg.evaluate("""() => { const p = appData.profiles[0];
            p.partnerId='tyranno'; p.growthLevel=6; p.exp = getStageSpec(6,p).maxExp - 2; p.levelAt = nextStamp(); p.stateAt = nextStamp();
            renderBothProfiles(); }""")
        await pg.wait_for_timeout(500)
        await pg.evaluate("() => addExp(0, 10)")
        await pg.wait_for_timeout(2200)
        await pg.screenshot(path=os.path.join(OUT, f"{TAG}-evolve.png"))
        REPORT["evolve"] = await pg.evaluate("() => ({ lv: appData.profiles[0].growthLevel, evoModal: document.getElementById('evo-modal').classList.contains('active') })")
        await pg.evaluate("try{closeEvoModal()}catch(e){}")

        # ── 두 번째 아이 탭
        await pg.click("#tab-1")
        await pg.wait_for_timeout(500)
        REPORT["tab1"] = await pg.evaluate("() => ({ active: appData.activeProfile, col1: document.getElementById('col-1').classList.contains('active-col') })")
        await pg.screenshot(path=os.path.join(OUT, f"{TAG}-mobile-child2.png"))

        # 최종 화면(첫째 탭)으로 돌아가 요청된 경로에 저장
        await pg.evaluate("() => { document.querySelectorAll('.modal-overlay.active').forEach(m => m.classList.remove('active')); }")
        await pg.wait_for_timeout(400)
        await pg.click("#tab-0")
        await pg.wait_for_timeout(500)
        os.makedirs("/workspace/downloads/pokemon-routine", exist_ok=True)
        await pg.screenshot(path="/workspace/downloads/pokemon-routine/after-simple.png")

        REPORT["overflow_mobile_end"] = await overflow(pg)
        REPORT["console_errors"] = errs
        REPORT["console_logs_tail"] = logs[-5:]

        # ── 데스크톱
        pg2 = await ctx.new_page()
        errs2 = []
        pg2.on("console", lambda m: errs2.append(m.text) if m.type == "error" else None)
        pg2.on("pageerror", lambda e: errs2.append("PAGEERROR: " + str(e)))
        await pg2.set_viewport_size({"width": 1440, "height": 960})
        await pg2.goto(URL, wait_until="load")
        await pg2.wait_for_timeout(2200)
        REPORT["overflow_desktop"] = await overflow(pg2)
        REPORT["desktop_errors"] = errs2
        await pg2.screenshot(path=os.path.join(OUT, f"{TAG}-desktop.png"))

        await b.close()

    print(json.dumps(REPORT, ensure_ascii=False, indent=1))


async def runner():
    try:
        await main()
    except Exception as e:
        REPORT["fatal"] = repr(e)
        print(json.dumps(REPORT, ensure_ascii=False, indent=1))
        raise

asyncio.run(runner())
