import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright

result = {"status": "pending", "scope": "fixed read-only smoke test"}

def probe():
    global result
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, args=["--disable-dev-shm-usage"])
            try:
                page = browser.new_page()
                page.set_content('<input id="test"><button onclick="document.body.dataset.result=document.querySelector(\'#test\').value">Test</button>')
                page.locator("#test").fill("verified-synthetic-value")
                page.get_by_role("button", name="Test").click()
                form_ok = page.locator("body").get_attribute("data-result") == "verified-synthetic-value"
                response = page.goto("https://example.com/", wait_until="domcontentloaded", timeout=30000)
                title = page.title()
                network_ok = bool(response and response.status == 200 and title == "Example Domain")
                result = {"status": "passed" if form_ok and network_ok else "failed",
                          "synthetic_form": form_ok, "external_navigation": network_ok,
                          "http_status": response.status if response else None, "title": title}
            finally:
                browser.close()
    except Exception as exc:
        result = {"status": "failed", "error_type": type(exc).__name__, "error": str(exc)[:400]}
    print("PLAYWRIGHT_PROBE " + json.dumps(result), flush=True)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/health"):
            self.send_error(404)
            return
        body = json.dumps(result).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    threading.Thread(target=probe, daemon=True).start()
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "10000"))), Handler).serve_forever()
