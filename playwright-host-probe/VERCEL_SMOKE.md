# Vercel Sandbox smoke test

Verified using a dedicated Hobby project, a nonpersistent Ubuntu 26.04.1 sandbox, 1 vCPU, 2048 MB RAM, 300000 ms timeout, and no exposed ports. No user information or real submissions.

## Setup
Use an explicitly authorized sandbox and a custom outbound allowlist for example.com, pypi.org, files.pythonhosted.org, cdn.playwright.dev, storage.googleapis.com, archive.ubuntu.com and security.ubuntu.com. Add only documented dependency hosts if required.

```bash
set -e
python3 -m pip install --disable-pip-version-check --target /tmp/pw playwright==1.66.0
export PYTHONPATH=/tmp/pw
python3 -m playwright install --only-shell chromium
sudo sed -i 's|http://archive.ubuntu.com|https://archive.ubuntu.com|g;s|http://security.ubuntu.com|https://security.ubuntu.com|g' /etc/apt/sources.list.d/ubuntu.sources
sudo apt-get -qq -o Acquire::Retries=0 -o Acquire::https::Timeout=15 update
sudo apt-get -qq install -y --no-install-recommends libglib2.0-0t64 libnspr4 libnss3 libatk1.0-0t64 libatk-bridge2.0-0t64 libdbus-1-3 libx11-6 libxcomposite1 libxdamage1 libxext6 libxfixes3 libxrandr2 libgbm1 libxcb1 libxkbcommon0 libasound2t64 libatspi2.0-0t64 fonts-liberation
python3 - <<'PY'
import json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page()
    page.set_content('<input id="test"><button onclick="document.body.dataset.result=document.querySelector(\'#test\').value">Test</button>')
    page.locator("#test").fill("verified-synthetic-value")
    page.get_by_role("button",name="Test").click()
    form=page.locator("body").get_attribute("data-result")=="verified-synthetic-value"
    response=page.goto("https://example.com/",wait_until="domcontentloaded",timeout=20000)
    print(json.dumps({"form":form,"http":response.status,"title":page.title(),"browser_version":browser.version}))
    assert form and response.status==200 and page.title()=="Example Domain"
    browser.close()
PY
```

## Observed result
```json
{"form":true,"http":200,"title":"Example Domain","browser_version":"160.0.8195.19"}
```

The initial Playwright 1.51.0 installation did not support Ubuntu 26.04.1. Version 1.66.0 downloaded successfully after adding its official Chrome download host to the test allowlist. Missing OS libraries were installed through official HTTPS Ubuntu repositories.

The provider confirmed the sandbox was stopped after the test: 145411 ms duration, 33056 ms active CPU, 329225913 bytes ingress, 465385 bytes egress. No persistent snapshot, public endpoint, or real form submission was requested. Aggregate account quota and invoice were not independently retrieved.

This recipe combines commands verified in the original session; a fresh one-shot execution has not been tested. For real sites, confirm that automation is allowed, use only verified and authorized fields, stop for bot challenges or unknown required fields, and verify any submission independently. Never commit personal data or credentials.
