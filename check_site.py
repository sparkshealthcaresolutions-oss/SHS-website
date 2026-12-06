"""Fail deployment for missing assets, broken internal links, or basic markup regressions."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,re,runpy
ROOT=Path(__file__).resolve().parent
runpy.run_path(str(ROOT/'check_seo.py'))
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.ids=set();self.links=[];self.assets=[];self.h1=0;self.main=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:
   assert a['id'] not in self.ids, f'Duplicate ID: {a["id"]}'
   self.ids.add(a['id'])
  self.h1+=tag=='h1';self.main+=tag=='main'
  if tag=='a':self.links.append(a.get('href',''))
  if tag=='img':
   assert 'alt' in a, 'Image missing alt attribute'
   self.assets.append(a['src'])
   for key in ('srcset','data-art-light-srcset','data-art-dark-srcset'):
    self.assets.extend(item.strip().split()[0] for item in a.get(key,'').split(',') if item.strip())
   for key in ('data-art-light','data-art-dark'):
    if key in a:self.assets.append(a[key])
   if '.webp' in a['src']:assert all(k in a for k in ('width','height','srcset','sizes'))
  if tag=='script' and 'src' in a:self.assets.append(a['src'])
  if tag=='link' and a.get('rel') in ('stylesheet','icon','apple-touch-icon'):self.assets.append(a['href'])

def local(url):
 path=unquote(urlsplit(url).path)
 if not path or path=='/':return ROOT/'index.html'
 candidate=ROOT/path.lstrip('/')
 return candidate if candidate.suffix else candidate.with_suffix('.html')
pages={}
for path in ROOT.glob('*.html'):
 parser=Page();parser.feed(path.read_text());pages[path]=parser
 assert parser.h1==1 and parser.main==1, f'{path.name}: needs one h1 and main'
for path,page in pages.items():
 for url in page.assets:
  if urlsplit(url).scheme:continue
  assert local(url).is_file(), f'{path.name}: missing asset {url}'
 for url in page.links:
  parsed=urlsplit(url)
  if parsed.scheme or parsed.netloc:continue
  target=local(url) if parsed.path else path
  assert target.exists(), f'{path.name}: broken link {url}'
  if parsed.fragment:assert target in pages and unquote(parsed.fragment) in pages[target].ids, f'{path.name}: missing anchor {url}'
for path in ROOT.glob('*.css'):
 for url in re.findall(r'url\([\'"]?([^\)\'\"]+)',path.read_text()):
  if url.startswith('/'):assert local(url).exists(), f'{path.name}: missing CSS asset {url}'
manifest=json.loads((ROOT/'image-manifest.json').read_text())
for url,info in manifest.items():
 assert hashlib.sha256(local(url).read_bytes()).hexdigest()==info['sha256'], f'Artwork changed: rerun optimize_images.py for {url}'
 for variant in info['variants']:assert local(variant['url']).is_file(), f'Missing derivative: {variant["url"]}'
print(f'Validated {len(pages)} pages: links, anchors, image variants, styles, headings, and original artwork fingerprints.')
