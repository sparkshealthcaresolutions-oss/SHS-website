"""Create lossless WebP derivatives; originals remain untouched. Requires Pillow."""
from pathlib import Path
from html.parser import HTMLParser
import hashlib,json
from PIL import Image
ROOT=Path(__file__).resolve().parent
# Local working tree or portable repository.
D=ROOT/'dist' if (ROOT/'dist').is_dir() else ROOT
class Images(HTMLParser):
 def handle_starttag(self,tag,attrs):
  if tag=='img':
   for k,v in attrs:
    if k in ('src','data-art-light','data-art-dark') and v and v.endswith('.png'): sources.add(v)
sources=set()
if (ROOT/'image-manifest.json').exists():sources.update(json.loads((ROOT/'image-manifest.json').read_text()))
for page in D.rglob('*.html'):
 if 'social-preview' not in page.name: Images().feed(page.read_text())
sources.update(['/assets/shs-head-navy-nose.png','/assets/cognitive-wellness-navy-nose.png'])
manifest={};before=after=0
for url in sorted(sources):
 path=D/url.lstrip('/');raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest()
 with Image.open(path) as image:
  width,height=image.size
  if width<400:continue
  variants=[]
  for w in sorted(set(min(width,n) for n in (640,1280,1920))):
   name=f'{path.stem}-{digest[:10]}-{w}.webp'
   out=path.with_name(name)
   if not out.exists():
    resized=image.convert('RGBA').resize((w,round(height*w/width)),Image.Resampling.LANCZOS)
    resized.save(out,'WEBP',lossless=True,method=6)
   variants.append({'url':'/assets/'+name,'width':w,'height':round(height*w/width),'bytes':out.stat().st_size})
  manifest[url]={'sha256':digest,'width':width,'height':height,'variants':variants}
  before+=len(raw);after+=variants[min(1,len(variants)-1)]['bytes']
(ROOT/'image-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(f'{len(manifest)} original images: {before/1e6:.1f} MB; medium WebP variants: {after/1e6:.1f} MB ({(1-after/before)*100:.0f}% smaller).')
