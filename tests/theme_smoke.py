"""Focused light/dark browser regression using exact site files and intercepted HTTP."""
from pathlib import Path
import mimetypes
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path('site').resolve()
OUT = Path('screenshots/theme')
OUT.mkdir(parents=True, exist_ok=True)
ORIGIN = 'https://medar.test'
ROUTES = [('/', 'fa-AF'), ('/ps/', 'ps-AF'), ('/en/', 'en')]


def serve(route):
    path = (ROOT / urlsplit(route.request.url).path.lstrip('/')).resolve()
    if path.is_dir():
        path /= 'index.html'
    if not path.is_relative_to(ROOT) or not path.is_file():
        return route.fulfill(status=404, body='Not found')
    route.fulfill(path=str(path), content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream')


def contrast(a, b):
    def luminance(c):
        vals = [int(v.strip()) / 255 for v in c[4:-1].split(',')]
        return sum(w * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)
                   for w, v in zip((.2126, .7152, .0722), vals))
    lo, hi = sorted((luminance(a), luminance(b)))
    return (hi + .05) / (lo + .05)


def assert_theme(page, theme):
    assert page.locator('html').get_attribute('data-theme') == theme
    assert page.locator('.theme-toggle').get_attribute('aria-pressed') == str(theme == 'dark').lower()
    assert page.locator('html').evaluate('e => getComputedStyle(e).colorScheme') == theme
    assert page.locator('.product').first.evaluate('e => getComputedStyle(e).backgroundColor') == (
        'rgb(27, 40, 54)' if theme == 'dark' else 'rgb(255, 255, 255)')
    assert page.locator('.intro').evaluate('e => getComputedStyle(e).backgroundColor') == (
        'rgb(23, 33, 46)' if theme == 'dark' else 'rgb(237, 243, 245)')


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox']) if Path('/usr/bin/chromium').exists() else p.chromium.launch()
    for theme in ('light', 'dark'):
        for route, lang in ROUTES:
            for width in (360, 768, 1440):
                context = browser.new_context(viewport={'width': width, 'height': 900}, color_scheme=theme)
                context.route(ORIGIN + '/**', serve)
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.goto(ORIGIN + route, wait_until='load')
                assert_theme(page, theme)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert page.locator('img').evaluate_all('(imgs) => imgs.every(i => i.complete && i.naturalWidth > 0)')
                for sel in ('.intro h1', '.intro .eyebrow', '.intro a', '.product-description', '.product-promise',
                            '.feature-list li', '.visual-tile', '.product-link', '.about-copy p', '.principle p',
                            '.vision p', '.end-note strong', '.end-note a', '.footer-contact p', '.contact-link',
                            '.theme-toggle', '.language-nav a[aria-current]'):
                    colors = page.locator(sel).first.evaluate("""e => { let n=e; while(n && getComputedStyle(n).backgroundColor === 'rgba(0, 0, 0, 0)') n=n.parentElement; return [getComputedStyle(e).color,getComputedStyle(n).backgroundColor]; }""")
                    assert contrast(*colors) >= 4.5, (theme, lang, width, sel, colors)
                assert page.locator('.theme-toggle').evaluate('e => e.getBoundingClientRect().height >= 44')
                assert page.locator('.footer-contact a').count() == 2
                page.screenshot(path=str(OUT / f'{theme}-{lang}-{width}.png'), full_page=True)
                opposite = 'light' if theme == 'dark' else 'dark'
                page.locator('.theme-toggle').focus()
                page.keyboard.press('Space')
                assert_theme(page, opposite)
                assert page.evaluate("localStorage.getItem('medar-theme')") == opposite
                page.reload()
                assert_theme(page, opposite)
                page.goto(ORIGIN + ('/en/' if route != '/en/' else '/ps/'))
                assert_theme(page, opposite)
                assert not errors, errors
                context.close()
                print('PASS', theme, lang, width, 'render, contrast, toggle, persistence', flush=True)
    context = browser.new_context(color_scheme='light')
    context.route(ORIGIN + '/**', serve)
    page = context.new_page()
    page.goto(ORIGIN + '/')
    assert_theme(page, 'light')
    page.emulate_media(color_scheme='dark')
    page.wait_for_function("document.documentElement.dataset.theme === 'dark'")
    assert_theme(page, 'dark')
    context.close()
    context = browser.new_context(color_scheme='dark', java_script_enabled=False)
    context.route(ORIGIN + '/**', serve)
    page = context.new_page()
    page.goto(ORIGIN + '/')
    assert page.locator('.theme-toggle').is_hidden()
    assert page.locator('.product').first.evaluate('e => getComputedStyle(e).backgroundColor') == 'rgb(27, 40, 54)'
    context.close()
    browser.close()
