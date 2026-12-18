import os
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pl:
 b=pl.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage'])
 p=b.new_page(viewport={'width':430,'height':932},is_mobile=True,has_touch=True)
 errors=[];p.on('pageerror',lambda e: errors.append(str(e)))
 p.goto((Path(__file__).resolve().parents[1]/'releases/v12/W201_V12.html').resolve().as_uri(),wait_until='domcontentloaded',timeout=90000)
 p.wait_for_selector('details.geo9',state='attached',timeout=65000)
 print(p.locator('details.geo9 summary').all_text_contents(),flush=True)
 a=p.locator('details.geo9').filter(has_text='Cutie de viteze 717.412').first
 a.locator('summary').click(timeout=15000)
 a.locator('button').first.click(timeout=15000)
 p.wait_for_timeout(1200)
 assert not errors and 'FORMĂ REVIZUITĂ ÎN V12' in p.locator('#info').inner_text(),errors
 print(p.locator('#info').inner_text()[:250],flush=True);b.close()
