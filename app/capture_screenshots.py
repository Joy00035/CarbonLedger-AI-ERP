r"""
CarbonLedger AI-ERP — Automated End-to-End Verification & High-Res Screenshot Capture
Runs server.js on localhost:3722, validates 0 console/network errors, tests live
interactive workflows (ledger posting, BOM switching, AI copilot analyze & approve,
Green-MRP sliders & CBAM export, Taiwan Carbon Fee calculator), and captures 6 clean
1440x900 (2x retina) screenshots into validation/local/main-ui/ (use validation/proposal.js for the submission).
"""

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

APP_DIR = Path(__file__).resolve().parent
ROOT_DIR = APP_DIR.parent
OUT_DIR = ROOT_DIR / "validation" / "local" / "main-ui"
PORT = int(os.environ.get("CAPTURE_PORT", "3722"))
BASE_URL = f"http://127.0.0.1:{PORT}"


def wait_for_server(proc, timeout_sec: float = 12.0) -> dict:
    deadline = time.time() + timeout_sec
    last_err = None
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(proc.stderr.read())
        try:
            with urllib.request.urlopen(f"{BASE_URL}/api/health", timeout=2) as resp:
                if resp.status == 200:
                    return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            last_err = exc
            time.sleep(0.25)
    raise RuntimeError(f"Server failed to start within {timeout_sec}s: {last_err}")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["CARBON_DB"] = ":memory:"
    env["PORT"] = str(PORT)

    proc = subprocess.Popen(
        ["node", str(APP_DIR / "server.js")],
        cwd=str(APP_DIR),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )

    console_errors = []
    page_errors = []
    failed_requests = []
    checks = []

    try:
        health = wait_for_server(proc)
        if proc.poll() is not None or health.get("pid") != proc.pid:
            raise RuntimeError("Capture port already in use. Set CAPTURE_PORT to a free port.")
        if health.get("persistent") is not False:
            raise RuntimeError("Refusing to run posting tests against a persistent ledger")
        checks.append(f"GET /api/health -> {health['status']} (balanced={health['ledgerBalanced']})")

        with sync_playwright() as p:
            browser = None
            for channel in ("chrome", "msedge", None):
                try:
                    browser = p.chromium.launch(headless=True, channel=channel) if channel else p.chromium.launch(headless=True)
                    break
                except Exception:
                    continue
            if browser is None:
                raise RuntimeError("No Chromium/Chrome/Edge executable available for Playwright")
            context = browser.new_context(
                viewport={"width": 1440, "height": 900},
                device_scale_factor=2,
                locale="zh-TW",
            )
            page = context.new_page()

            page.on(
                "console",
                lambda msg: console_errors.append(f"[{msg.type}] {msg.text}")
                if msg.type == "error"
                else None,
            )
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on(
                "requestfailed",
                lambda req: failed_requests.append(f"{req.method} {req.url} ({req.failure})"),
            )
            page.on(
                "response",
                lambda res: failed_requests.append(f"HTTP {res.status} {res.url}")
                if res.status >= 400
                else None,
            )

            # 1. Load Dashboard (ss01_dashboard.png)
            page.goto(BASE_URL, wait_until="networkidle")
            page.wait_for_selector("#view-dashboard .kpi-card")
            page.wait_for_timeout(350)
            ss01 = OUT_DIR / "ss01_dashboard.png"
            page.screenshot(path=str(ss01), full_page=False)
            checks.append("Captured ss01_dashboard.png (1440x900 @2x)")

            # 2. Double-Entry Carbon Ledger + Live Posting Test (ss02_carbon_ledger.png)
            page.click('.nav-item[data-view="ledger"]')
            page.wait_for_selector("#newLedgerForm")
            page.wait_for_timeout(250)
            # Test interactive posting of a live ERP PO transaction
            before_count = int(page.locator("#navLedgerCount").inner_text().strip())
            page.click("#btnPostLedger")
            page.wait_for_timeout(350)
            after_count = int(page.locator("#navLedgerCount").inner_text().strip())
            assert after_count == before_count + 1, f"Expected ledger count {before_count+1}, got {after_count}"
            balance_text = page.locator("#ledgerBalanceChip").inner_text()
            assert "0.00 tCO2e" in balance_text, f"Trial balance mismatch: {balance_text}"
            checks.append(f"Live ERP posting verified: entries {before_count} -> {after_count}, {balance_text}")
            # Hide toast before clean screenshot
            page.evaluate("document.getElementById('toast').classList.add('hidden')")
            page.wait_for_timeout(150)
            page.screenshot(path=str(OUT_DIR / "ss02_carbon_ledger.png"), full_page=False)
            checks.append("Captured ss02_carbon_ledger.png")

            # 3. Multi-Level BOM PCF & Margin Analysis (ss03_bom_pcf.png)
            page.click('.nav-item[data-view="bom"]')
            page.wait_for_selector("#bomScenarioToggle")
            page.wait_for_timeout(200)
            # Test switching SKU and scenarios
            page.click('.sku-tab[data-sku="SKU-BOLT-M12"]')
            page.wait_for_timeout(120)
            page.click('#bomScenarioToggle .seg-btn[data-sc="default"]')
            page.wait_for_timeout(120)
            assert "2.86" in page.locator("#view-bom").inner_text()
            # Switch to high-impact Aluminum Flange SKU in Green-MRP Optimized mode for screenshot
            page.click('.sku-tab[data-sku="SKU-FLANGE-AL6061"]')
            page.click('#bomScenarioToggle .seg-btn[data-sc="optimized"]')
            page.wait_for_timeout(200)
            assert "3.85" in page.locator("#view-bom").inner_text()
            page.screenshot(path=str(OUT_DIR / "ss03_bom_pcf.png"), full_page=False)
            checks.append("BOM interactive SKU & scenario switching verified + captured ss03_bom_pcf.png")

            # 4. AI Multi-Agent Copilot (ss04_ai_copilot.png)
            page.click('.nav-item[data-view="copilot"]')
            page.wait_for_selector("#btnRunCopilot")
            page.wait_for_timeout(200)
            # Switch to Steel MTC & PCF sample and run analysis
            page.click('[data-sample="DOC-MTC-202612"]')
            page.wait_for_timeout(250)
            page.click("#btnRunCopilot")
            page.wait_for_timeout(300)
            page.wait_for_selector("#btnApproveCopilot")
            assert "72.5" in page.locator("#view-copilot").inner_text()
            # Test 1-click approve into double-entry carbon ledger
            pre_ai_count = int(page.locator("#navLedgerCount").inner_text().strip())
            page.click("#btnApproveCopilot")
            page.wait_for_timeout(350)
            post_ai_count = int(page.locator("#navLedgerCount").inner_text().strip())
            assert post_ai_count == pre_ai_count + 1, "AI Copilot approve did not post to ledger!"
            assert page.locator("#btnApproveCopilot").is_disabled()
            checks.append(f"Copilot analyze & 1-click ledger approve verified: {pre_ai_count} -> {post_ai_count}")
            # Switch to Taipower HV bill sample for clean screenshot & hide toast
            page.click('[data-sample="DOC-TPC-202612"]')
            page.wait_for_timeout(250)
            page.evaluate("document.getElementById('toast').classList.add('hidden')")
            page.wait_for_timeout(150)
            page.screenshot(path=str(OUT_DIR / "ss04_ai_copilot.png"), full_page=False)
            checks.append("Captured ss04_ai_copilot.png")

            # 5. Green-MRP & EU CBAM Sandbox (ss05_green_mrp.png)
            page.click('.nav-item[data-view="mrp"]')
            page.wait_for_selector("#slCarbonWeight")
            page.wait_for_timeout(250)
            # Test slider interaction
            page.locator("#slEtsPrice").fill("110")
            page.locator("#slEtsPrice").dispatch_event("input")
            page.wait_for_timeout(300)
            assert "€110" in page.locator("#view-mrp").inner_text()
            # Test CBAM CSV & JSON export APIs
            for fmt in ("csv", "json"):
                with urllib.request.urlopen(
                    f"{BASE_URL}/api/mrp/export-cbam?format={fmt}&carbonWeight=55&etsPrice=85&greenPowerPct=40",
                    timeout=3,
                ) as exp_res:
                    assert exp_res.status == 200
                    body_text = exp_res.read().decode("utf-8")
                    assert "SKU-BOLT-M12" in body_text
            checks.append("Green-MRP slider recalculation + EU CBAM CSV/JSON export APIs verified")
            # Reset to benchmark €85/t for consistent screenshot
            page.locator("#slEtsPrice").fill("85")
            page.locator("#slEtsPrice").dispatch_event("input")
            page.wait_for_timeout(350)
            page.screenshot(path=str(OUT_DIR / "ss05_green_mrp.png"), full_page=False)
            checks.append("Captured ss05_green_mrp.png")

            page.click("#applyLowestCost")
            page.wait_for_selector("#applyLowestCost:disabled")
            assert page.locator("#slCarbonWeight").input_value() == "70"
            checks.append("Lowest landed cost option applied")

            # 6. Taiwan Carbon Fee 3-Tier Compliance (ss06_taiwan_carbon_fee.png)
            page.click('.nav-item[data-view="taiwan-fee"]')
            page.wait_for_selector("#twFeeModeToggle")
            page.wait_for_timeout(250)
            # Test single-plant mode (exempt < 25,000) then back to Group 32,000 tCO2e mode
            page.click('#twFeeModeToggle .seg-btn[data-mode="single"]')
            page.wait_for_timeout(200)
            assert "6,100" in page.locator("#view-taiwan-fee").inner_text()
            page.click('#twFeeModeToggle .seg-btn[data-mode="group"]')
            page.wait_for_timeout(250)
            assert "32,000" in page.locator("#view-taiwan-fee").inner_text()
            assert "NT$300" in page.locator("#view-taiwan-fee").inner_text()
            assert "NT$100" in page.locator("#view-taiwan-fee").inner_text()
            assert "NT$50" in page.locator("#view-taiwan-fee").inner_text()
            page.screenshot(path=str(OUT_DIR / "ss06_taiwan_carbon_fee.png"), full_page=False)
            checks.append("Taiwan Carbon Fee single vs group 3-tier verified + captured ss06_taiwan_carbon_fee.png")

            browser.close()

        print("=== VERIFICATION SUMMARY ===")
        for c in checks:
            print("  [PASS]", c)
        print(f"Console errors : {len(console_errors)}")
        print(f"Page errors    : {len(page_errors)}")
        print(f"Network errors : {len(failed_requests)}")

        if console_errors or page_errors or failed_requests:
            for e in console_errors + page_errors + failed_requests:
                print("  [ERR]", e)
            return 1
        return 0
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    sys.exit(main())
