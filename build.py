from pathlib import Path
import json,shutil,html,re,hashlib
from performance import enhance,write_css
R=Path(__file__).resolve().parent;D=R;A=D/'assets'
content=json.loads((R/'content.json').read_text())
labels={'home':'Home','researchers-%26-innovators':'Researchers & Innovators','mental-health-experts':'Mental Health Experts','funders-%26-advocates':'Stakeholder Organizations','ecosystem':'Ecosystem','about':'About'}
images={'home':'cognitive-wellness-extended','about':'building-connections','ecosystem':'collaborative-intelligence','researchers-%26-innovators':'holistic-integration','mental-health-experts':'collaborative-intelligence','funders-%26-advocates':'growth-and-vitality'}
seo=json.loads((R/'seo.json').read_text())
# Keep hidden content in the source, but remove it from public output.
for hidden in seo.get('hidden_pages',[]):
 content.pop(hidden,None)
 hidden_file=D/(hidden.replace('%26','&')+'.html')
 hidden_file.unlink(missing_ok=True)
 hidden_index=D/hidden.replace('%26','&')/'index.html'
 hidden_index.unlink(missing_ok=True)
base_url=seo['base_url'].rstrip('/')
if not re.fullmatch(r'https://[^/?#]+',base_url):raise ValueError('SEO base_url must be an HTTPS origin')
manifest=json.loads((R/'image-manifest.json').read_text())
write_css(D,manifest)
shutil.copy2(A/'favicon-thin-s-v5.ico',D/'favicon.ico')
E=html.escape
routes={k:'/' if k=='home' else '/'+k for k in labels}
def link(k):return routes[k]
def a(k, fragment=""):return f'<a href="{link(k)}{fragment}">{E(labels[k])}</a>'
def slug(s):return re.sub('[^a-z0-9]+','-',s.lower()).strip('-')
def img(name,cls='',alt='',lazy=True):
 variants=f' data-art-light="/assets/{name}.png" data-art-dark="/assets/{name}-dark.png"' if name not in {'cognitive-wellness','cognitive-wellness-extended'} and (A/(name+'-dark.png')).exists() else ''
 if name=='cognitive-wellness-extended':variants=' data-art-light="/assets/cognitive-wellness-navy-nose.png" data-art-dark="/assets/shs-head-navy-nose.png"'
 if name=='human-centered-care':variants=' data-art-light="/assets/human-centered-care.png" data-art-dark="/assets/human-centered-care-orbs-dark.png"'
 if name=='collaborative-intelligence':variants=' data-art-light="/assets/collaborative-intelligence.png" data-art-dark="/assets/therapy-stained-glass-90d73d1355-dark.png"'
 if name=='scientific-discovery':variants=' data-art-light="/assets/scientific-discovery.png" data-art-dark="/assets/microscope-ba66d3b6cc-dark.png"'
 if name=='building-connections':
  variants=' data-art-light="/assets/bridge-328cf03bf9.png" data-art-dark="/assets/bridge-328cf03bf9.png"'
  name='bridge-328cf03bf9'
 if name=='growth-and-vitality':variants=' data-art-light="/assets/growth-and-vitality.png" data-art-dark="/assets/tree-bae87afa93-dark.png"'
 if name=='logo':variants=' data-art-light="/assets/logo.png" data-art-dark="/assets/logo-reverse-horizontal.svg"'
 if name=='cognitive-wellness-extended':name='shs-head-navy-nose'
 initial_src=re.search(r'data-art-dark="([^"]+)"',variants).group(1) if variants else '/assets/'+name+'.png'
 return f'<img{variants} class="{cls}" src="{initial_src}" alt="{E(alt)}" '+('loading="lazy"' if lazy else 'fetchpriority="high"')+'>'
def paras(blocks):return ''.join(f'<{"h3" if t=="h4" else t}>{E(v)}</{"h3" if t=="h4" else t}>' for t,v in blocks)
def page_surfaces(page, key):
 # Section colors follow the content, independently of saved theme preferences.
 dark_ids={'what-we-do','integrating-discovery-with-mental-health-care','our-vision'}
 surfaces=[]
 section_index=-1
 def tag(match):
  nonlocal section_index
  value=match.group(0)
  if value.startswith('<section'):
   sid=re.search(r'id="([^"]+)"',value)
   if surfaces:surface=surfaces[-1]
   else:
    section_index+=1
    if key=='home':surface='dark' if sid and sid.group(1) in dark_ids else 'light'
    elif key=='about':surface='dark' if section_index%2==0 or 'contact-section' in value else 'light'
    else:surface='dark' if section_index%2 or 'contact-section' in value else 'light'
   surfaces.append(surface)
   value=value.replace('<section','<section data-surface="'+surface+'"',1)
  elif value.startswith('</section'):
   surfaces.pop()
  elif value.startswith('<img'):
   mode=surfaces[-1] if surfaces else 'light'
   source=re.search(r'data-art-'+mode+r'="([^"]+)"',value)
   if source:value=re.sub(r'(?<![\w-])src="[^"]*"','src="'+source.group(1)+'"',value)
  return value
 page=page.replace('data-design-palette="dark"','data-design-palette="gold"',1)
 return re.sub(r'<section\b[^>]*>|</section>|<img\b[^>]*>',tag,page)

def render_home_sections(sections):
 out=''
 illustrations={
  'Advancing Biological Discovery in Mental Health':'overcoming-challenges',
  'Integrating Discovery with Mental Health Care':'community-garden',
  'Building a Precision Medicine Ecosystem for Mental Health':'collaborative-intelligence',
 }
 partner_routes=['researchers-%26-innovators','mental-health-experts','funders-%26-advocates']
 for heading,bs in sections:
  sid=slug(heading)
  if heading=='Our Vision':
   out+=f'<section class="contact-section home-vision" id="{sid}"><div class="wrap contact-inner"><h2>{E(heading)}</h2>'+paras([(t,v) for t,v in bs if t=='p'])
   cta=next(v for t,v in bs if t=='cta')
   out+=f'<a class="button light" href="mailto:info@sparkshealthcaresolutions.com">{E(cta)}</a></div></section>'
  elif heading=='Explore more':
   names=[v for t,v in bs if t=='h4']
   out+=f'<section class="section home-partners" id="{sid}"><div class="wrap"><span class="gold-rule"></span><h2>{E(heading)}</h2><div class="partner-links">'
   out+=''.join(f'<a class="button partner-link" href="/{route}">{E(name)}</a>' for name,route in zip(names,partner_routes))
   out+='</div></div></section>'
  elif heading=='What We Do':
   introduction=[];groups=[]
   for t,v in bs:
    if t=='h4':groups.append([v,[]])
    elif groups:groups[-1][1].append((t,v))
    else:introduction.append((t,v))
   out+=f'<section class="section home-services" id="{sid}"><div class="wrap"><div class="section-heading"><div><span class="gold-rule"></span><h2>{E(heading)}</h2></div><div class="section-intro">'+paras(introduction)+'</div></div><div class="content-grid three">'
   for name,ps in groups:out+=f'<article class="content-item"><h3>{E(name)}</h3>'+paras(ps)+'</article>'
   out+='</div></div></section>'
  else:
   eyebrow=next((v for t,v in bs if t=='eyebrow'),None)
   out+=f'<section class="section home-feature" id="{sid}"><div class="wrap feature-split">'+img(illustrations[heading],cls='feature-art',alt='')+'<div>'
   if eyebrow:out+=f'<p class="eyebrow">{E(eyebrow)}</p>'
   out+=f'<h2>{E(heading)}</h2>'+paras([(t,v) for t,v in bs if t=='p'])+'</div></div></section>'
 return out
nav='<a href="/" class="brand" aria-label="Sparks Healthcare Solutions home"><img data-art-light="/assets/logo.png" data-art-dark="/assets/logo-reverse-horizontal.svg" src="/assets/logo-reverse-horizontal.svg" alt="Sparks Healthcare Solutions" width="250" height="87"></a><button class="menu-toggle" aria-expanded="false" aria-controls="navigation">Menu</button><nav id="navigation" aria-label="Main navigation">'+a('home')+'<details class="dropdown"><summary>Who We Work With</summary><div>'+''.join(a(k) for k in list(labels)[1:4])+'</div></details>'+a('about')+'<a class="button small" href="mailto:info@sparkshealthcaresolutions.com">Get in Touch</a></nav>'
for key,blocks in content.items():
 sections=[];intro=[]
 for t,v in blocks:
  if t=='h2':sections.append([v,[]])
  elif sections:sections[-1][1].append((t,v))
  else:intro.append((t,v))
 title=intro[0][1];title=title.title() if title.isupper() else title.replace('ECOSYSTEM','Ecosystem').replace('PHENOTYPES','Phenotypes')
 titlehtml=E(title)
 if key=='home':titlehtml='Making <span>Precision Medicine</span> Work for Mental Health'
 kicker='SCIENCE + CARE + LIVED EXPERIENCE' if key=='home' else labels[key].upper()
 hero=f'<section class="hero wrap {"home-hero" if key=="home" else "inner-hero"}"><div class="hero-copy"><p class="eyebrow">{E(kicker)}</p><h1>{titlehtml}</h1>'
 if key=='home':
  hero+=f'<p class="hero-deck">{E(intro[1][1])}</p>'
 else:hero+=paras(intro[1:])
 hero+='</div><div class="hero-art">'+img(images[key],alt='',lazy=False)+'</div></section>'

 body=render_home_sections(sections) if key=='home' else ''
 for idx,(heading,bs) in enumerate(sections if key!='home' else []):
  sid=slug(heading);cta=heading=='Advancing Discovery Together' or heading.startswith(('Let’s',"Let's")); groups=[];opening=[]
  for t,v in bs:
   if t=='h4':groups.append([v,[]])
   elif groups:groups[-1][1].append((t,v))
   else:opening.append((t,v))
  if cta:
   cta_label=next((v for t,v in bs if t=='cta'),'Start a collaboration')
   body+=f'<section class="contact-section" id="{sid}"><div class="wrap contact-inner"><h2>{E(heading)}</h2>'+paras([(t,v) for t,v in bs if t!='cta'])+f'<a class="button light" href="mailto:info@sparkshealthcaresolutions.com">{E(cta_label)}</a></div></section>';continue
  if key=='about' and heading=='Understanding Neuropsychiatric Symptoms Across Disease Boundaries':
   body+=f'<section class="section about-illness" id="{sid}"><div class="wrap feature-split">'+img('human-centered-care',cls='feature-art',alt='')+'<div><p class="eyebrow">HOW WE THINK ABOUT ILLNESS</p>'+f'<h2>{E(heading)}</h2>'+paras(bs)+'</div></div></section>'
   continue
  split=(not groups or len(groups)==1) and key=='home'
  style='soft' if idx%3==1 else ''
  body+=f'<section class="section {style}" id="{sid}"><div class="wrap">'
  if split:
   illustration='holistic-integration' if idx==1 else 'collaborative-intelligence'
   body+='<div class="feature-split">'+img(illustration,alt='',cls='feature-art')+'<div><p class="eyebrow">'+('A MORE CONNECTED PERSPECTIVE' if idx==1 else 'DISCOVERY THROUGH CONNECTION')+f'</p><h2>{E(heading)}</h2>'+paras(bs)
   if idx==1:body+='<a class="text-link" href="/about">Learn more about our approach</a>'
   elif "ecosystem" in content:body+='<a class="text-link" href="/ecosystem">Explore the ecosystem</a>'
   body+='</div></div>'
  else:
   heading_html=E(heading).replace("Mental Health Experts", '<span class="keep-together">Mental Health Experts</span>')
   body+=f'<div class="section-heading"><div><span class="gold-rule"></span><h2>{heading_html}</h2></div><div class="section-intro">'+paras(opening)+'</div></div>'
   if groups:
    layout='three' if len(groups)==3 else 'two' if len(groups)==2 else 'rows'
    if heading in {'Meet the Team','Leadership','Collaborators'}:layout='team'
    approach_columns=key=='about' and heading=='Our Approach'
    if approach_columns:layout='rows approach-columns'
    body+=f'<div class="content-grid {layout}">'
    if approach_columns:body+='<div class="approach-column">'
    for j,(name,ps) in enumerate(groups):
     if approach_columns and j==3:body+='</div><div class="approach-column">'
     partner=key=='home' and idx==2
     body+='<article class="content-item">'
     if partner:body+=img(images[list(labels)[j+1]],cls='partner-art',alt='')
     elif key=='home':body+=f'<span class="motif motif-{j}" aria-hidden="true"><i></i><i></i><i></i></span>'
     description=paras(ps)
     if key=='about' and name.startswith('Ellie Volckhausen'):description=description.replace('BØLT Creative','<a class="bio-link" href="https://bolt-studios.com/">BØLT Creative</a>')
     display_name=E(name).replace(' / BØLT, ', ' / BØLT<br>') if key=='about' and name.startswith('Ellie Volckhausen') else E(name)
     body+=f'<h3>{display_name}</h3>'+description
     if partner:body+=f'<a class="text-link" href="{list(routes.values())[j+1]}">Explore partnership</a>'
     if key=='ecosystem' and name=='PM4MH':body+='<a class="button pm4mh-contact" href="mailto:mary@sparkshealthcaresolutions.com">Learn more about PM4MH</a>'
     body+='</article>'
    if approach_columns:body+='</div>'
    body+='</div>'
   elif opening:pass
  body+='</div></section>'
 footer='<footer><div class="wrap footer-grid"><div>'+'<img class="footer-logo" src="/assets/footer-logo-stacked.svg" alt="Sparks Healthcare Solutions" width="140" height="122" loading="lazy">'+'<p>Making Precision Medicine<br>Work for Mental Health</p></div><div><h3>Explore</h3>'+a('home', '#top')+a('about', '#top')+'</div><div><h3>Who We Work With</h3>'+''.join(a(k, '#top') for k in list(labels)[1:4])+'</div><div><h3>Let’s connect</h3><a href="mailto:info@sparkshealthcaresolutions.com">info@sparkshealthcaresolutions.com</a></div></div><div class="wrap footer-bottom">© 2026 Sparks Healthcare Solutions, LLC. All rights reserved.</div></footer>'
 page='<!doctype html><html lang="en" data-design-layout="atelier" data-design-palette="dark" data-design-font="manrope"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+E(labels[key])+' | Sparks Healthcare Solutions</title><meta name="description" content="'+E(next(v for t,v in intro if t=='p'))+'"><link rel="stylesheet" href="/style.css"><script src="/app.js" defer></script></head><body id="top" data-page="'+key+'"><a class="skip" href="#main">Skip to content</a><header><div class="wrap header-inner">'+nav+'</div></header><main id="main" tabindex="-1">'+hero+body+'</main>'+footer+'</body></html>'
 override=seo.get('pages',{}).get(key,{})
 title=override.get('title',next(v for t,v in intro if t=='h1')+' | '+seo['site_name'])
 social_title=override.get('social_title',next(v for t,v in intro if t=='h1') if key=='home' else title)
 description=override.get('description',next(v for t,v in intro if t=='p'))
 canonical=base_url+routes[key]
 image=override.get('social_image',seo['social_image'])
 image_url=image if image.startswith('https://') else base_url+image
 image_alt=override.get('social_image_alt',seo['social_image_alt'])
 page=re.sub(r'<title>.*?</title>',lambda _: '<title>'+E(title)+'</title>',page,count=1)
 page=re.sub(r'<meta name="description" content="[^"]*">',lambda _: '<meta name="description" content="'+E(description)+'">',page,count=1)
 metadata='<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-thin-s-v5-32.png"><link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-thin-s-v5-180.png">'
 metadata+='<link rel="icon" type="image/svg+xml" sizes="any" href="/assets/favicon-thin-s-v5.svg"><link rel="shortcut icon" href="/favicon.ico">'
 metadata+='<link rel="canonical" href="'+E(canonical)+'">'
 for name,value in [('og:type','website'),('og:site_name',seo['site_name']),('og:title',social_title),('og:description',description),('og:url',canonical),('og:image',image_url),('og:image:width',str(override.get('social_image_width',seo['social_image_width']))),('og:image:height',str(override.get('social_image_height',seo['social_image_height']))),('og:image:alt',image_alt)]:
  metadata+='<meta property="'+name+'" content="'+E(value)+'">'
 for name,value in [('twitter:card','summary_large_image'),('twitter:title',social_title),('twitter:description',description),('twitter:image',image_url),('twitter:image:alt',image_alt)]:
  metadata+='<meta name="'+name+'" content="'+E(value)+'">'
 page=page_surfaces(page,key)
 page=enhance(page,manifest)
 page=page.replace('</head>',metadata+'<link rel="stylesheet" href="/font-options.css"><link rel="stylesheet" href="/responsive-art.css"></head>')
 for asset in ['style.css','app.js','font-options.css','responsive-art.css']:
  version=hashlib.sha256((D/asset).read_bytes()).hexdigest()[:12]
  page=page.replace('/'+asset+'"','/'+asset+'?v='+version+'"')
 target=D/('index.html' if key=='home' else key.replace('%26','&')+'.html');target.write_text(page)
# Reuse the last rendered shell so the error page has the same theme and navigation.
not_found=re.sub(r'<main\b.*?</main>', '<main id="main" tabindex="-1" class="wrap" style="padding:100px 0;min-height:60vh"><p class="eyebrow">404</p><h1>Page Not Found</h1><p>The page may have moved or the link may be out of date.</p><p><a class="button" href="/">Back to Home</a></p></main>', page, flags=re.S)
not_found=re.sub(r'<title>.*?</title>', '<title>Page Not Found | Sparks Healthcare Solutions</title>', not_found)
not_found=re.sub(r'<link rel="canonical"[^>]*>', '', not_found)
not_found=not_found.replace('</head>','<meta name="robots" content="noindex"></head>')
(D/'404.html').write_text(not_found)
# Derive discovery files from the same routes as rendered pages. Do not invent lastmod dates.
sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sitemap+=''.join('  <url><loc>'+E(base_url+routes[key])+'</loc></url>\n' for key in content)
sitemap+='</urlset>\n'
(D/'sitemap.xml').write_text(sitemap)
(D/'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: '+base_url+'/sitemap.xml\n')
print('Built pages, metadata, canonical URLs, sitemap.xml, and robots.txt.')
