"""v12.3 검증 — 완료된 미션 2초 꾹 눌러 취소(게이지) · 짧은 탭 취소 방지 · 고스트 클릭 방지.

실행:
  python3 tools/verify_v123.py http://127.0.0.1:8811/index.html        (로컬)
  python3 tools/verify_v123.py --live                                  (GitHub Pages 라이브)

시트 동기화 요청은 모두 가로채(모킹) 실제 구글 시트에 아무것도 쓰지 않습니다.
"""
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.abspath(os.environ.get("V123_SHOTS", os.path.join(ROOT, "..", "shots")))
os.makedirs(SHOTS, exist_ok=True)

LIVE_URL = "https://wjoehasa-eng.github.io/pokemon-routine/index.html"
if "--live" in sys.argv:
    URL = LIVE_URL
    MODE = "live"
else:
    URL = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8811/index.html")
    MODE = "local"

results = []
shot_paths = []


def check(name, cond, detail=""):
    ok = bool(cond)
    results.append((name, ok, detail))
    print(("PASS " if ok else "FAIL ") + name + (" | " + str(detail) if detail != "" else ""))


async def open_page(browser, w, h, tag, mobile=False):
    ctx = await browser.new_context(
        viewport={"width": w, "height": h}, has_touch=True, is_mobile=mobile,
        device_scale_factor=1, service_workers="block")
    pg = await ctx.new_page()
    errors, failed, mocked = [], [], []

    async def guard(route):
        url = route.request.url
        if ("script.google.com" in url or "googleusercontent.com" in url
                or "docs.google.com" in url or "sheets.googleapis.com" in url):
            mocked.append(route.request.method + " " + url[:90])
            await route.fulfill(status=200, body="{}", content_type="application/json")
            return
        await route.continue_()

    await pg.route("**/*", guard)
    pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    pg.on("console", lambda m: errors.append("console." + m.type + ": " + m.text) if m.type == "error" else None)
    pg.on("requestfailed", lambda r: failed.append(r.method + " " + r.url[:110] + " :: " + str(r.failure)))
    pg.on("response", lambda r: failed.append(str(r.status) + " " + r.url[:110]) if r.status >= 400 else None)

    await pg.goto(URL, wait_until="load", timeout=60000)
    await pg.wait_for_timeout(1400)
    return ctx, pg, errors, failed, mocked


async def seed(pg):
    info = await pg.evaluate("""() => {
      appData.sheetsSyncUrl = '';
      const p = appData.profiles[0];
      p.partnerId = 'tyranno'; p.growthLevel = 20; p.exp = 60; p.berries = 5;
      p.quests.forEach((q, i) => { q.completed = (i === 1 || i === 2); q.at = Date.now(); });
      p.stateAt = Date.now() - 6000; p.levelAt = p.stateAt; p.questsAt = p.stateAt;
      appData.updatedAt = Date.now() - 6000;
      saveData(true, true);
      renderBothProfiles();
      return {ids: p.quests.map(q => q.id), exps: p.quests.map(q => q.exp),
              done: p.quests.filter(q => q.completed).length, exp: p.exp, lv: p.growthLevel};
    }""")
    await pg.wait_for_timeout(250)
    return info


async def card_info(pg, qid, pid=0):
    await pg.evaluate("""({pid, qid}) => {
      const el = document.querySelector(`#quest-list-${pid} .quest-card[data-qid="${qid}"]`);
      if (el) el.scrollIntoView({block: 'center', inline: 'center'});
    }""", {"pid": pid, "qid": qid})
    await pg.wait_for_timeout(360)
    return await pg.evaluate("""({pid, qid}) => {
      const el = document.querySelector(`#quest-list-${pid} .quest-card[data-qid="${qid}"]`);
      if (!el) return null;
      const r = el.getBoundingClientRect();
      const x = r.x + r.width / 2, y = r.y + r.height / 2;
      const hit = document.elementFromPoint(x, y);
      const hc = hit && hit.closest ? hit.closest('.quest-card') : null;
      return {x, y, w: r.width, h: r.height, hitOk: hc === el,
              inView: r.top >= 0 && r.left >= 0 && r.bottom <= innerHeight + 1 && r.right <= innerWidth + 1};
    }""", {"pid": pid, "qid": qid})


async def qstate(pg, qid, pid=0):
    return await pg.evaluate("""({pid, qid}) => {
      const p = appData.profiles[pid];
      const q = p.quests.find(x => x.id === qid);
      const el = document.querySelector(`#quest-list-${pid} .quest-card[data-qid="${qid}"]`);
      const fill = el && el.querySelector('.lp-fill');
      const bar = el && el.querySelector('.lp-bar-fill');
      const cs = el ? getComputedStyle(el) : null;
      return {done: !!(q && q.completed), exp: p.exp, lv: p.growthLevel, berries: p.berries,
              cls: el ? el.className : null,
              holding: !!(el && el.classList.contains('lp-holding')),
              fillW: fill ? fill.style.width : null,
              fillPx: fill ? fill.getBoundingClientRect().width : 0,
              cardW: el ? el.getBoundingClientRect().width : 0,
              userSelect: cs ? cs.userSelect : null,
              webkitUserSelect: cs ? (cs.getPropertyValue('-webkit-user-select') || cs.webkitUserSelect) : null,
              touchCallout: cs ? cs.getPropertyValue('-webkit-touch-callout') : null};
    }""", {"pid": pid, "qid": qid})


class Touch:
    def __init__(self, cdp):
        self.cdp = cdp

    async def start(self, x, y):
        await self.cdp.send("Input.dispatchTouchEvent", {
            "type": "touchStart",
            "touchPoints": [{"x": x, "y": y, "id": 1, "radiusX": 6, "radiusY": 6, "force": 1}]})

    async def move(self, x, y):
        await self.cdp.send("Input.dispatchTouchEvent", {
            "type": "touchMove", "touchPoints": [{"x": x, "y": y, "id": 1}]})

    async def end(self):
        await self.cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


async def run_touch_viewport(browser, w, h, tag, mobile=False, primary_shot=False):
    print(f"\n===== [{tag}] {w}x{h} =====")
    ctx, pg, errors, failed, mocked = await open_page(browser, w, h, tag, mobile=mobile)
    cdp = await ctx.new_cdp_session(pg)
    touch = Touch(cdp)

    ver = (await pg.inner_text("#app-version-chip")).strip()
    check(f"[{tag}] 버전 표기 v12.3", ver == "v12.3", ver)

    info = await seed(pg)
    q_un, q_done, q_done2 = info["ids"][0], info["ids"][1], info["ids"][2]
    exp_un = info["exps"][0]
    exp_done = info["exps"][1]

    cs = await qstate(pg, q_done)
    raw_html = await pg.evaluate("async () => await (await fetch(location.href)).text()")
    callout_css = ('-webkit-touch-callout: none' in raw_html) and ('-webkit-user-select: none' in raw_html)
    check(f"[{tag}] 사파리 길게 누르기 방지 CSS", cs["userSelect"] == "none"
          and cs["webkitUserSelect"] == "none" and callout_css,
          {"userSelect": cs["userSelect"], "webkitUserSelect": cs["webkitUserSelect"],
           "touchCalloutCssInSource": callout_css})

    # ---------- 1) 미완료 미션 1회 탭 → 즉시 완료 ----------
    before = await qstate(pg, q_un)
    b = await card_info(pg, q_un)
    check(f"[{tag}] 미완료 카드 준비", bool(b and b["hitOk"] and b["inView"]), b)
    await pg.touchscreen.tap(b["x"], b["y"])
    await pg.wait_for_timeout(320)
    after = await qstate(pg, q_un)
    check(f"[{tag}] 1) 미완료 1회 탭 → 즉시 완료",
          after["done"] and not before["done"] and after["exp"] >= before["exp"] + exp_un
          and after["berries"] >= before["berries"] + 1,
          {"before": before["done"], "after": after["done"], "exp": (before["exp"], after["exp"], exp_un),
           "berries": (before["berries"], after["berries"])})

    # ---------- 2) 완료 미션 1회 짧은 탭 → 취소되지 않음 ----------
    b = await card_info(pg, q_done)
    check(f"[{tag}] 완료 카드 준비", bool(b and b["hitOk"] and b["inView"]), b)
    before = await qstate(pg, q_done)
    await pg.touchscreen.tap(b["x"], b["y"])
    await pg.wait_for_timeout(350)
    after = await qstate(pg, q_done)
    check(f"[{tag}] 2) 완료 미션 짧은 탭 → 취소 안 됨(완료 유지)",
          before["done"] and after["done"] and after["exp"] == before["exp"] and after["berries"] == before["berries"]
          and not after["holding"] and after["fillPx"] == 0,
          {"done": (before["done"], after["done"]), "exp": (before["exp"], after["exp"]), "cls": after["cls"]})

    # ---------- 3) 0.8초 홀드 후 해제 → 게이지 초기화, 완료 유지 ----------
    b = await card_info(pg, q_done)
    before = await qstate(pg, q_done)
    await touch.start(b["x"], b["y"])
    await pg.wait_for_timeout(430)
    mid = await qstate(pg, q_done)
    await pg.wait_for_timeout(370)   # 총 ~0.8초
    await touch.end()
    await pg.wait_for_timeout(280)
    after = await qstate(pg, q_done)
    check(f"[{tag}] 3a) 0.43초 홀드 중 게이지 표시",
          mid["holding"] and mid["fillPx"] > 5 and mid["fillPx"] < mid["cardW"] * 0.45,
          {"holding": mid["holding"], "fillW": mid["fillW"], "px": round(mid["fillPx"], 1), "cardW": round(mid["cardW"], 1)})
    check(f"[{tag}] 3b) 0.8초 홀드 후 해제 → 게이지 초기화·완료 유지",
          before["done"] and after["done"] and not after["holding"] and after["fillPx"] == 0
          and after["exp"] == before["exp"],
          {"done": after["done"], "holding": after["holding"], "fillW": after["fillW"], "cls": after["cls"]})

    # ---------- 4) 2초 이상 홀드 → 게이지 차오르며 취소, 해제 후에도 유지 ----------
    b = await card_info(pg, q_done)
    before = await qstate(pg, q_done)
    await touch.start(b["x"], b["y"])
    await pg.wait_for_timeout(1000)
    mid = await qstate(pg, q_done)
    shot1 = os.path.join(SHOTS, f"v123-{tag}-gauge.png")
    await pg.screenshot(path=shot1)
    shot_paths.append(shot1)
    mid_frac = (mid["fillPx"] / mid["cardW"]) if mid["cardW"] else 0
    check(f"[{tag}] 4a) 1초 시점 게이지 ~50% 차오름",
          mid["holding"] and mid["done"] and 0.35 <= mid_frac <= 0.62,
          {"holding": mid["holding"], "done": mid["done"], "fillW": mid["fillW"], "frac": round(mid_frac, 3)})
    await pg.wait_for_timeout(1120)   # 총 ~2.12초
    mid2 = await qstate(pg, q_done)
    check(f"[{tag}] 4b) 2초 경과 → 취소 실행(손 떼기 전)",
          (not mid2["done"]) and mid2["exp"] == before["exp"] - exp_done
          and mid2["berries"] == before["berries"] - 1 and mid2["lv"] == before["lv"] and not mid2["holding"],
          {"done": mid2["done"], "exp": (before["exp"], mid2["exp"]), "berries": (before["berries"], mid2["berries"]),
           "lv": (before["lv"], mid2["lv"]), "cls": mid2["cls"]})
    await touch.end()
    await pg.wait_for_timeout(300)
    after_release = await qstate(pg, q_done)
    # 고스트 클릭 시뮬레이션: 해제 직후 같은 카드에 click 이벤트가 와도 다시 완료되지 않아야 함
    await pg.evaluate("""(qid) => {
      const el = document.querySelector(`#quest-list-0 .quest-card[data-qid="${qid}"]`);
      if (el) el.click();
    }""", q_done)
    await pg.wait_for_timeout(250)
    after_ghost = await qstate(pg, q_done)
    check(f"[{tag}] 4c) 손 뗀 뒤·직후 click에도 미완료 유지(재완료 버그 없음)",
          (not after_release["done"]) and (not after_ghost["done"]) and after_ghost["exp"] == mid2["exp"],
          {"afterRelease": after_release["done"], "afterGhostClick": after_ghost["done"], "exp": after_ghost["exp"]})

    shot2 = os.path.join(SHOTS, f"v123-{tag}-after-cancel.png")
    await pg.screenshot(path=shot2)
    shot_paths.append(shot2)

    # 쿨다운(1.2초) 뒤에는 평소처럼 1회 탭으로 다시 완료 가능
    await pg.wait_for_timeout(1500)
    b = await card_info(pg, q_done)
    await pg.touchscreen.tap(b["x"], b["y"])
    await pg.wait_for_timeout(300)
    redo = await qstate(pg, q_done)
    check(f"[{tag}] 4d) 쿨다운 이후 1회 탭 → 정상 재완료",
          redo["done"] and redo["exp"] >= mid2["exp"] + exp_done and redo["berries"] >= mid2["berries"] + 1,
          {"done": redo["done"], "exp": (mid2["exp"], redo["exp"], exp_done),
           "berries": (mid2["berries"], redo["berries"])})

    # ---------- 5) 꾹 누르다 10px 이상 움직이면 게이지 즉시 초기화(취소 안 됨) ----------
    b = await card_info(pg, q_done2)
    before = await qstate(pg, q_done2)
    await touch.start(b["x"], b["y"])
    await pg.wait_for_timeout(500)
    mid = await qstate(pg, q_done2)
    await touch.move(b["x"] + 16, b["y"])
    await pg.wait_for_timeout(140)
    moved = await qstate(pg, q_done2)
    await pg.wait_for_timeout(2300)   # 게이지가 취소됐다면 2초를 넘겨도 취소되지 않아야 함
    still = await qstate(pg, q_done2)
    await touch.end()
    await pg.wait_for_timeout(250)
    after = await qstate(pg, q_done2)
    check(f"[{tag}] 5) 꾹 누르다 16px 이동 → 게이지 초기화·2초 지나도 완료 유지",
          mid["holding"] and before["done"] and not moved["holding"] and moved["fillPx"] == 0
          and still["done"] and after["done"] and after["exp"] == before["exp"],
          {"midHolding": mid["holding"], "movedHolding": moved["holding"], "stillDone": still["done"],
           "afterDone": after["done"], "cls": after["cls"]})

    check(f"[{tag}] 콘솔/페이지 에러 0건", len(errors) == 0, errors[:4])
    check(f"[{tag}] 실패한 네트워크 요청 0건", len(failed) == 0, failed[:4])
    print(f"[{tag}] 시트 동기화 모킹 요청 수: {len(mocked)}")
    await ctx.close()


async def run_mouse_desktop(browser):
    print("\n===== [desktop-mouse] 1280x800 =====")
    ctx = await browser.new_context(viewport={"width": 1280, "height": 800}, has_touch=False,
                                    service_workers="block")
    pg = await ctx.new_page()
    errors, failed, mocked = [], [], []

    async def guard(route):
        url = route.request.url
        if "script.google.com" in url or "googleusercontent.com" in url or "docs.google.com" in url:
            mocked.append(url[:90])
            await route.fulfill(status=200, body="{}", content_type="application/json")
            return
        await route.continue_()

    await pg.route("**/*", guard)
    pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    pg.on("console", lambda m: errors.append("console." + m.type + ": " + m.text) if m.type == "error" else None)
    pg.on("requestfailed", lambda r: failed.append(r.method + " " + r.url[:110]))
    pg.on("response", lambda r: failed.append(str(r.status) + " " + r.url[:110]) if r.status >= 400 else None)
    await pg.goto(URL, wait_until="load", timeout=60000)
    await pg.wait_for_timeout(1400)
    info = await seed(pg)
    q_done = info["ids"][1]
    exp_done = info["exps"][1]
    b = await card_info(pg, q_done)
    before = await qstate(pg, q_done)

    # 짧은 클릭 → 취소 안 됨
    await pg.mouse.click(b["x"], b["y"])
    await pg.wait_for_timeout(300)
    s1 = await qstate(pg, q_done)
    check("[desktop] 완료 미션 마우스 짧은 클릭 → 취소 안 됨", before["done"] and s1["done"] and s1["exp"] == before["exp"], s1["cls"])

    # 0.8초 클릭 유지 후 해제 → 그대로
    await pg.mouse.move(b["x"], b["y"])
    await pg.mouse.down()
    await pg.wait_for_timeout(800)
    await pg.mouse.up()
    await pg.wait_for_timeout(250)
    s2 = await qstate(pg, q_done)
    check("[desktop] 마우스 0.8초 누름 후 해제 → 완료 유지·게이지 초기화",
          s2["done"] and not s2["holding"] and s2["fillPx"] == 0, s2["cls"])

    # 2초 이상 누르면 취소
    await pg.mouse.move(b["x"], b["y"])
    await pg.mouse.down()
    await pg.wait_for_timeout(1000)
    mid = await qstate(pg, q_done)
    await pg.wait_for_timeout(1150)
    mid2 = await qstate(pg, q_done)
    await pg.mouse.up()
    await pg.wait_for_timeout(300)
    after = await qstate(pg, q_done)
    check("[desktop] 마우스 2초 꾹 누르기 → 게이지 차오르고 취소·유지",
          mid["holding"] and (not mid2["done"]) and (not after["done"])
          and after["exp"] == before["exp"] - exp_done and not after["holding"],
          {"holding": mid["holding"], "done": (mid["done"], mid2["done"], after["done"]), "fillW": mid["fillW"]})

    check("[desktop] 콘솔/페이지 에러 0건", len(errors) == 0, errors[:4])
    check("[desktop] 실패한 네트워크 요청 0건", len(failed) == 0, failed[:4])
    await ctx.close()


async def main():
    print("URL:", URL, "| MODE:", MODE)
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        await run_touch_viewport(b, 390, 844, "mobile", mobile=True)
        await run_touch_viewport(b, 1180, 820, "ipad")
        await run_mouse_desktop(b)
        await b.close()

    ok = sum(1 for _, c, _ in results if c)
    print("\n== %d/%d PASS ==" % (ok, len(results)))
    print("SHOTS:")
    for p in shot_paths:
        print("  " + p)
    return 0 if ok == len(results) else 1


raise SystemExit(asyncio.run(main()))
