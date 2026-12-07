"""Validate generated SEO output. Run after python3 build.py."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
import xml.etree.ElementTree as ET

class Head(HTMLParser):
    def __init__(self):
        super().__init__(); self.canonicals=[]; self.meta={}; self.in_title=False; self.title=''
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='link' and a.get('rel')=='canonical': self.canonicals.append(a['href'])
        if tag=='meta':
            key=a.get('name',a.get('property'))
            if key:
                assert key not in self.meta, f'Duplicate metadata: {key}'
                self.meta[key]=a.get('content','')
        if tag=='title': self.in_title=True
    def handle_endtag(self, tag):
        if tag=='title': self.in_title=False
    def handle_data(self, data):
        if self.in_title: self.title+=data

root=Path(__file__).resolve().parent
seo=json.loads((root/'seo.json').read_text())
content=json.loads((root/'content.json').read_text())
base=seo['base_url'].rstrip('/')
urls=[]; titles=[]
for key in content:
    if key in seo.get("hidden_pages",[]):
        assert not (root/(unquote(key)+".html")).exists(), "Hidden page remains public"
        continue
    path=root/('index.html' if key=='home' else unquote(key)+'.html')
    head=Head(); head.feed(path.read_text())
    url=base+('/' if key=='home' else '/'+key)
    assert head.canonicals==[url], (key,head.canonicals)
    assert head.title.strip() and head.meta['description'].strip(), key
    assert head.meta['og:url']==url, key
    assert head.meta['og:description']==head.meta['description']==head.meta['twitter:description'], key
    assert head.meta['og:title']==head.meta['twitter:title'], key
    assert head.meta['og:image']==head.meta['twitter:image'], key
    assert head.meta['og:image:alt']==head.meta['twitter:image:alt'], key
    image=urlsplit(head.meta['og:image'])
    assert image.scheme=='https', key
    if image.netloc==urlsplit(base).netloc:
        assert (root/unquote(image.path.lstrip('/'))).is_file(), image.path
    urls.append(url); titles.append(head.title)
assert len(titles)==len(set(titles)), 'Duplicate page titles'
locs=[el.text for el in ET.parse(root/'sitemap.xml').findall('{*}url/{*}loc')]
assert sorted(locs)==sorted(urls), 'Sitemap must match canonical page URLs'
assert 'Sitemap: '+base+'/sitemap.xml' in (root/'robots.txt').read_text()
print(f'Validated SEO for {len(urls)} pages: titles, descriptions, canonicals, social images, sitemap, and robots.txt.')
