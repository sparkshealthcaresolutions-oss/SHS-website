"""Apply pre-generated image derivatives without runtime dependencies."""
import json,re,html
from pathlib import Path

def enhance(page,manifest):
 def image(match):
  tag=match.group(0)
  attrs=dict(re.findall(r'([\w-]+)="([^"]*)"',tag))
  if attrs.get('src') not in manifest:return tag
  def variant(url):
   item=manifest[url]; v=item['variants']; chosen=v[min(1,len(v)-1)]
   return chosen['url'], ', '.join(f"{x['url']} {x['width']}w" for x in v),item
  src,srcset,item=variant(attrs['src'])
  attrs.update(src=src,srcset=srcset,sizes='(min-width: 1001px) 640px, 90vw',width=str(item['width']),height=str(item['height']),decoding='async')
  for mode in ('light','dark'):
   key='data-art-'+mode
   if attrs.get(key) in manifest:
    url,choices,info=variant(attrs[key])
    attrs.update({key:url,key+'-srcset':choices,key+'-width':str(info['width']),key+'-height':str(info['height'])})
  return '<img '+ ' '.join(f'{key}="{html.escape(html.unescape(value),quote=True)}"' for key,value in attrs.items())+'>'
 return re.sub(r'<img\b[^>]*>',image,page)

def write_css(output,manifest):
 lines=['/* Generated from approved artwork; do not edit by hand. */']
 for selector,name in [('html','cognitive-wellness-navy-nose.png'),('html[data-design-palette="dark"]','shs-head-navy-nose.png')]:
  items=manifest['/assets/'+name]['variants'];low=items[0]['url'];high=items[min(1,len(items)-1)]['url']
  lines.append(f'{selector}{{--head-art:url("{high}");--head-art:image-set(url("{low}") 1x,url("{high}") 2x)}}')
 (output/'responsive-art.css').write_text('\n'.join(lines)+'\n')
