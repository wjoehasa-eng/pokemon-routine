"""v12.2 검증 — (1) 새 알 0 시작 (2) 시트 병합/새로고침 후에도 0 유지
(3) 파트너 선택 1회 탭 (4) 밥주기 버튼 크기·1회 탭.

실행: python3 tools/verify_v122.py  (로컬 http 서버 8811 필요)
"""
import asyncio, json, os, re
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "http://127.0.0.1:8811/index.html"
SHOTS = os.path.abspath(os.path.join(ROOT, "..", "..", "_tmp", "shots_v122"))
os.makedirs(SHOTS, exist_ok=True)
MOCK = "http://127.0.0.1:8811/sheet-mock"

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + name + (" | " + str(detail) if detail else ""))


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()

        # ---------- A. 아이패드 가로(1024x768) ----------
        ctx = await b.new_context(viewport={"width": 1024, "height": 768}, has_touch=True,
                                  device_scale_factor=1, is_mobile=False, service_workers="block")
        pg = await ctx.new_page()
        errors, notfound = [], []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("console", lambda m: errors.append("console:" + m.text)
              if m.type == "error" and "404" not in m.text else None)
        pg.on("response", lambda r: notfound.append(r.url) if r.status >= 400 else None)

        # 시트 = '새 알을 시작하기 전' 상태로 고정 (앱이 저장(push)해도 시트는 안 따라옴)
        state = {"doc": {}}

        async def mock_sheet(route):
            if route.request.method == "POST":
                # 저장 확인(verifyStored)용: 시각만 앱이 보낸 값으로 맞추고, 성장 내용은 옛 상태로 둡니다.
                try:
                    sent = json.loads(route.request.post_data or "{}")
                    if state["doc"] and sent.get("updatedAt"):
                        state["doc"]["updatedAt"] = sent["updatedAt"]
                except Exception:
                    pass
                await route.fulfill(status=200, body="ok", content_type="text/plain")
            else:
                await route.fulfill(status=200, body=json.dumps(state["doc"] or {}),
                                    content_type="application/json")

        await pg.route(re.compile(r".*sheet-mock.*"), mock_sheet)
        await pg.goto(URL, wait_until="load", timeout=60000)
        await pg.wait_for_timeout(1000)

        # 이전 파트너를 키우던 상태 만들기 (미션 6개 완료, EXP 43, 열매 2)
        seed = await pg.evaluate("""() => {
          const p = appData.profiles[0];
          p.partnerId = 'tyranno'; p.growthLevel = 3; p.exp = 43; p.berries = 2;
          p.partnerHistory = { tyranno: {partnerId:'tyranno', level:3, exp:43, habitsDone:10,
            firstDate:'2026-12-01', date:'2026-12-01', isChampion:true, at: Date.now() - 86400000} };
          p.quests.forEach((q,i)=>{ q.completed = i < 6; q.at = Date.now(); });
          p.stateAt = Date.now() - 5000; p.levelAt = p.stateAt; p.questsAt = p.stateAt;
          const t = appData.profiles[1];
          t.partnerId = 'dumptruck'; t.growthLevel = 0; t.exp = 34; t.berries = 4;
          t.partnerHistory = { dumptruck: {partnerId:'dumptruck', level:0, exp:34, habitsDone:3,
            firstDate:'2026-12-05', date:'2026-12-05', isChampion:false, at: Date.now()-3600000} };
          t.quests.forEach((q,i)=>{ q.completed = i < 6; q.at = Date.now(); });
          t.stateAt = Date.now() - 3000; t.levelAt = t.stateAt;
          saveData(true, true);
          renderBothProfiles();
          const sheet = JSON.parse(JSON.stringify(appData));
          sheet.sheetsSyncUrl = '';
          return {exp: p.exp, quests: p.quests.filter(q=>q.completed).length, sheet: sheet};
        }""")
        check("사전 상태: 이전 파트너 EXP 43 · 미션 6개 완료",
              seed["exp"] == 43 and seed["quests"] == 6, {"exp": seed["exp"], "quests": seed["quests"]})
        state["doc"].update(seed["sheet"])
        await pg.evaluate("() => { appData.sheetsSyncUrl = '" + MOCK + "'; isFirstRemoteFetchPending = false; }")

        # 파트너 선택 모달 열기
        await pg.evaluate("openPartnerSelect(0)")
        await pg.wait_for_timeout(400)
        check("파트너 선택 모달 열림",
              await pg.evaluate("document.getElementById('select-modal').classList.contains('active')"))

        # 카드를 화면 안으로 스크롤한 뒤 1회 탭
        await pg.evaluate("""() => {
          const c = document.querySelector('#select-grid .select-card[data-family="bunny_angel"]');
          if (c) c.scrollIntoView({block: 'center'});
        }""")
        await pg.wait_for_timeout(300)
        box = await pg.evaluate("""() => {
          const c = document.querySelector('#select-grid .select-card[data-family="bunny_angel"]');
          if (!c) return null;
          const r = c.getBoundingClientRect();
          return {x: r.x + r.width/2, y: r.y + r.height/2, w: r.width, h: r.height};
        }""")
        check("선택 카드에 data-family 지정", box is not None, box)

        await pg.touchscreen.tap(box["x"], box["y"])
        await pg.wait_for_timeout(150)   # 한 번의 탭 직후
        after_tap = await pg.evaluate("""() => {
          const p = appData.profiles[0];
          return {partnerId: p.partnerId, lv: p.growthLevel, exp: p.exp, berries: p.berries,
                  questsDone: p.quests.filter(q=>q.completed).length,
                  egg: p.eggStartAt || 0,
                  modal: document.getElementById('select-modal').classList.contains('active'),
                  name: document.getElementById('name-0').innerText,
                  expTxt: document.getElementById('exp-cur-0').innerText + '/' + document.getElementById('exp-max-0').innerText,
                  sub: document.getElementById('sub-0').innerText};
        }""")
        await pg.screenshot(path=os.path.join(SHOTS, "ipad-landscape-after-tap.png"))
        check("탭 1회로 즉시 파트너 전환", after_tap["partnerId"] == "bunny_angel" and not after_tap["modal"], after_tap)
        check("새 알: Lv.0 · EXP 0 · 열매 0", after_tap["lv"] == 0 and after_tap["exp"] == 0 and after_tap["berries"] == 0, after_tap)
        check("새 알: 오늘 미션 체크 0개", after_tap["questsDone"] == 0, after_tap)
        check("새 알: 금 가지 않은 온전한 알", "금이" not in after_tap["sub"], after_tap["sub"])
        check("새 알: 표시 0 / 50 EXP", after_tap["expTxt"].startswith("0"), after_tap["expTxt"])

        # 이 상태 저장(push)이 옛 시트 기록과 병합되어도 0을 유지해야 함
        await pg.wait_for_timeout(4500)
        after_push = await pg.evaluate("""() => { const p = appData.profiles[0];
          return {partnerId:p.partnerId, lv:p.growthLevel, exp:p.exp, berries:p.berries,
                  questsDone:p.quests.filter(q=>q.completed).length,
                  sub: document.getElementById('sub-0').innerText}; }""")
        check("저장(push)이 옛 기록과 병합돼도 새 알 0 유지",
              after_push["lv"] == 0 and after_push["exp"] == 0 and after_push["berries"] == 0
              and after_push["partnerId"] == "bunny_angel", after_push)

        # 시트 pull(새 알 이전 기록과 병합) 후에도 0 유지
        await pg.evaluate("pullFromSheets({force:true})")
        await pg.wait_for_timeout(2000)
        after_pull = await pg.evaluate("""() => { const p = appData.profiles[0];
          return {partnerId:p.partnerId, lv:p.growthLevel, exp:p.exp, berries:p.berries,
                  questsDone:p.quests.filter(q=>q.completed).length, sub: document.getElementById('sub-0').innerText}; }""")
        check("시트 pull 병합 후에도 새 알 0 유지",
              after_pull["lv"] == 0 and after_pull["exp"] == 0 and after_pull["berries"] == 0
              and after_pull["partnerId"] == "bunny_angel", after_pull)

        # 새 알에서 미션 1개 → EXP 20(+이벤트 보너스), 병합해도 옛 43이 끼어들지 않음
        await pg.evaluate("document.querySelector('#quest-list-0 .quest-card').click()")
        await pg.wait_for_timeout(2500)
        progressed = await pg.evaluate("""() => { const p = appData.profiles[0];
          return {exp:p.exp, berries:p.berries, done:p.quests.filter(q=>q.completed).length}; }""")
        check("새 알에서 미션 1개 = EXP 20~30", 20 <= progressed["exp"] <= 30 and progressed["done"] == 1, progressed)
        await pg.evaluate("pullFromSheets({force:true})")
        await pg.wait_for_timeout(2000)
        after_pull2 = await pg.evaluate("() => ({exp: appData.profiles[0].exp, lv: appData.profiles[0].growthLevel})")
        check("진행 후 병합해도 옛 43 EXP가 끼어들지 않음", after_pull2["exp"] <= 30, after_pull2)

        # 새로고침(백업 복구 경로) 후에도 새 알 유지
        await pg.reload(wait_until="load")
        await pg.wait_for_timeout(1800)
        after_reload = await pg.evaluate("""() => { const p = appData.profiles[0];
          return {partnerId:p.partnerId, lv:p.growthLevel, exp:p.exp, berries:p.berries, egg:p.eggStartAt||0,
                  questsDone:p.quests.filter(q=>q.completed).length,
                  hasBk: !!localStorage.getItem('pokemon_routine_hatched_backup')}; }""")
        check("새로고침 후에도 새 알 유지(백업 복구가 덮지 않음)",
              after_reload["partnerId"] == "bunny_angel" and after_reload["lv"] == 0
              and after_reload["exp"] <= 30 and after_reload["hasBk"], after_reload)

        # 3세(별 게이지)도 0에서 시작 (와이드 화면: 3세 파트너도 새 알)
        await pg.evaluate("""() => {
          appData.sheetsSyncUrl = '';
          const t = appData.profiles[1];
          t.partnerId = 'dumptruck'; t.growthLevel = 0; t.exp = 34; t.berries = 4;
          t.partnerHistory = { dumptruck: {partnerId:'dumptruck', level:0, exp:34, habitsDone:3,
            firstDate:'2026-12-05', date:'2026-12-05', isChampion:false, at: Date.now()-3600000} };
          t.quests.forEach((q,i)=>{ q.completed = i < 6; q.at = Date.now(); });
          t.stateAt = Date.now() - 3000; t.levelAt = t.stateAt;
          renderBothProfiles();
          openPartnerSelect(1);
        }""")
        await pg.wait_for_timeout(400)
        await pg.evaluate("selectPartner('bunny_angel')")
        await pg.wait_for_timeout(400)
        toddler = await pg.evaluate("""() => {
          const p = appData.profiles[1];
          const filled = Array.from(document.getElementById('toddler-stars-1').children)
                          .filter(s=>s.classList.contains('filled')).length;
          return {partnerId:p.partnerId, exp:p.exp, berries:p.berries, filled,
                  sub: document.getElementById('sub-1').innerText,
                  done: p.quests.filter(q=>q.completed).length};
        }""")
        await pg.screenshot(path=os.path.join(SHOTS, "ipad-landscape-toddler-egg.png"))
        check("3세 새 알: 별 0/5 · EXP 0 · 열매 0 · 미션 0",
              toddler["filled"] == 0 and toddler["exp"] == 0 and toddler["berries"] == 0
              and toddler["done"] == 0, toddler)

        # 밥주기 버튼 크기 + 1회 탭
        fab = await pg.evaluate("""() => {
          const el = document.getElementById('feed-fab-0'); const r = el.getBoundingClientRect();
          return {w: r.width, h: r.height};
        }""")
        check("iPad 가로: 밥주기 버튼 128×70 이상", fab["w"] >= 120 and fab["h"] >= 68, fab)
        await pg.evaluate("() => { const p = appData.profiles[0]; p.berries = 3; p.exp = 0; renderProfile(0); }")
        fab2 = await pg.evaluate("""() => { const r = document.getElementById('feed-fab-0').getBoundingClientRect();
          return {x: r.x + r.width/2, y: r.y + r.height/2}; }""")
        before_feed = await pg.evaluate("() => ({b: appData.profiles[0].berries, e: appData.profiles[0].exp})")
        await pg.touchscreen.tap(fab2["x"], fab2["y"])
        await pg.wait_for_timeout(2400)
        after_feed = await pg.evaluate("() => ({b: appData.profiles[0].berries, e: appData.profiles[0].exp})")
        check("밥주기 1회 탭 = 열매 -1 · EXP +20 이상",
              after_feed["b"] == before_feed["b"] - 1 and after_feed["e"] >= before_feed["e"] + 20,
              (before_feed, after_feed))

        # 연타 중복 방지(같은 버튼 3연타 → 1회만)
        await pg.evaluate("() => { const p = appData.profiles[0]; p.berries = 5; renderProfile(0); }")
        for _ in range(3):
            await pg.touchscreen.tap(fab2["x"], fab2["y"])
            await pg.wait_for_timeout(40)
        await pg.wait_for_timeout(600)
        rapid = await pg.evaluate("() => ({b: appData.profiles[0].berries})")
        check("밥주기 연타는 1회만 반영", rapid["b"] == 4, rapid)

        # 다른 기기가 더 늦게 새 알을 시작한 경우 → 원격(0)을 따라감
        doc2 = await pg.evaluate("""() => {
          const doc = JSON.parse(JSON.stringify(appData));
          doc.sheetsSyncUrl = '';
          const p = doc.profiles[0];
          p.partnerId = 'bunny_angel'; p.growthLevel = 0; p.exp = 0; p.berries = 0;
          p.eggStartAt = Date.now() + 5000;
          p.stateAt = Date.now() + 5000; p.levelAt = Date.now() + 5000;
          doc.updatedAt = Date.now() + 9000;
          return doc;
        }""")
        state["doc"].clear()
        state["doc"].update(doc2)
        await pg.evaluate("() => { appData.sheetsSyncUrl = '" + MOCK + "'; }")
        # 진행 중인 저장/동기화가 끝날 때까지 기다린 뒤 pull
        for _ in range(30):
            busy = await pg.evaluate("() => !!(isPushing || isSyncing)")
            if not busy:
                break
            await pg.wait_for_timeout(400)
        await pg.wait_for_timeout(1500)     # 대기 중 이벤트 보너스 소진
        for _ in range(12):
            res = await pg.evaluate("async () => await pullFromSheets({force:true})")
            if res.get("ok"):
                break
            await pg.wait_for_timeout(900)
        await pg.wait_for_timeout(1500)
        remote_follow = await pg.evaluate("() => ({exp: appData.profiles[0].exp, lv: appData.profiles[0].growthLevel})")
        check("다른 기기의 더 늦은 새 알(0)을 따라감", remote_follow["exp"] <= 30 and remote_follow["lv"] == 0, remote_follow)

        # 파트너 선택 모달 화면 캡처 (iPad 가로)
        await pg.evaluate("openPartnerSelect(0)")
        await pg.wait_for_timeout(600)
        await pg.screenshot(path=os.path.join(SHOTS, "ipad-landscape-select-modal.png"))

        # 모달에서 '다른 캐릭터'를 다시 1회 탭으로 바꿀 수 있는지
        await pg.evaluate("""() => {
          const c = document.querySelector('#select-grid .select-card[data-family="mixer"]');
          if (c) c.scrollIntoView({block: 'center'});
        }""")
        await pg.wait_for_timeout(250)
        b2 = await pg.evaluate("""() => {
          const c = document.querySelector('#select-grid .select-card[data-family="mixer"]');
          const r = c.getBoundingClientRect();
          return {x: r.x + r.width/2, y: r.y + r.height/2};
        }""")
        await pg.touchscreen.tap(b2["x"], b2["y"])
        await pg.wait_for_timeout(200)
        second = await pg.evaluate("""() => ({pid: appData.profiles[0].partnerId,
          modal: document.getElementById('select-modal').classList.contains('active'),
          name: document.getElementById('name-0').innerText})""")
        check("다른 캐릭터도 1회 탭으로 즉시 전환", second["pid"] == "mixer" and not second["modal"], second)

        # 같은 파트너 카드를 다시 눌러도 초기화되지 않는지
        await pg.evaluate("""() => {
          const p = appData.profiles[0]; p.exp = 30; p.berries = 2; renderProfile(0); openPartnerSelect(0);
        }""")
        await pg.wait_for_timeout(350)
        await pg.evaluate("""() => {
          const c = document.querySelector('#select-grid .select-card[data-family="mixer"]');
          if (c) c.scrollIntoView({block: 'center'});
        }""")
        await pg.wait_for_timeout(250)
        b3 = await pg.evaluate("""() => {
          const c = document.querySelector('#select-grid .select-card[data-family="mixer"]');
          const r = c.getBoundingClientRect(); return {x: r.x + r.width/2, y: r.y + r.height/2};
        }""")
        await pg.touchscreen.tap(b3["x"], b3["y"])
        await pg.wait_for_timeout(250)
        same = await pg.evaluate("""() => ({exp: appData.profiles[0].exp, berries: appData.profiles[0].berries,
          pid: appData.profiles[0].partnerId, modal: document.getElementById('select-modal').classList.contains('active')})""")
        check("지금 키우는 파트너를 다시 눌러도 초기화되지 않음",
              same["exp"] == 30 and same["pid"] == "mixer" and not same["modal"], same)

        check("콘솔/페이지 에러 없음", len(errors) == 0, errors[:3])
        print("404 자원:", sorted(set(notfound))[:6])
        await ctx.close()

        # ---------- B. 아이패드 세로(768x1024) ----------
        ctx2 = await b.new_context(viewport={"width": 768, "height": 1024}, has_touch=True, service_workers="block")
        pg2 = await ctx2.new_page()
        err2 = []
        pg2.on("pageerror", lambda e: err2.append(str(e)))
        await pg2.goto(URL, wait_until="load", timeout=60000)
        await pg2.wait_for_timeout(1500)
        fab3 = await pg2.evaluate("""() => { const r = document.getElementById('feed-fab-0').getBoundingClientRect();
          const st = document.getElementById('stage-0').getBoundingClientRect();
          const ex = document.querySelector('#col-0 .exp-container').getBoundingClientRect();
          const overlapX = Math.max(0, Math.min(r.right, ex.right) - Math.max(r.left, ex.left));
          const overlapY = Math.max(0, Math.min(r.bottom, ex.bottom) - Math.max(r.top, ex.top));
          return {w: r.width, h: r.height, inStage: r.bottom <= st.bottom + 1, overlapW: overlapX, overlapH: overlapY,
                  stage: {y: st.y, h: st.height, w: st.width}, exp: {x: ex.x, y: ex.y, w: ex.width, h: ex.height}}; }""")
        check("iPad 세로: 밥주기 버튼 116×78 이상", fab3["w"] >= 110 and fab3["h"] >= 76, fab3)
        check("iPad 세로: EXP 바와 겹침 없음", fab3["overlapW"] == 0 or fab3["overlapH"] == 0, fab3)
        await pg2.screenshot(path=os.path.join(SHOTS, "ipad-portrait.png"))
        await pg2.screenshot(path=os.path.join(SHOTS, "ipad-portrait-top.png"),
                             clip={"x": 0, "y": 0, "width": 768, "height": 720})
        check("iPad 세로: 콘솔 오류 없음", len(err2) == 0, err2[:3])
        await ctx2.close()

        # ---------- C. 폰(390x844) ----------
        ctx3 = await b.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True, service_workers="block")
        pg3 = await ctx3.new_page()
        await pg3.goto(URL, wait_until="load", timeout=60000)
        await pg3.wait_for_timeout(1500)
        fab4 = await pg3.evaluate("""() => { const r = document.getElementById('feed-fab-0').getBoundingClientRect();
          return {w: r.width, h: r.height}; }""")
        check("폰: 밥주기 버튼 가로 260·높이 62 이상", fab4["w"] >= 260 and fab4["h"] >= 62, fab4)
        await pg3.screenshot(path=os.path.join(SHOTS, "phone-390.png"))
        await pg3.screenshot(path=os.path.join(SHOTS, "phone-390-top.png"),
                             clip={"x": 0, "y": 0, "width": 390, "height": 560})
        await ctx3.close()

        await b.close()

    ok = sum(1 for _, c, _ in results if c)
    print("\n== %d/%d PASS ==" % (ok, len(results)))
    return 0 if ok == len(results) else 1


raise SystemExit(asyncio.run(main()))
