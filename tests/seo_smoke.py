"""Validate both deploy modes without DNS or network access."""
import json
import re
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_pages import build, ROUTES, PREVIEW, PRODUCTION

with TemporaryDirectory() as temp:
    temp = Path(temp)
    for label, base, indexable in [('preview', PREVIEW, False), ('custom-preview', PRODUCTION, False), ('production', PRODUCTION, True)]:
        out = temp / label
        build(base, indexable, out)
        urls = {lang: base + '/' + route for lang, route in ROUTES.items()}
        for lang, route in ROUTES.items():
            text = (out / route / 'index.html').read_text(encoding='utf-8')
            assert f'<html lang="{lang}"' in text
            assert text.count('name="robots"') == 1
            assert ('content="index,follow"' if indexable else 'content="noindex,follow"') in text
            assert ('rel="canonical"' in text) == indexable
            assert ('data-preview-only' in text) == (not indexable)
            if indexable:
                assert f'rel="canonical" href="{urls[lang]}"' in text
                assert dict(re.findall(r'rel="alternate" hreflang="([^"]+)" href="([^"]+)"', text)) == {**urls, 'x-default': urls['fa-AF']}
                schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', text).group(1))
                assert schema['@type'] == 'WebSite' and schema['url'] == urls['fa-AF']
            else:
                assert 'application/ld+json' not in text and 'rel="alternate"' not in text
            assert f'property="og:url" content="{urls[lang]}"' in text
            assert f'property="og:image" content="{base}/assets/brand/social.png"' in text
            assert 'name="twitter:card" content="summary_large_image"' in text
            assert 'href="/assets/' not in text
        assert (out / 'sitemap.xml').exists() == indexable
        if indexable:
            assert {x.text for x in ET.parse(out / 'sitemap.xml').findall('.//{*}loc')} == set(urls.values())
        assert ('Sitemap:' in (out / 'robots.txt').read_text()) == indexable
        assert (out / '.nojekyll').exists() and not (out / 'docs').exists()
        png = (out / 'assets/brand/social.png').read_bytes()
        assert png[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>II', png[16:24]) == (1200, 630)
        assert len(png) < 50000
        print('PASS', label, '3 locale pages')
    try:
        build(PREVIEW, True, temp / 'invalid')
    except ValueError:
        print('PASS reject preview indexing')
    else:
        raise AssertionError('Preview indexing must be rejected')
