"""Offline browser rendering of exact HTML/CSS/SVG assets; no network."""
from pathlib import Path
import base64
from playwright.sync_api import sync_playwright

ROOT = Path('site')
OUT = Path('screenshots'); OUT.mkdir(exist_ok=True)
css = (ROOT / 'assets/site.css').read_text()
for asset in (ROOT / 'assets/brand').glob('*.svg'):
    css = css.replace('/assets/brand/' + asset.name, 'data:image/svg+xml;base64,' + base64.b64encode(asset.read_bytes()).decode())
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox']) if Path('/usr/bin/chromium').exists() else p.chromium.launch()
    for route, lang, direction in [('/', 'fa-AF', 'rtl'), ('/ps/', 'ps-AF', 'rtl'), ('/en/', 'en', 'ltr')]:
        html = (ROOT / route.strip('/') / 'index.html').read_text()
        html = html.replace('<link rel="stylesheet" href="/assets/site.css">', '<style>' + css + '</style>')
        for asset in (ROOT / 'assets/brand').glob('*.svg'):
            html = html.replace('/assets/brand/' + asset.name, 'data:image/svg+xml;base64,' + base64.b64encode(asset.read_bytes()).decode())
        for width in [360, 768, 1440]:
            page = browser.new_page(viewport={'width': width, 'height': 900})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.set_content(html, wait_until='load')
            assert page.locator('html').get_attribute('lang') == lang
            assert page.locator('html').get_attribute('dir') == direction
            assert page.locator('h1').count() == 1
            assert page.locator('.product').count() == 2
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.locator('img').evaluate_all('(imgs) => imgs.every(i => i.complete && i.naturalWidth > 0)')
            assert page.locator('nav a').evaluate_all('(links) => links.map(a => a.getAttribute("href"))') == ['/', '/ps/', '/en/']
            assert page.locator('nav a[aria-current="page"]').get_attribute('href') == route
            assert page.locator('.intro a').evaluate('(a) => a.getBoundingClientRect().height >= 48')
            assert page.locator('.intro').evaluate('(a) => getComputedStyle(a).backgroundColor') == 'rgb(23, 33, 46)'
            assert page.locator('.intro a').get_attribute('href') == '#products'
            assert page.locator('#products').count() == 1
            assert not errors, errors
            page.screenshot(path=str(OUT / f'{lang}-{width}.png'), full_page=True)
            page.close()
            print(f'PASS {lang} {width}px')
    browser.close()
