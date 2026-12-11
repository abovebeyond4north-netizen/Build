"""Inspect public registration pages. No values are entered or forms submitted."""
import argparse
import json
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("urls", nargs="+")
    parser.add_argument("--allow-host", action="append", required=True)
    args = parser.parse_args()
    allowed = set(args.allow_host)
    for url in args.urls:
        u = urlsplit(url)
        if u.scheme != "https" or u.hostname not in allowed or u.username or u.password or u.port not in (None, 443):
            parser.error("URLs must use HTTPS and explicitly allowed hosts")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            for url in args.urls:
                context = browser.new_context(service_workers="block")
                def route_request(route):
                    req = route.request
                    u = urlsplit(req.url)
                    if req.method in ("GET", "HEAD") and u.scheme == "https" and u.hostname in allowed and u.port in (None,443) and not u.username and not u.password:
                        route.continue_()
                    else:
                        route.abort()
                context.route("**/*", route_request)
                page = context.new_page()
                try:
                    response = page.goto(url, wait_until="domcontentloaded", timeout=20000)
                    page.wait_for_timeout(1500)
                    fields = page.locator("input:not([type=hidden]),select,textarea").evaluate_all("""els => els.filter(e => e.getClientRects().length).map(e => ({type:e.type,name:e.name,required:e.required,label:[...(e.labels || [])].map(l=>l.innerText).join(' ').slice(0,120),placeholder:e.placeholder})).slice(0,60)""")
                    print(json.dumps({"requested":url,"final":page.url,"status":response.status if response else None,"title":page.title(),"fields":fields}))
                except Exception as exc:
                    print(json.dumps({"requested":url,"error":str(exc)[:400]}))
                finally:
                    context.close()
        finally:
            browser.close()

if __name__ == "__main__":
    main()
