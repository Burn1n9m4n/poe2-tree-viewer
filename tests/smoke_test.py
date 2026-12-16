"""Smoke test for the tree viewer: loads docs/ in a headless browser and checks the basics.

Run locally:
  pip install playwright && python -m playwright install chromium
  python tests/smoke_test.py

It serves docs/ on a local port, so it never touches the live site.
Exits with code 1 if any check fails. Runs on every pull request (.github/workflows/pr-check.yml).
"""
import http.server
import json
import os
import socketserver
import sys
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
FIXTURES = os.path.join(ROOT, "tests", "fixtures")

# Share links saved from the live site, with the point counts each stage should show.
# Counts are [main tree, Set 1, Set 2, ascendancy], as shown in the top bar.
SHARE_LINKS = {
    "format6-guythatdies-3-stages.hash": [["17", "0", "0", "0"], ["59", "15", "15", "4"], ["71", "24", "24", "6"]],
    "format5-crimson-1-stage.hash": [["71", "14", "14", "6"]],
    "legacy-json-v2.hash": None,  # older link format: only checks that it loads without errors
}

failures = []


def check(ok, what):
    print(("PASS  " if ok else "FAIL  ") + what)
    if not ok:
        failures.append(what)


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=DOCS, **k)

        def log_message(self, *a):
            pass

    srv = socketserver.TCPServer(("127.0.0.1", 0), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def points(pg):
    return [pg.inner_text(s) for s in ("#pm", "#pw1", "#pw2", "#pa")]


def main():
    srv, port = serve()
    base = f"http://127.0.0.1:{port}/index.html"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1400, "height": 900}, accept_downloads=True)
        # Fonts come from Google; block them so the test doesn't depend on outside sites.
        ctx.route("**/fonts.googleapis.com/**", lambda r: r.abort())
        ctx.route("**/fonts.gstatic.com/**", lambda r: r.abort())
        pg = ctx.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))

        # 1. The page loads and the tree data arrives.
        pg.goto(base)
        pg.wait_for_function("document.querySelector('#cls') && document.querySelector('#cls').options.length > 0", timeout=20000)
        check(pg.locator("#cls option").count() >= 8, "class list filled from tree.json")
        check(pg.locator("#dlSkill option").count() > 100, "gem list filled from gems.json")
        check(not errors, "no JavaScript errors on load" + (f": {errors}" if errors else ""))

        # 2. Saved share links still load with the right point counts.
        for name, expected in SHARE_LINKS.items():
            errors.clear()
            code = open(os.path.join(FIXTURES, name)).read().strip()
            pg.goto("about:blank")
            pg.goto(base + code)
            pg.wait_for_timeout(1500)
            check(not errors, f"{name}: loads without errors" + (f": {errors}" if errors else ""))
            if expected:
                tabs = pg.locator("#stages .tab").count()
                check(tabs == len(expected), f"{name}: {len(expected)} stage(s), found {tabs}")
                for k, want in enumerate(expected):
                    if tabs > 1:
                        pg.click(f'#stages .tab[data-k="{k}"]')
                        pg.wait_for_timeout(150)
                    got = points(pg)
                    check(got == want, f"{name}: stage {k + 1} points {want}, found {got}")

        # 3. A share link survives a round trip: make a new link, open it, same counts on every stage.
        def all_stages():
            out = []
            for k in range(pg.locator("#stages .tab").count()):
                pg.click(f'#stages .tab[data-k="{k}"]')
                pg.wait_for_timeout(150)
                out.append(points(pg))
            pg.click('#stages .tab[data-k="0"]')
            return out

        pg.goto("about:blank")
        pg.goto(base + open(os.path.join(FIXTURES, "format6-guythatdies-3-stages.hash")).read().strip())
        pg.wait_for_timeout(1500)
        before = all_stages()
        link = pg.evaluate("shareURL()")
        pg.goto("about:blank")
        pg.goto(link)
        pg.wait_for_timeout(1500)
        after = all_stages()
        check(after == before, f"share link round trip keeps every stage's points {before}, found {after}")

        # 4. Sidebar tabs: each tab shows only its own panel.
        tabs = ["summary", "gems", "builds", "view", "about"]
        for t in tabs:
            pg.click(f"#tab-{t}")
            shown = [x for x in tabs if pg.is_visible(f"#panel-{x}")]
            check(shown == [t], f"tab {t} shows only its panel, found {shown}")

        # 5. The .build export is valid JSON with passives and skills.
        errors.clear()
        pg.click("#tab-builds")
        with pg.expect_download() as dl:
            pg.click("#bfile")
        build = json.load(open(dl.value.path()))
        check(isinstance(build.get("passives"), list) and len(build["passives"]) > 50, ".build export has passives")
        check(isinstance(build.get("skills"), list) and len(build["skills"]) > 0, ".build export has skills")
        check(not errors, "no JavaScript errors during export")

        browser.close()
    srv.shutdown()
    print()
    if failures:
        print(f"{len(failures)} check(s) failed")
        sys.exit(1)
    print("All checks passed")


if __name__ == "__main__":
    main()
