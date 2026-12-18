"""Probă opțională pentru atlas pe un ecran mobil simulat."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pl:
    browser = pl.chromium.launch(executable_path=os.getenv('CHROMIUM'),
                                 args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    page = browser.new_page(viewport={'width':430,'height':932}, device_scale_factor=.5, is_mobile=True, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto((Path(__file__).resolve().parent/'generated/W201_V17.html').as_uri(), timeout=90000)
    for title, count, name in [('Bandouri laterale', 8, 'Bandou ușă față stânga'),
                               ('Praguri exterioare', 2, 'Înveliș prag dreapta'),
                               ('Bară față', 1, 'Bară față cu bandă protecție'),
                               ('Bară spate', 2, 'Bară spate cu bandă protecție')]:
        group = page.locator('details.geo9').filter(has=page.locator('summary').filter(has_text=title+' ·'))
        group.locator('summary').click(timeout=90000)
        assert group.locator('button').count() == count
        group.get_by_role('button', name=name, exact=True).click(timeout=60000)
        info = page.locator('#info').inner_text()
        print(info[:250], flush=True)
        assert name in info and 'V17' in info
        if title != 'Bară spate':
            page.reload(timeout=90000)
    assert not errors, errors
    browser.close()
