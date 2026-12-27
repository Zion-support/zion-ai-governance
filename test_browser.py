"""Offline Chromium interaction checks; no checkout or network submission."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent
BASE = "https://ziontechgroup.com"
LOCALES = ("en", "pt", "es", "fr", "de")

def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 800}, reduced_motion="reduce")
    failures = []
    requests = []
    page.on("pageerror", lambda err: failures.append(str(err)))
    page.on("request", lambda req: requests.append(req.url) if req.url.startswith(("http://", "https://")) else None)
    page.route("**/*", lambda route: route.abort() if route.request.url.startswith(("http://", "https://")) else route.continue_())
    page.goto((ROOT / "index.html").as_uri())
    expect(page.locator("html")).to_have_attribute("lang", "en")
    page.keyboard.press("Tab")
    expect(page.locator(".skip")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("#main")).to_be_focused()
    menu = page.get_by_role("button", name="Toggle menu")
    nav = page.get_by_role("navigation", name="Primary")
    if width <= 768:
        expect(nav).to_be_hidden()
        menu.focus()
        page.keyboard.press("Enter")
        expect(menu).to_have_attribute("aria-expanded", "true")
        expect(nav).to_be_visible()
        page.keyboard.press("Tab")
        expect(nav.get_by_role("link", name="Home", exact=True)).to_be_focused()
        page.keyboard.press("Escape")
        expect(nav).to_be_hidden()
        expect(menu).to_have_attribute("aria-expanded", "false")
        expect(menu).to_be_focused()
        page.keyboard.press("Enter")
    else:
        expect(nav).to_be_visible()
    for locale in LOCALES:
        link = nav.locator(f'a[href="{BASE}/{locale}/ai-governance-checklist/"]')
        expect(link).to_be_visible()
        expect(link).to_have_attribute("hreflang", "pt-BR" if locale == "pt" else locale)
    expect(nav.get_by_role("link", name="Free Discovery")).to_have_attribute("href", BASE + "/en/discovery/#dq")
    if width <= 768:
        page.keyboard.press("Escape")
    summary = page.locator("details summary").first
    summary.focus()
    expect(summary).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("details").first).to_have_attribute("open", "")
    page.keyboard.press("Space")
    expect(page.locator("details").first).not_to_have_attribute("open", "")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), f"horizontal overflow at {width}"
    assert not failures, failures
    assert not requests, requests
    page.close()
    print(f"Chromium {width}px: skip, menu, five localized guides, Discovery, FAQ, overflow, offline OK")

with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (200, 390, 1366):
        check(browser, width)
    browser.close()
