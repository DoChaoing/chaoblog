"""Run against a local build with Playwright and Chrome. Uses a fresh profile."""
import sys
from playwright.sync_api import sync_playwright

origin = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://localhost:4000"
cases = {
    "agent": ("agent-steps", [3, 3, 1], [4, 3, 0]),
    "systems": ("retry-budget", [5, 0, 1], [2, 2, 1]),
    "retrieval": ("retrieval-evidence", [0, 2, 1], [1, 3, 1]),
    "inference": ("kv-budget", [8, 8, 1], [32, 16, 2]),
}


def check_rebench(page):
    page.goto(origin + "/notes/llm-comparison/")
    assert page.locator(".model-note:not([open])").count() == 11
    assert page.locator(".model-map .route").count() == 7
    assert page.locator("#chart-rank svg path").count() == 6
    assert page.locator("#chart-memory svg").count() == 4
    assert page.locator("#chart-cost .delta b").all_text_contents() == ["−81.7%", "+92.2%"]
    page.locator('.model-map a[href="#qwen"]').first.click()
    assert page.locator(".model-note[open] pre").is_visible()
    page.locator(".model-note[open] summary").click()
    assert not page.locator(".model-note pre").is_visible()
    board = page.locator("#rebench")
    labels = board.locator("label").all()
    assert len(labels) == 6
    for label in labels:
        label.click()
        visible = board.locator(".scores:visible")
        assert visible.count() == 1
        assert visible.get_attribute("id") == label.get_attribute("for").replace("lang-", "scores-")
        rows = visible.locator("tbody tr")
        assert rows.count() == 10
        rates = [float(x.rstrip("%")) for x in rows.locator("td:first-of-type").all_text_contents()]
        assert rates == sorted(rates, reverse=True)
        assert visible.evaluate("el => el.scrollWidth <= el.clientWidth")
    board.locator("label[for=lang-java]").click()
    first = board.locator("tbody:visible tr").first
    assert "GPT-6.2 Sol" in first.inner_text()
    assert first.locator("td").all_text_contents() == ["94.9%", "100.0%", "$0.48"]
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def check(page):
    errors = []
    page.set_default_timeout(5000)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    # Capture the requested clipboard text without replacing the user's clipboard.
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: {writeText: async text => { window.copied = text; }}
    });""")
    page.goto(origin + "/")
    page.evaluate("document.fonts.ready")
    faces = page.evaluate("Array.from(document.fonts, f => f.status === 'loaded' && f.family)")
    assert {"Grid", "Type", "Slant", "Angle", "TextSC", "LabMono"} <= set(faces), faces
    for key, (slug, first, second) in cases.items():
        page.locator(f'[data-switch="{key}"]').click()
        panel = page.locator(f"#case-{key}")
        for level, values in enumerate((first, second)):
            panel.locator(f'[data-level="{level}"]').click()
            for field, value in zip(panel.locator(".inputs input, .inputs select").all(), values):
                if field.evaluate("x=>x.tagName") == "SELECT":
                    field.select_option(str(value))
                else:
                    field.fill(str(value))
            assert "挑战完成" in panel.locator(".result-text").inner_text(), (key, values)
        panel.locator("summary").click()
        assert panel.locator(".compare div").is_visible()
        panel.locator(".share").click()
        link = page.evaluate("window.copied")
        assert "level=1#play" in link, link
        panel.locator(".reset").click()
        assert "挑战完成" not in panel.locator(".result-text").inner_text()
        page.goto(link)
        assert panel.is_visible() and "挑战完成" in panel.locator(".result-text").inner_text()
        page.goto(origin + f"/lab/{slug}/")
        assert panel.is_visible()
        code = page.locator("pre code").first
        page.locator(".copy-code").first.click()
        assert page.evaluate("window.copied") == code.text_content()
        page.goto(origin + "/")
    assert "8 / 8" in page.locator(".progress").inner_text()
    for replay in page.locator(".replay").all():
        results = set()
        for label in replay.locator("label").all():
            label.click()
            results.add(replay.locator("[aria-live]").inner_text())
        assert len(results) == replay.locator("label").count()
    page.goto(origin + "/archives/")
    search = page.locator("input[type=search]")
    count = page.locator(".catalog a").count()
    for query, n in [("smolagents", 1), ("xxx-no-matches", 0), ("", count)]:
        search.fill(query)
        assert page.locator(".catalog a:visible").count() == n
    topic = page.locator(".catalog select")
    for key in cases:
        topic.select_option(key)
        rows = page.locator(".catalog a:visible")
        assert rows.count() > 0
        assert rows.evaluate_all("(xs, k) => xs.every(x => x.dataset.tracks.split(' ').includes(k))", key)
        assert rows.locator("strong").first.is_visible()
    search.fill("smolagents")
    assert page.locator(".catalog a:visible").count() == 0
    topic.select_option("agent")
    assert page.locator(".catalog a:visible").count() == 1
    page.locator(".catalog a:visible").click()
    chapter = page.locator(".toc a").first
    chapter.click()
    page.wait_for_selector(".toc a[aria-current=location]")
    assert chapter.get_attribute("aria-current") == "location"
    page.set_viewport_size({"width":390, "height":840})
    page.locator(".outline:not([open]) summary").click()
    chapter.click()
    assert not page.locator(".outline").evaluate("el => el.open")
    assert 0 <= page.locator(".post-content h2[id]").first.bounding_box()["y"] < 100
    long_code = page.locator(".code-wrap:has(.wrap-code:visible)").first
    text = long_code.locator("code").text_content()
    long_code.locator(".wrap-code").click()
    assert long_code.locator("pre").evaluate("el => el.scrollWidth <= el.clientWidth")
    long_code.locator(".copy-code").click()
    assert page.evaluate("window.copied") == text
    check_rebench(page)
    for width in (320, 390, 768, 820, 1280):
        page.set_viewport_size({"width":width, "height":840})
        for path in ["", "lab", "archives", *cases, *["lab/"+x[0] for x in cases.values()]]:
            page.goto(f"{origin}/{path}" + ("/" if path else ""))
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.documentElement.scrollWidth") <= width, (width, path)
            assert page.locator(".mast nav").evaluate("el => el.scrollWidth <= el.clientWidth + 1"), (width, path)
    assert not errors, errors
    print(f"OK: 8 challenges and sharing, 11 fault selections, outline links, code wrap and copy, topic filters, {count} posts, 5 viewport widths.")


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    check(browser.new_page())
    page = browser.new_page(java_script_enabled=False)
    page.goto(origin + "/lab/")
    assert page.locator(".case:visible").count() == 4
    page.goto(origin + "/archives/")
    assert not page.locator(".catalog-tools").is_visible()
    assert page.locator(".catalog a:visible").count() > 0
    page.goto(origin + "/lab/agent-steps/")
    page.locator(".outline summary").click()
    assert page.locator(".toc a").first.is_visible()
    page.set_viewport_size({"width":320, "height":840})
    check_rebench(page)
    print("OK: six SWE-rebench views, including Java and reading without JavaScript.")
    browser.close()
