"""Optional UI integration check: pip install playwright; playwright install chromium.
Use CHROMIUM_PATH to select an installed Chromium. In-memory HTML avoids file URL policy.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1050},device_scale_factor=1)
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'outputs/dashboard.html').read_text(),wait_until='load')
    page.wait_for_selector('#channelChart .main-svg'); page.wait_for_selector('#gbvChart .main-svg')
    assert '18,012,626' in page.locator('#adKpis').inner_text()
    assert '30,240' in page.locator('#searchKpis').inner_text()
    assert '4,032' in page.locator('#priceKpis').inner_text()
    if os.environ.get('SCREENSHOT_PATH'): page.screenshot(path=os.environ['SCREENSHOT_PATH'],full_page=True)
    page.select_option('#market','Amsterdam'); assert 'Amsterdam' in page.locator('#scope').inner_text(); assert '672' in page.locator('#priceKpis').inner_text()
    pre=page.locator('#searchKpis').inner_text(); price=page.locator('#priceKpis').inner_text(); page.select_option('#channel','Display'); assert page.locator('#searchKpis').inner_text()==pre and page.locator('#priceKpis').inner_text()==price
    page.select_option('#device','Desktop'); assert page.locator('#searchKpis').inner_text()!=pre and page.locator('#priceKpis').inner_text()==price
    page.select_option('#from','2025-03-10'); page.select_option('#to','2025-03-10'); assert '56' in page.locator('#priceKpis').inner_text()
    page.click('#reset'); assert '18,012,626' in page.locator('#adKpis').inner_text(); assert not errors,errors
    browser.close()
    print('PASS: browser charts, default KPI reconciliation, market/channel/device/week filters, reset; zero page errors.')
