"""Vercel review artifact contract; no network or account credentials required."""
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_pages import build, vercel_base, ROUTES

config = json.loads(Path('vercel.json').read_text(encoding='utf-8'))
assert config['framework'] is None and config['installCommand'] == ''
assert config['outputDirectory'] == '_vercel' and config['trailingSlash'] is True
assert '--vercel --out _vercel' in config['buildCommand']

cases = [
    ({'VERCEL_ENV': 'production', 'VERCEL_PROJECT_PRODUCTION_URL': 'medar-example.vercel.app', 'VERCEL_URL': 'medar-build-example.vercel.app'}, 'https://medar-example.vercel.app'),
    ({'VERCEL_ENV': 'preview', 'VERCEL_PROJECT_PRODUCTION_URL': 'medar-example.vercel.app', 'VERCEL_URL': 'medar-build-example.vercel.app'}, 'https://medar-build-example.vercel.app'),
    ({'VERCEL_ENV': 'production', 'VERCEL_PROJECT_PRODUCTION_URL': 'medar.it.com'}, 'https://medar.it.com'),
    ({'VERCEL_URL': 'evil.vercel.app.invalid'}, ''),
    ({}, ''),
]
with TemporaryDirectory() as tmp:
    for i, (env, expected) in enumerate(cases):
        assert vercel_base(env) == expected
        out = Path(tmp) / str(i)
        build(expected, False, out, vercel=True)
        for lang, route in ROUTES.items():
            page = out / route / 'index.html'
            content = page.read_text(encoding='utf-8')
            assert f'<html lang="{lang}"' in content
            assert content.count('name="robots"') == 1
            assert 'content="noindex,follow"' in content
            assert 'data-preview-only' not in content
            assert 'assets/theme.js' in content and 'class="theme-toggle"' in content
            assert (out / 'assets/theme.js').is_file()
            assert 'rel="canonical"' not in content and 'rel="alternate"' not in content
            assert ('property="og:url"' in content) == bool(expected)
            assert ('property="og:image"' in content) == bool(expected)
            if expected:
                assert f'property="og:url" content="{expected}/{route}"' in content
                assert f'property="og:image" content="{expected}/assets/brand/social.png"' in content
            for url in re.findall(r'(?:href|src)="([^"]+)"', content):
                if url.startswith(('https://', '#')):
                    continue
                target = page.parent / url
                assert (target / 'index.html' if target.is_dir() else target).is_file(), url
        assert (out / 'robots.txt').read_text() == 'User-agent: *\nAllow: /\n'
        assert not (out / 'sitemap.xml').exists()
        assert not (out / 'docs').exists() and not (out / 'tests').exists()
        assert (out / 'assets/brand/social.png').is_file()
        print('PASS Vercel review case', i + 1, '(3 locales)')
    try:
        build('https://medar.it.com', True, Path(tmp) / 'indexable', vercel=True)
    except ValueError:
        print('PASS reject Vercel indexing')
    else:
        raise AssertionError('Vercel review must not be indexable')
