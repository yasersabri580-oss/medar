"""Offline browser rendering of exact HTML/CSS/SVG assets; no network."""
from pathlib import Path
import base64
from playwright.sync_api import sync_playwright

ROOT = Path('site')
OUT = Path('screenshots'); OUT.mkdir(exist_ok=True)
css = (ROOT / 'assets/site.css').read_text()
for asset in (p for p in (ROOT / 'assets/brand').iterdir() if p.suffix in ('.svg', '.png')):
    css = css.replace('/assets/brand/' + asset.name, ('data:image/png;base64,' if asset.suffix == '.png' else 'data:image/svg+xml;base64,') + base64.b64encode(asset.read_bytes()).decode())
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox']) if Path('/usr/bin/chromium').exists() else p.chromium.launch()
    for route, lang, direction in [('/', 'fa-AF', 'rtl'), ('/ps/', 'ps-AF', 'rtl'), ('/en/', 'en', 'ltr')]:
        html = (ROOT / route.strip('/') / 'index.html').read_text()
        html = html.replace('<link rel="stylesheet" href="/assets/site.css">', '<style>' + css + '</style>')
        html = html.replace('<script src="/assets/theme.js"></script>', '<script>' + (ROOT / 'assets/theme.js').read_text(encoding='utf-8') + '</script>')
        for asset in (p for p in (ROOT / 'assets/brand').iterdir() if p.suffix in ('.svg', '.png')):
            html = html.replace('/assets/brand/' + asset.name, ('data:image/png;base64,' if asset.suffix == '.png' else 'data:image/svg+xml;base64,') + base64.b64encode(asset.read_bytes()).decode())
        for width in [360, 768, 1440]:
            page = browser.new_page(viewport={'width': width, 'height': 900}, color_scheme='light')
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.set_content(html, wait_until='load')
            assert page.locator('html').get_attribute('lang') == lang
            assert page.locator('html').get_attribute('dir') == direction
            assert page.locator('h1').count() == 1
            assert page.locator('.product').count() == 4
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.locator('img').evaluate_all('(imgs) => imgs.every(i => i.complete && i.naturalWidth > 0)')
            assert page.locator('header .language-nav a').evaluate_all('(links) => links.map(a => a.getAttribute("href"))') == ['/', '/ps/', '/en/']
            assert page.locator('header .language-nav a[aria-current="page"]').get_attribute('href') == route
            assert page.locator('.intro a').evaluate('(a) => a.getBoundingClientRect().height >= 48')
            assert page.locator('.intro').evaluate('(a) => getComputedStyle(a).backgroundColor') == 'rgb(237, 243, 245)'
            assert page.locator('.intro a').get_attribute('href') == '#products'
            assert page.locator('#products').count() == 1
            transity = page.locator('.product--transity')
            sarrafia = page.locator('.product--sarrafia')
            assert transity.count() == sarrafia.count() == 1
            assert transity.locator('img').count() == 1 and sarrafia.locator('img').count() == 0
            assert transity.locator('img').get_attribute('src') == 'data:image/svg+xml;base64,' + base64.b64encode((ROOT / 'assets/brand/transity.svg').read_bytes()).decode()
            assert transity.locator('a').count() == 0 and sarrafia.locator('a').count() == 1
            assert sarrafia.locator('a').get_attribute('href') == 'https://sarrafia.com/'
            assert sarrafia.locator('a').evaluate('(a) => a.getBoundingClientRect().height >= 48')
            assert transity.evaluate('(a) => getComputedStyle(a).borderBlockStartColor') == 'rgb(0, 134, 106)'
            assert sarrafia.evaluate('(a) => getComputedStyle(a).borderBlockStartColor') == 'rgb(23, 33, 46)'
            a, b = transity.bounding_box(), sarrafia.bounding_box()
            if width <= 600:
                assert b['y'] >= a['y'] + a['height'] and abs(a['width'] - b['width']) < 1
            else:
                assert abs(a['y'] - b['y']) < 1 and abs(a['height'] - b['height']) < 1
                assert (a['x'] > b['x']) == (direction == 'rtl')
            assert page.locator('.product').evaluate_all('(cards) => cards.every(c => c.scrollWidth <= c.clientWidth)')
            assert page.locator('#about h2').count() == 1
            assert page.locator('#about .about-copy p').count() == 2
            assert page.locator('.footer-contact h2').count() == 1
            assert page.locator('.footer-contact p').count() == 1
            assert page.locator('form, input, textarea').count() == 0
            assert page.locator('.footer-contact a').evaluate_all('(links) => links.map(a => a.getAttribute("href"))') == ['https://wa.me/93765220423', 'https://www.facebook.com/share/1A4Jp7gRsR/']
            assert page.locator('.footer-contact a').evaluate_all('(links) => links.every(a => a.getBoundingClientRect().height >= 44 && a.relList.contains("noopener"))')
            assert page.locator('.footer-contact bdi').inner_text() == '+93 765 220 423'
            assert page.locator('.footer-brand a').get_attribute('href') == route
            assert page.locator('.footer-nav a').evaluate_all('(links) => links.map(a => a.getAttribute("href"))') == ['#home', '#products', '#about']
            assert page.locator('.footer-nav a').evaluate_all('(links) => links.every(a => document.querySelector(a.getAttribute("href")) && a.getBoundingClientRect().height >= 44)')
            assert page.locator('a[href^="mailto:"], a[href^="tel:"]').count() == 0
            assert page.locator('nav').evaluate_all('(navs) => navs.every(n => n.getAttribute("aria-label"))')
            assert page.locator('.footer-grid').evaluate('(a) => getComputedStyle(a).gridTemplateColumns.split(" ").length') == (1 if width <= 760 else 3)
            assert page.locator('.footer-grid > *').evaluate_all('(items) => items.every(i => i.scrollWidth <= i.clientWidth)')
            assert page.locator('#products').evaluate('(e) => Boolean(e.compareDocumentPosition(document.querySelector("#about")) & Node.DOCUMENT_POSITION_FOLLOWING)')
            assert page.locator('.hero-art').count() == 1
            assert page.locator('.feature-list li').count() == 12
            assert page.locator('.product-visual').count() == 4
            assert page.locator('.orbit-node').count() == 4
            for key in ('helal', 'tracklink'):
                logo = page.locator(f'.product--{key} img')
                assert logo.count() == 1
                assert logo.get_attribute('src') == 'data:image/png;base64,' + base64.b64encode((ROOT / 'assets/brand' / f'{key}.png').read_bytes()).decode()
            assert page.locator('header .main-nav a').count() == 3
            assert page.locator('#approach .principle').count() == 3
            assert page.locator('#vision p').count() == 1
            assert page.locator('.principle').evaluate_all('(cards) => cards.every(c => c.scrollWidth <= c.clientWidth)')
            assert not errors, errors
            page.screenshot(path=str(OUT / f'{lang}-{width}.png'), full_page=True)
            page.close()
            print(f'PASS {lang} {width}px', flush=True)
    browser.close()
