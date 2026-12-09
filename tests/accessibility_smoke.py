"""Offline accessibility/reflow regression checks; not a full WCAG audit."""
from pathlib import Path
import base64
from playwright.sync_api import sync_playwright

ROOT = Path('site')
css = (ROOT / 'assets/site.css').read_text(encoding='utf-8')
assets = { '/assets/brand/' + p.name: ('data:image/png;base64,' if p.suffix == '.png' else 'data:image/svg+xml;base64,') + base64.b64encode(p.read_bytes()).decode() for p in (p for p in (ROOT / 'assets/brand').iterdir() if p.suffix in ('.svg', '.png')) }
for src, uri in assets.items():
    css = css.replace(src, uri)


def contrast(a, b):
    def luminance(color):
        channels = [int(x) / 255 for x in color[4:-1].split(',')]
        return sum(w * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for w, v in zip((.2126, .7152, .0722), channels))
    x, y = sorted((luminance(a), luminance(b)))
    return (y + .05) / (x + .05)


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox']) if Path('/usr/bin/chromium').exists() else p.chromium.launch()
    for route, lang in [('/', 'fa-AF'), ('/ps/', 'ps-AF'), ('/en/', 'en')]:
        html = (ROOT / route.strip('/') / 'index.html').read_text(encoding='utf-8').replace('<link rel="stylesheet" href="/assets/site.css">', '<style>' + css + '</style>')
        html = html.replace('<script src="/assets/theme.js"></script>', '<script>' + (ROOT / 'assets/theme.js').read_text(encoding='utf-8') + '</script>')
        for src, uri in assets.items():
            html = html.replace(src, uri)
        for width, scale in [(320, 1), (360, 2), (768, 2), (1440, 2)]:
            page = browser.new_page(viewport={'width': width, 'height': 900}, color_scheme='light')
            page.set_content(html, wait_until='load')
            if scale == 2:
                page.evaluate('document.documentElement.style.fontSize = "200%"')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (lang, width, scale, 'overflow')
            assert page.locator('main').count() == 1
            assert page.get_by_role('navigation').count() == 3
            assert page.get_by_role('heading', level=1).count() == 1
            assert page.get_by_role('article').count() == 4
            assert page.locator('[id]').evaluate_all('(els) => new Set(els.map(e => e.id)).size === els.length')
            assert page.locator('header .language-nav a').evaluate_all('(els) => els.every(e => e.lang && e.dir && e.hreflang)')
            assert page.locator('a[href^="#"]').evaluate_all('(els) => els.every(e => document.querySelector(e.getAttribute("href")))')
            for sel in ['.eyebrow', '.intro h1', '.intro h1 + p', '.intro a', 'header .language-nav a[aria-current]', '.product-category', '.product-description', '.product-domain', '.about-copy p', '.footer-nav a', '.footer-contact p']:
                colors = page.locator(sel).first.evaluate('''e => { let n=e; while(n && getComputedStyle(n).backgroundColor === 'rgba(0, 0, 0, 0)') n=n.parentElement; return [getComputedStyle(e).color, getComputedStyle(n).backgroundColor]; }''')
                assert contrast(*colors) >= 4.5, (sel, colors)
            # Sequential keyboard focus, not programmatic focus; no external navigation.
            count = page.locator('a[href], button:not([hidden])').count()
            for i in range(count):
                page.keyboard.press('Tab')
                assert page.evaluate('document.activeElement.matches("a[href], button")')
                assert page.evaluate('getComputedStyle(document.activeElement).outlineStyle !== "none"')
                if i == 0:
                    assert page.evaluate('document.activeElement.classList.contains("skip-link")')
                    assert page.locator('.skip-link').evaluate('e => e.getBoundingClientRect().top >= 0')
            page.close()
            print(f'PASS {lang} {width}px text {scale * 100}%', flush=True)
    browser.close()
