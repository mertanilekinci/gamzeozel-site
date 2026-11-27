#!/usr/bin/env python3
"""_build/ham/ (yayindaki sitenin birebir kopyasi) -> repo koku.
Gorunum DEGISMEZ: yalnizca WordPress'e ait gorunmez etiketler ve 'Yonetim girisi' linki kaldirilir.
Bundan sonra degisiklikler dogrudan repo kokundeki HTML/CSS dosyalarinda yapilir; bu script tekrar calistirilmaz."""
import os, re, shutil, glob, datetime
D = os.path.dirname(os.path.abspath(__file__)); HAM = os.path.join(D, 'ham'); OUT = os.path.dirname(D)
B = 'https://psikologgamzeozel.com'
pages = []
for f in glob.glob(HAM + '/**/*', recursive=True):
    if os.path.isdir(f) or f.endswith('_liste.json'): continue
    rel = os.path.relpath(f, HAM); dst = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if rel.endswith('index.html'):
        h = open(f, encoding='utf-8').read()
        n0 = len(h)
        h = re.sub(r'<link rel="(?:alternate)" title="(?:JSON|oEmbed \(JSON\)|oEmbed \(XML\))"[^>]*/>\n?', '', h)
        h = re.sub(r'<link rel="https://api\.w\.org/"[^>]*/>\n?', '', h)
        h = re.sub(r"<link rel='dns-prefetch' href='//cdn-reach\.hostinger\.com' />\n?", '', h)
        h = re.sub(r'<script[^>]*id="hostinger-reach-embed-js"[^>]*></script>\n?', '', h)
        h = re.sub(r'<script type="speculationrules">.*?</script>\n?', '', h, flags=re.S)
        h = re.sub(r'<style>\s*#wpadminbar #wp-admin-bar-amelia-menu.*?</style>\n?', '', h, flags=re.S)
        h = re.sub(r'\s*<a class="admin-link" href="[^"]*wp-login\.php"[^>]*>[^<]*</a>', '', h)
        assert 'wp-login' not in h and 'wp-json' not in h, (rel, re.findall(r'.{60}wp-(?:login|json).{60}', h)[:2])
        open(dst, 'w', encoding='utf-8').write(h)
        url = B + '/' + rel[:-10].replace(os.sep, '/')
        pages.append(url); print(rel, n0 - len(h), 'byte WP etiketi silindi')
    else:
        shutil.copy2(f, dst)
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: https://psikologgamzeozel.com/sitemap.xml\n')
open(os.path.join(OUT, 'google6802f3affcee61a9.html'), 'w').write('google-site-verification: google6802f3affcee61a9.html')
names = {'online-danismanlik/': 'Online Danışmanlık', 'adana-bireysel-danismanlik/': 'Adana Bireysel Danışmanlık', 'adana-cift-danismanligi/': 'Adana Çift Danışmanlığı',
         'adana-cinsel-danismanlik/': 'Adana Cinsel Danışmanlık', 'adana-psikolog/': 'Adana Psikolog Gamze Özel', 'yazilar/': 'Yazılar', 'medya/': 'Medya', '': 'Anasayfa'}
open(os.path.join(OUT, 'llms.txt'), 'w').write('# psikologgamzeozel.com\n\n\n## Pages\n\n' + ''.join(f'- [{t}]({B}/{p})\n' for p, t in names.items()))
today = datetime.date.today().isoformat()
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in sorted(pages, key=len)) + '</urlset>\n')
open(os.path.join(OUT, '.htaccess'), 'w').write('''Options -Indexes
DirectoryIndex index.html
ErrorDocument 404 /index.html
<FilesMatch "\\.(php|phtml|phar|sql|zip|tar|gz|bak)$">
  Require all denied
</FilesMatch>
<IfModule mod_rewrite.c>
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
RewriteCond %{HTTP_HOST} ^www\\.(.+)$ [NC]
RewriteRule ^ https://%1%{REQUEST_URI} [L,R=301]
RewriteRule ^(wp-admin|wp-login\\.php|xmlrpc\\.php|wp-json)(/|$) - [F,L]
RewriteRule ^(_build|\\.github|\\.git)(/|$) - [F,L]
RewriteRule (^|/)README\\.md$ - [F,L]
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(sitemap_index\\.xml|wp-sitemap\\.xml)$ /sitemap.xml [L,R=301]
</IfModule>
<IfModule mod_headers.c>
Header set X-Content-Type-Options "nosniff"
Header set X-Frame-Options "SAMEORIGIN"
Header set Referrer-Policy "strict-origin-when-cross-origin"
</IfModule>
<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType text/css "access plus 7 days"
ExpiresByType image/jpeg "access plus 90 days"
ExpiresByType text/html "access plus 0 seconds"
</IfModule>
''')
print(len(pages), 'sayfa yazildi')
