"""Build a static Pages artifact; preview is noindex unless explicitly enabled."""
import argparse
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROUTES = {'fa-AF': '', 'ps-AF': 'ps/', 'en': 'en/'}
LOCALES = {'fa-AF': 'fa_AF', 'ps-AF': 'ps_AF', 'en': 'en_US'}
PRODUCTION = 'https://medar.it.com'
PREVIEW = 'https://yasersabri580-oss.github.io/medar'


def build(base, indexable, out):
    base = base.rstrip('/')
    if base not in (PREVIEW, PRODUCTION):
        raise ValueError('Unexpected Pages URL: ' + base)
    if indexable and base != PRODUCTION:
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
        if indexable:
            text = re.sub(r'<span data-preview-only>[^<]*</span>', '', text)
            tags.append(f'<link rel="canonical" href="{urls[lang]}">')
            for code, url in {**urls, 'x-default': urls['fa-AF']}.items():
                tags.append(f'<link rel="alternate" hreflang="{code}" href="{url}">')
        image = base + '/assets/brand/social.png'
        for key, value in {'og:type':'website','og:site_name':'Medar','og:title':title,'og:description':desc,'og:url':urls[lang],'og:locale':LOCALES[lang],'og:image':image,'og:image:type':'image/png','og:image:width':'1200','og:image:height':'630','og:image:alt':'Medar'}.items():
            meta(key, value, True)
        for code, locale in LOCALES.items():
            if code != lang:
                meta('og:locale:alternate', locale, True)
        for key, value in {'twitter:card':'summary_large_image','twitter:title':title,'twitter:description':desc,'twitter:image':image,'twitter:image:alt':'Medar'}.items():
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
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--indexable', action='store_true')
    parser.add_argument('--out', type=Path, default=Path('_pages'))
    args = parser.parse_args()
    build(args.base_url, args.indexable, args.out)
