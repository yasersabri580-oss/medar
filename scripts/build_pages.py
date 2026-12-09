"""Build a static website artifact; Vercel review and Pages preview are noindex."""
import argparse
import html
import json
import os
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROUTES = {'fa-AF': '', 'ps-AF': 'ps/', 'en': 'en/'}
LOCALES = {'fa-AF': 'fa_AF', 'ps-AF': 'ps_AF', 'en': 'en_US'}
PRODUCTION = 'https://medar.it.com'
PREVIEW = 'https://yasersabri580-oss.github.io/medar'


def vercel_base(env):
    # Only trust Vercel-provided deployment hosts or the approved custom domain.
    # System variables may be disabled; publishing must still work in that case.
    names = ['VERCEL_URL']
    if env.get('VERCEL_ENV') == 'production':
        names.insert(0, 'VERCEL_PROJECT_PRODUCTION_URL')
    for name in names:
        host = env.get(name, '').strip().lower()
        if host == 'medar.it.com' or re.fullmatch(r'[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.vercel\.app', host):
            return 'https://' + host
    return ''


def build(base, indexable, out, *, vercel=False):
    base = base.rstrip('/')
    allowed = base in (PREVIEW, PRODUCTION)
    if vercel:
        allowed = base in ('', PRODUCTION) or bool(re.fullmatch(r'https://[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.vercel\.app', base))
    if not allowed:
        raise ValueError('Unexpected deployment URL: ' + base)
    if indexable and (vercel or base != PRODUCTION):
        raise ValueError('Indexing requires the configured production domain')
    if out.exists():
        raise FileExistsError(out)
    shutil.copytree('site', out)
    urls = {lang: base + '/' + route for lang, route in ROUTES.items()}
    for lang, route in ROUTES.items():
        page = out / route / 'index.html'
        text = page.read_text(encoding='utf-8')
        prefix = '../' if route else './'
        text = re.sub(r'((?:href|src)=")/(?!/)', lambda m: m.group(1) + prefix, text)
        title = html.unescape(re.search(r'<title>(.*?)</title>', text).group(1))
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]+)"', text).group(1))
        text = text.replace('<meta name="robots" content="noindex,follow">', '')
        tags = []
        def meta(key, value, prop=False):
            tags.append('<meta ' + ('property' if prop else 'name') + '="' + key + '" content="' + html.escape(value, quote=True) + '">')
        meta('robots', 'index,follow' if indexable else 'noindex,follow')
        if indexable or vercel:
            text = re.sub(r'<span data-preview-only>[^<]*</span>', '', text)
        if indexable:
            tags.append(f'<link rel="canonical" href="{urls[lang]}">')
            for code, url in {**urls, 'x-default': urls['fa-AF']}.items():
                tags.append(f'<link rel="alternate" hreflang="{code}" href="{url}">')
        image = base + '/assets/brand/social.png'
        og = {'og:type':'website','og:site_name':'Medar','og:title':title,'og:description':desc,'og:locale':LOCALES[lang]}
        if base:
            og.update({'og:url':urls[lang],'og:image':image,'og:image:type':'image/png','og:image:width':'1200','og:image:height':'630','og:image:alt':'Medar'})
        for key, value in og.items():
            meta(key, value, True)
        for code, locale in LOCALES.items():
            if code != lang:
                meta('og:locale:alternate', locale, True)
        twitter = {'twitter:card':'summary_large_image' if base else 'summary','twitter:title':title,'twitter:description':desc}
        if base:
            twitter.update({'twitter:image':image,'twitter:image:alt':'Medar'})
        for key, value in twitter.items():
            meta(key, value)
        if indexable:
            data = {'@context':'https://schema.org','@type':'WebSite','@id':base+'/#website','name':'Medar','url':urls['fa-AF'],'inLanguage':list(ROUTES)}
            tags.append('<script type="application/ld+json">'+json.dumps(data, ensure_ascii=False).replace('<','\\u003c')+'</script>')
        text = text.replace('</head>', '\n'+'\n'.join(tags)+'\n</head>')
        page.write_text(text, encoding='utf-8')
        for link in re.findall(r'(?:href|src)="([^"]+)"', text):
            if link.startswith(('https://', '#')):
                continue
            target = page.parent / link
            if target.is_dir():
                target /= 'index.html'
            assert target.is_file(), (page, link)
    css = out / 'assets/site.css'
    css.write_text(css.read_text(encoding='utf-8').replace('url("/assets/', 'url("./'), encoding='utf-8')
    robots = 'User-agent: *\nAllow: /\n'
    if indexable:
        robots += f'Sitemap: {base}/sitemap.xml\n'
        sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
        for url in urls.values():
            ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = url
        ET.ElementTree(sitemap).write(out / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    (out / 'robots.txt').write_text(robots, encoding='utf-8')
    (out / '.nojekyll').touch()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--base-url')
    mode.add_argument('--vercel', action='store_true', help='Build non-indexable Vercel review artifact')
    parser.add_argument('--indexable', action='store_true')
    parser.add_argument('--out', type=Path, default=Path('_pages'))
    args = parser.parse_args()
    build(vercel_base(os.environ) if args.vercel else args.base_url, args.indexable, args.out, vercel=args.vercel)
