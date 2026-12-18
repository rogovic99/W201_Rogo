"""Probă opțională pentru atlas pe un ecran mobil simulat."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pl:
    browser = pl.chromium.launch(executable_path=os.getenv('CHROMIUM'),
                                 args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page = browser.new_page(viewport={'width':430,'height':932}, is_mobile=True, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto((Path(__file__).resolve().parent/'generated/W201_V17.html').as_uri(), timeout=90000)
    group = page.locator('details.geo9').filter(has_text='Bandouri laterale')
    group.locator('summary').click(timeout=45000)
    assert group.locator('button').count() == 8
    group.get_by_role('button', name='Bandou ușă față stânga', exact=True).click(timeout=30000)
    info = page.locator('#info').inner_text()
    print(info[:250])
    assert 'Bandou ușă față stânga' in info and 'V17' in info
    assert not errors, errors
    browser.close()
