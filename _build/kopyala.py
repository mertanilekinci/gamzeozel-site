#!/usr/bin/env python3
"""psikologgamzeozel.com'un yayindaki halini BIREBIR statik kopyalar (HTML + CSS/JS/font/gorsel).
Gercek tarayici (Chromium) masaustu ve mobilde her sayfayi acar, yuklenen tum dosyalari kaydeder.
Cikti: _build/ham/ (islenmemis). Tek seferlik tasima icin."""
import asyncio, json, os, re, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from playwright.async_api import async_playwright
B = 'https://psikologgamzeozel.com'; HOST = 'psikologgamzeozel.com'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ham')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60).read()
def local(u):
    p = urllib.parse.urlparse(u); path = urllib.parse.unquote(p.path)
    if path.endswith('/') or path == '': path += 'index.html'
    return os.path.join(OUT, path.lstrip('/'))
urls = set([B + '/'])
for sm in ['/wp-sitemap.xml', '/sitemap_index.xml', '/sitemap.xml', '/page-sitemap.xml', '/post-sitemap.xml']:
    try:
        x = get(B + sm).decode('utf-8', 'ignore')
        for loc in re.findall(r'<loc>([^<]+)</loc>', x):
            if loc.endswith('.xml'):
                try: urls.update(l for l in re.findall(r'<loc>([^<]+)</loc>', get(loc).decode('utf-8', 'ignore')) if not l.endswith('.xml'))
                except Exception as e: print('HATA', loc, e)
            else: urls.add(loc)
    except Exception as e: print('sitemap yok', sm, e)
for t in ['pages', 'posts']:
    try:
        for it in json.loads(get(f'{B}/wp-json/wp/v2/{t}?per_page=100&_fields=link,status')): urls.add(it['link'])
    except Exception as e: print('HATA', t, e)
urls = sorted(u for u in urls if urllib.parse.urlparse(u).netloc.endswith(HOST))
print(len(urls), 'sayfa:', *urls, sep='\n  ')
assets = set(); pages = {}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for vp in [{'width': 1440, 'height': 900}, {'width': 390, 'height': 844}]:
            ctx = await b.new_context(viewport=vp, user_agent=UA)
            pg = await ctx.new_page()
            pg.on('request', lambda r: assets.add(r.url) if urllib.parse.urlparse(r.url).netloc.endswith(HOST) else None)
            for u in urls:
                try:
                    resp = await pg.goto(u, wait_until='networkidle', timeout=90000)
                    for y in range(0, 20000, 600):
                        await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(120)
                    await pg.wait_for_timeout(1500)
                    if vp['width'] == 1440: pages[u] = resp.status
                except Exception as e: print('HATA sayfa', u, e)
            await ctx.close()
        await b.close()
asyncio.run(main())
# sayfalarin ORIJINAL HTML'i (render edilmis DOM degil)
for u in urls:
    try:
        f = local(u); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(get(u))
    except Exception as e: print('HATA html', u, e)
# varliklar + CSS icindeki url()'ler
seen = set(); queue = [a for a in assets if not a.rstrip('/').startswith(B + '/wp-json') and 'admin-ajax' not in a]
while queue:
    a = queue.pop(); clean = a.split('#')[0]
    key = clean.split('?')[0]
    if key in seen: continue
    seen.add(key)
    path = urllib.parse.urlparse(key).path
    if path.endswith('/') or path == '' : continue  # sayfalar yukarida
    try:
        data = get(clean)
    except Exception as e:
        print('HATA', clean, e); continue
    f = local(key); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(data)
    if path.endswith('.css'):
        for ref in re.findall(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', data.decode('utf-8', 'ignore')):
            if ref.startswith('data:'): continue
            full = urllib.parse.urljoin(clean, ref)
            if urllib.parse.urlparse(full).netloc.endswith(HOST): queue.append(full)
json.dump({'sayfalar': pages, 'varlik': sorted(seen)}, open(os.path.join(OUT, '_liste.json'), 'w'), indent=1)
print(len(pages), 'sayfa,', len(seen), 'dosya')
