"""Check generated Pages artifacts, not just source HTML. No live deployment."""
import base64
import functools
import http.server
import re
import sys
import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_pages import build, PREVIEW, PRODUCTION, ROUTES

OUT = Path('screenshots/release')
OUT.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def fetch(url):
    with urlopen(url, timeout=5) as response:
        assert response.status == 200, url
        return response.read()


def offline_html(root, page, text):
    def inline_asset(match):
        path = (page.parent / match.group(1)).resolve()
        assert path.is_relative_to(root.resolve()) and path.is_file(), path
        return 'src="data:image/' + ('png' if path.suffix == '.png' else 'svg+xml') + ';base64,' + base64.b64encode(path.read_bytes()).decode() + '"'
    css = (root / 'assets/site.css').read_text(encoding='utf-8')
    for svg in (root / 'assets/brand').glob('*.svg'):
        css = css.replace('./brand/' + svg.name, 'data:image/svg+xml;base64,' + base64.b64encode(svg.read_bytes()).decode())
    text = re.sub(r'<link rel="stylesheet" href="[^"]+">', lambda _: '<style>' + css + '</style>', text)
    text = re.sub(r'<script src="[^"]*theme\.js"></script>', lambda _: '<script>' + (root / 'assets/theme.js').read_text(encoding='utf-8') + '</script>', text)
    return re.sub(r'src="([^"#]+\.(?:svg|png))"', inline_asset, text)


with TemporaryDirectory() as temp, sync_playwright() as p:
    temp = Path(temp)
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox']) if Path('/usr/bin/chromium').exists() else p.chromium.launch()
    for label, base, indexable, prefix in [('preview', PREVIEW, False, 'medar/'), ('production', PRODUCTION, True, '')]:
        server_root = temp / label
        server_root.mkdir()
        root = server_root / prefix if prefix else server_root / 'web'
        build(base, indexable, root)
        handler = functools.partial(QuietHandler, directory=server_root if prefix else root)
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        origin = f'http://127.0.0.1:{server.server_port}/{prefix}'
        try:
            # Check every published file via HTTP, including assets and crawler files.
            files = [f for f in root.rglob('*') if f.is_file()]
            for f in files:
                assert fetch(urljoin(origin, f.relative_to(root).as_posix())) == f.read_bytes()
            for lang, route in ROUTES.items():
                file = root / route / 'index.html'
                url = urljoin(origin, route)
                text = fetch(url).decode('utf-8')
                assert text == file.read_text(encoding='utf-8')
                for link in re.findall(r'(?:href|src)="([^"]+)"', text):
                    if not link.startswith(('https://', '#')):
                        fetch(urljoin(url, link))
                # Browser uses exact generated HTML with local CSS/SVG embedded because
                # some execution environments block browser HTTP navigation.
                rendered = offline_html(root, file, text)
                for width in (360, 768, 1440):
                    page = browser.new_page(viewport={'width': width, 'height': 900}, color_scheme='light')
                    errors = []
                    page.on('pageerror', lambda e: errors.append(str(e)))
                    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
                    page.set_content(rendered, wait_until='load')
                    assert page.locator('html').get_attribute('lang') == lang
                    assert page.locator('html').get_attribute('dir') == ('ltr' if lang == 'en' else 'rtl')
                    assert page.locator('h1').count() == 1 and page.locator('.product').count() == 4
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                    assert page.locator('img').evaluate_all('(imgs) => imgs.every(i => i.complete && i.naturalWidth > 0)')
                    assert page.locator('a[href^="#"]').evaluate_all('(els) => els.every(e => document.querySelector(e.getAttribute("href")))')
                    page.screenshot(path=str(OUT / f'{label}-{lang}-{width}.png'), full_page=True)
                    page.keyboard.press('Tab')
                    assert page.evaluate('document.activeElement.classList.contains("skip-link")')
                    page.keyboard.press('Enter')
                    assert page.evaluate('document.activeElement.id') == 'home'
                    page.locator('.intro a').click()
                    assert page.url.endswith('#products')
                    page.locator('.footer-nav a[href="#about"]').click()
                    assert page.url.endswith('#about')
                    assert not errors, errors
                    page.close()
                    print('PASS', label, lang, width, 'render + fragment activation', flush=True)
            print('PASS', label, len(files), 'files served byte-for-byte; all local href/src targets resolve', flush=True)
        finally:
            server.shutdown()
            server.server_close()
            worker.join()
    browser.close()
