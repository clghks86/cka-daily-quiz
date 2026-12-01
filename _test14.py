from playwright.sync_api import sync_playwright

URL = "https://clghks86.github.io/cka-daily-quiz/2026-12-02.html"
answers = [1, 2, 0, 3, 1]  # Q1 B, Q2 C, Q3 A, Q4 D, Q5 B

errs, logs = [], []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width":390,"height":844}, device_scale_factor=3,
        user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1",
        is_mobile=True, has_touch=True)
    page = ctx.new_page()
    page.on("console", lambda m: (logs.append((m.type, m.text)), errs.append(m.text) if m.type=="error" else None))
    page.on("pageerror", lambda e: errs.append("pageerror: "+str(e)))
    page.goto(URL, wait_until="load")
    page.wait_for_timeout(500)
    print("viewport", page.evaluate("[innerWidth, innerHeight, document.documentElement.scrollWidth, document.documentElement.clientWidth]"))
    print("overflowX", page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"))
    print("qcount", page.inner_text("#qCount"))

    for i, ans in enumerate(answers, start=1):
        tag = page.inner_text("#qTag")
        opts = page.locator("#opts .opt")
        n = opts.count()
        label = page.locator("#opts .opt").nth(ans).inner_text()[:40].replace("\n"," ")
        opts.nth(ans).click()
        page.wait_for_timeout(250)
        correct = page.locator("#opts .opt.correct").count()
        wrong = page.locator("#opts .opt.wrong").count()
        ex = page.locator(".explain").count()
        why_len = len(page.inner_text(".explain")) if ex else 0
        print(f"Q{i} {tag} opts={n} picked={label} correctMark={correct} wrongMark={wrong} explain={ex} whyLen={why_len}")
        page.locator("#nextBtn").click()
        page.wait_for_timeout(300)

    print("result hidden?", page.locator("#result").is_hidden())
    print("score", page.inner_text("#scoreNum"), page.inner_text("#scoreOf"), page.inner_text("#tScore"))
    print("title", page.inner_text("#resTitle"))
    print("rev count", page.locator("#revList .rev").count())
    print("retryWrong visible?", page.locator("#retryWrong").is_visible())
    page.screenshot(path="/workspace/browser/day14-mobile-result.png", full_page=False)

    # retry all
    page.locator("#retryAll").click()
    page.wait_for_timeout(400)
    print("after retryAll qcount", page.inner_text("#qCount"), "| result hidden", page.locator("#result").is_hidden())
    page.screenshot(path="/workspace/browser/day14-mobile-q1.png", full_page=False)

    # theory accordions + overflow check per section
    page.locator("details.acc summary").nth(1).click()
    page.locator("details.acc summary").nth(2).click()
    page.locator("details.acc summary").nth(3).click()
    page.wait_for_timeout(300)
    print("open accordions", page.locator("details.acc[open]").count())
    print("page overflowX after open", page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth"),
          page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]"))
    page.locator("#theory").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.screenshot(path="/workspace/browser/day14-mobile-theory.png", full_page=False)
    print("console errors:", errs)
    print("console log count", len(logs))
    b.close()
