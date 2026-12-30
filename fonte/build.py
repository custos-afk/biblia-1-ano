#!/usr/bin/env python3
"""Monta o app: injeta plan.json no HTML e gera ícones, manifest e sw.js.
Uso: python3 build.py <pasta_build_com_plan.json> <pasta_saida>"""
import json, sys, os
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
plan = open(os.path.join(src, 'plan.json'), encoding='utf-8').read()
json.loads(plan)
plan = plan.replace('<', '\\u003c')
html = open(os.path.join(here, 'src', 'app.html'), encoding='utf-8').read().replace('__PLAN__', plan)
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html)

def icon(size, path):
    S = size * 4
    im = Image.new('RGB', (S, S), (36, 87, 138))
    d = ImageDraw.Draw(im)
    # livro aberto em bege
    m = S * 0.18; top = S * 0.30; bot = S * 0.74; mid = S / 2
    d.polygon([(m, top), (mid - S*0.02, top + S*0.05), (mid - S*0.02, bot + S*0.03), (m, bot - S*0.02)], fill=(242, 231, 211))
    d.polygon([(S - m, top), (mid + S*0.02, top + S*0.05), (mid + S*0.02, bot + S*0.03), (S - m, bot - S*0.02)], fill=(242, 231, 211))
    # marcador
    d.polygon([(mid + S*0.10, top + S*0.02), (mid + S*0.17, top + S*0.02), (mid + S*0.17, top + S*0.30), (mid + S*0.135, top + S*0.26), (mid + S*0.10, top + S*0.30)], fill=(60, 138, 90))
    for i in range(3):
        y = top + S*0.12 + i * S*0.09
        d.line([(m + S*0.06, y), (mid - S*0.08, y + S*0.012)], fill=(190, 170, 140), width=max(2, S//90))
    im.resize((size, size), Image.LANCZOS).save(path)
for sz in (180, 192, 512):
    icon(sz, os.path.join(out, f'icon-{sz}.png'))

manifest = {
  "name": "Minha Bíblia em 1 Ano", "short_name": "Bíblia 1 Ano", "lang": "pt-BR",
  "start_url": "./index.html", "scope": "./", "display": "standalone",
  "background_color": "#f4eee3", "theme_color": "#24578a",
  "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]
}
json.dump(manifest, open(os.path.join(out, 'manifest.webmanifest'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(os.path.join(out, 'sw.js'), 'w').write("""// Guarda o app para funcionar sem internet (o texto bíblico continua no JW.ORG).
const CACHE = 'mb1a-v1';
const FILES = ['./', './index.html', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(r => { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); return r; }).catch(() => caches.match(e.request).then(r => r || caches.match('./index.html'))));
});
""")
print('ok', len(html))
