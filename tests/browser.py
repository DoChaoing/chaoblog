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
    for width in (320, 390, 768, 820, 1280):
        page.set_viewport_size({"width":width, "height":840})
        for path in ["", "lab", "archives", *cases, *["lab/"+x[0] for x in cases.values()]]:
            page.goto(f"{origin}/{path}" + ("/" if path else ""))
            page.evaluate("document.fonts.ready")
            assert page.evaluate("document.documentElement.scrollWidth") <= width, (width, path)
    assert not errors, errors
    print(f"OK: 8 challenges and sharing, 11 fault selections, code copy, {count} posts, 5 viewport widths.")


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    check(browser.new_page())
    page = browser.new_page(java_script_enabled=False)
    page.goto(origin + "/lab/")
    assert page.locator(".case:visible").count() == 4
    browser.close()
