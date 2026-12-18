import os
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as pl:
 b=pl.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage'])
 p=b.new_page(viewport={'width':430,'height':932},is_mobile=True,has_touch=True)
 p.on('pageerror',lambda e: print(str(e)[:180],flush=True))
 p.goto(Path('W201_V16.html').resolve().as_uri(),wait_until='domcontentloaded',timeout=90000)
 p.wait_for_selector('details.geo9',state='attached',timeout=65000)
 print(p.locator('details.geo9 summary').all_text_contents(),flush=True)
 a=p.locator('details.geo9').filter(has_text='Frână de parcare').first
 a.locator('summary').click(timeout=15000)
 a.get_by_role('button',name='Reglaj saboți dreapta',exact=True).click(timeout=15000)
 p.wait_for_timeout(1200)
 print(p.locator('#info').inner_text()[:250],flush=True);b.close()
