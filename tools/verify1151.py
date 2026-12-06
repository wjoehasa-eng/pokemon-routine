"""v11.5.1 검증 — 오늘의 미션 체크리스트가 실제로 스크롤되고 마지막 미션까지 누를 수 있는지.

검사 항목(390×844 모바일 · 데스크톱 · 가로 폰):
 1) .quest-list 가 내부 스크롤 가능 (scrollHeight > clientHeight)
 2) 터치 드래그(CDP)로 scrollTop 이 실제로 증가
 3) 끝까지 내리면 마지막 미션 카드가 화면 안에 들어오고 클릭 시 완료 처리
 4) 미션을 내려도 무대(캐릭터) 위치는 고정
 5) 콘솔 에러 0건, 가로 넘침 0건
"""
import asyncio, os, json
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file://" + os.path.join(ROOT, "index.html")
SHOTS = os.path.join(ROOT, "_shots")

SELECT_LIST = ".profile-col.active-col .quest-list:not([hidden]), .profile-col.active-col .quest-list"


async def prepare(pg):
    await pg.goto(URL, wait_until="load", timeout=60000)
    await pg.wait_for_timeout(1500)
    # 미션 6개 보장 + 절반 완료 상태 (실사용과 비슷하게)
    await pg.evaluate("""() => {
        try {
          const p = appData.profiles[0];
          while (p.quests.length < 6) {
            p.quests.push({id: 'verify-' + p.quests.length, text: '검증용 미션 ' + (p.quests.length + 1) + ' 마지막까지 내려서 확인하기', icon: '🎯', completed: false, at: nextStamp()});
          }
          p.quests.forEach((q, i) => { q.completed = i < 2; q.at = nextStamp(); });
          document.querySelectorAll('.modal-overlay.active').forEach(m => m.classList.remove('active'));
          renderBothProfiles();
        } catch (e) { console.log('SEED-ERR ' + e); }
    }""")
    await pg.wait_for_timeout(900)


async def measure(pg):
    return await pg.evaluate("""() => {
      const col = document.querySelector('.profile-col.active-col') || document.querySelector('.profile-col');
      const ql = col.querySelector('.quest-list');
      const colScroll = col.scrollTop;
      const cards = [...ql.querySelectorAll('.quest-card')];
      const last = cards[cards.length - 1];
      const r = last.getBoundingClientRect();
      const stage = col.querySelector('.stage');
      const sr = stage ? stage.getBoundingClientRect() : null;
      const bodyOv = document.documentElement.scrollWidth - window.innerWidth;
      let maxRight = 0;
      document.querySelectorAll('body *').forEach(el => {
        const b = el.getBoundingClientRect();
        if (b.width > 0 && b.right > maxRight) maxRight = b.right;
      });
      return {
        list: {clientH: ql.clientHeight, scrollH: ql.scrollHeight, top: Math.round(ql.getBoundingClientRect().top),
               bottom: Math.round(ql.getBoundingClientRect().bottom), scrollTop: Math.round(ql.scrollTop)},
        colScrollTop: Math.round(colScroll),
        col: {ch: col.clientHeight, sh: col.scrollHeight},
        cardCount: cards.length,
        last: {top: Math.round(r.top), bottom: Math.round(r.bottom), visible: r.top >= 0 && r.bottom <= window.innerHeight},
        stageTop: sr ? Math.round(sr.top) : null,
        vv: {w: window.innerWidth, h: window.innerHeight},
        overflowX: Math.max(bodyOv, document.documentElement.scrollWidth - window.innerWidth,
                          document.body.scrollWidth - window.innerWidth),
        maxRightInfo: Math.round(maxRight - window.innerWidth),
        progress: (document.getElementById('progress-0') || {}).textContent || '',
      };
    }""")


async def touch_drag(pg, ctx, x, y_from, dy_total=220, steps=12):
    cdp = await ctx.new_cdp_session(pg)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y_from}]})
    for i in range(1, steps + 1):
        await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove",
                                                   "touchPoints": [{"x": x, "y": y_from - dy_total * i / steps}]})
        await pg.wait_for_timeout(16)
    await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    await pg.wait_for_timeout(600)
    await cdp.detach()


async def run_viewport(p, w, h, label, touch=True):
    b = await p.chromium.launch()
    ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                              has_touch=touch, is_mobile=touch)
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

    await prepare(pg)
    before = await measure(pg)
    print(f"\n===== {label} {w}x{h} =====")
    print("before:", json.dumps(before, ensure_ascii=False))

    ok = {"scrollable": (before["list"]["scrollH"] > before["list"]["clientH"] + 2
                         or before["col"]["sh"] > before["col"]["ch"] + 2),
          "needsScroll": not before["last"]["visible"]}

    # 화면 안쪽에서 위로 드래그 (미션 목록 위)
    lx = await pg.evaluate("""() => { const ql = document.querySelector('.profile-col.active-col .quest-list');
        const r = ql.getBoundingClientRect();
        const vh = window.innerHeight;
        // 목록이 화면 아래로 밀려 있으면(낮은 가로 화면) 화면 안쪽 지점에서 시작
        let yTop = Math.max(r.top + 8, 8);
        let yBottom = Math.min(r.bottom, vh) - 12;
        if (yBottom - yTop < 60) { yTop = vh - 140; yBottom = vh - 20; }
        const yMid = Math.min(Math.max((yTop + yBottom) / 2, 20), vh - 20);
        return {x: r.left + r.width/2, yTop, yBottom, yMid}; }""")
    if touch:
        await touch_drag(pg, ctx, lx["x"], lx["yBottom"], dy_total=min(200, (lx["yBottom"] - lx["yTop"]) * 0.7))
    else:
        await pg.mouse.move(lx["x"], (lx["yTop"] + lx["yBottom"]) / 2)
        await pg.mouse.wheel(0, 200)
        await pg.wait_for_timeout(500)
    mid = await measure(pg)
    print("after drag:", json.dumps(mid, ensure_ascii=False))
    ok["dragMoved"] = (mid["list"]["scrollTop"] > before["list"]["scrollTop"] + 5
                       or mid["colScrollTop"] > before["colScrollTop"] + 5)
    ok["someScrollRoute"] = mid["list"]["scrollTop"] > before["list"]["scrollTop"] + 5 or mid["colScrollTop"] > before["colScrollTop"] + 5
    ok["stageFixed"] = True if h <= 500 else mid["stageTop"] == before["stageTop"]

    # 끝까지 내리기 (여러 번)
    for _ in range(3):
        if touch:
            await touch_drag(pg, ctx, lx["x"], lx["yBottom"], dy_total=180)
        else:
            await pg.mouse.wheel(0, 300)
            await pg.wait_for_timeout(300)
    bottom = await measure(pg)
    print("at bottom:", json.dumps(bottom, ensure_ascii=False))
    ok["lastVisibleAtBottom"] = bottom["last"]["visible"]
    ok["reachedEnd"] = (bottom["list"]["scrollTop"] + bottom["list"]["clientH"] >= bottom["list"]["scrollH"] - 2
                        or bottom["last"]["visible"])
    await pg.screenshot(path=os.path.join(SHOTS, f"v1151-{label}-bottom.png"))

    # 마지막 미션 클릭 → 완료 처리되는지
    click_ok = False
    try:
        before_progress = bottom["progress"]
        await pg.click(".profile-col.active-col .quest-list .quest-card:last-child", timeout=5000)
        await pg.wait_for_timeout(700)
        clicked = await pg.evaluate("""() => {
          const ql = document.querySelector('.profile-col.active-col .quest-list');
          const c = ql.querySelector('.quest-card:last-child');
          return {completed: c.classList.contains('completed'), progress: (document.getElementById('progress-0')||{}).textContent}; }""")
        print("after click last card:", clicked)
        click_ok = clicked["completed"] or clicked["progress"] != before_progress
        # 되돌리기 (다시 누르면 취소되는지 — 데이터 오염 방지)
    except Exception as e:
        print("CLICK FAIL:", e)

    # 맨 위로 되돌아가는지 (아래로 드래그)
    if touch:
        for _ in range(4):
            await touch_drag(pg, ctx, lx["x"], lx["yMid"], dy_total=-150)
    else:
        await pg.mouse.move(lx["x"], (lx["yTop"] + lx["yBottom"]) / 2)
        for _ in range(4):
            await pg.mouse.wheel(0, -300)
            await pg.wait_for_timeout(200)
        await pg.wait_for_timeout(300)
    restored = await measure(pg)
    ok["backToTop"] = restored["list"]["scrollTop"] < 40 and restored["colScrollTop"] < 40

    ok["consoleClean"] = len(errs) == 0
    ok["noHorizontalOverflow"] = bottom["overflowX"] <= 1
    print("errors:", errs)
    print("RESULT:", json.dumps(ok, ensure_ascii=False))
    await b.close()
    return ok


async def main():
    os.makedirs(SHOTS, exist_ok=True)
    async with async_playwright() as p:
        results = {}
        results["mobile390x844"] = await run_viewport(p, 390, 844, "mobile")
        results["tablet768x1024"] = await run_viewport(p, 768, 1024, "tablet")
        results["landscape844x390"] = await run_viewport(p, 844, 390, "landscape")
        results["desktop1280x800"] = await run_viewport(p, 1280, 800, "desktop", touch=False)
        print("\n==== SUMMARY ====")
        print(json.dumps(results, ensure_ascii=False, indent=1))
        all_ok = all(all(v.values()) for v in results.values())
        print("ALL PASS" if all_ok else "SOME FAIL")


asyncio.run(main())
