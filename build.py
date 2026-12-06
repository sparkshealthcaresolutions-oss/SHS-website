from pathlib import Path
import json,shutil,html,re,hashlib
R=Path(__file__).resolve().parent;D=R;A=D/'assets'
content=json.loads((R/'content.json').read_text())
labels={'home':'Home','researchers-%26-innovators':'Researchers & Innovators','mental-health-experts':'Mental Health Experts','funders-%26-advocates':'Healthcare Organizations','ecosystem':'Ecosystem','about':'About'}
images={'home':'cognitive-wellness-extended','about':'building-connections','ecosystem':'collaborative-intelligence','researchers-%26-innovators':'scientific-discovery','mental-health-experts':'human-centered-care','funders-%26-advocates':'growth-and-vitality'}
E=html.escape
routes={k:'/' if k=='home' else '/'+k for k in labels}
def link(k):return routes[k]
def a(k):return f'<a href="{link(k)}">{E(labels[k])}</a>'
def slug(s):return re.sub('[^a-z0-9]+','-',s.lower()).strip('-')
def img(name,cls='',alt='',lazy=True):
 variants=f' data-art-light="/assets/{name}.png" data-art-dark="/assets/{name}-dark.png"' if name not in {'cognitive-wellness','cognitive-wellness-extended'} and (A/(name+'-dark.png')).exists() else ''
 if name=='cognitive-wellness-extended':variants=' data-art-light="/assets/cognitive-wellness-extended-background-removed.png" data-art-dark="/assets/shs-head-approved.png"'
 if name=='human-centered-care':variants=' data-art-light="/assets/human-centered-care.png" data-art-dark="/assets/human-centered-care-orbs-dark.png"'
 if name=='collaborative-intelligence':variants=' data-art-light="/assets/collaborative-intelligence.png" data-art-dark="/assets/therapy-stained-glass-5609691de7-dark.png"'
 if name=='scientific-discovery':variants=' data-art-light="/assets/scientific-discovery.png" data-art-dark="/assets/microscope-4392701633-dark.png"'
 if name=='building-connections':
  variants=' data-art-light="/assets/bridge-f06858bd7a.png" data-art-dark="/assets/bridge-f06858bd7a.png"'
  name='bridge-f06858bd7a'
 if name=='growth-and-vitality':variants=' data-art-light="/assets/growth-and-vitality.png" data-art-dark="/assets/tree-a57498d3bc-dark.png"'
 if name=='logo':variants=' data-art-light="/assets/logo.png" data-art-dark="/assets/logo-reverse-horizontal.svg"'
 if name=='cognitive-wellness-extended':name='shs-head-approved'
 initial_src=re.search(r'data-art-dark="([^"]+)"',variants).group(1) if variants else '/assets/'+name+'.png'
 return f'<img{variants} class="{cls}" src="{initial_src}" alt="{E(alt)}" '+('loading="lazy"' if lazy else 'fetchpriority="high"')+'>'
def paras(blocks):return ''.join(f'<{"h3" if t=="h4" else t}>{E(v)}</{"h3" if t=="h4" else t}>' for t,v in blocks)
def render_home_sections(sections):
 out=''
 illustrations={
  'Advancing Biological Discovery in Mental Health':'holistic-integration',
  'Integrating Research into Clinical Practice':'human-centered-care',
  'Building a Precision Medicine Ecosystem for Mental Health':'collaborative-intelligence',
 }
 partner_routes=['researchers-%26-innovators','mental-health-experts','funders-%26-advocates']
 for heading,bs in sections:
  sid=slug(heading)
  if heading=='Our Vision':
   out+=f'<section class="contact-section home-vision" id="{sid}"><div class="wrap contact-inner"><h2>{E(heading)}</h2>'+paras([(t,v) for t,v in bs if t=='p'])
   cta=next(v for t,v in bs if t=='cta')
   out+=f'<a class="button light" href="mailto:info@sparkshealthcaresolutions.com">{E(cta)}</a></div></section>'
  elif heading=='Who We Work With':
   names=[v for t,v in bs if t=='h4']
   out+=f'<section class="section home-partners" id="{sid}"><div class="wrap"><span class="gold-rule"></span><h2>{E(heading)}</h2><div class="partner-links">'
   out+=''.join(f'<a class="button partner-link" href="/{route}">{E(name)}<span aria-hidden="true">↗</span></a>' for name,route in zip(names,partner_routes))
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
nav='<a href="/" class="brand" aria-label="Sparks Healthcare Solutions home"><img data-art-light="/assets/logo.png" data-art-dark="/assets/logo-reverse-horizontal.svg" src="/assets/logo-reverse-horizontal.svg" alt="Sparks Healthcare Solutions" width="250" height="87"></a><button class="menu-toggle" aria-expanded="false" aria-controls="navigation">Menu</button><nav id="navigation" aria-label="Main navigation">'+a('home')+''.join(a(k) for k in list(labels)[1:4])+a('ecosystem')+a('about')+'<a class="button small" href="mailto:info@sparkshealthcaresolutions.com">Get in Touch</a></nav>'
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
  hero+=f'<p class="hero-deck">{E(intro[1][1])}</p><section class="hero-statement" aria-label="Our work"><p>{E(intro[2][1])}</p></section>'
 else:hero+=paras(intro[1:])+f'<a class="text-link" href="#{slug(sections[0][0])}">Explore {E(labels[key].lower())}</a>'
 hero+='</div><div class="hero-art">'+img(images[key],alt='',lazy=False)+'</div></section>'

 body=render_home_sections(sections) if key=='home' else ''
 for idx,(heading,bs) in enumerate(sections if key!='home' else []):
  sid=slug(heading);cta=heading.startswith(('Let’s',"Let's")); groups=[];opening=[]
  for t,v in bs:
   if t=='h4':groups.append([v,[]])
   elif groups:groups[-1][1].append((t,v))
   else:opening.append((t,v))
  if cta:
   body+=f'<section class="contact-section" id="{sid}"><div class="wrap contact-inner"><p class="eyebrow">LET’S BUILD WHAT COMES NEXT</p><h2>{E(heading)}</h2>'+paras(bs)+'<a class="button light" href="mailto:info@sparkshealthcaresolutions.com">Start a collaboration</a><a class="email" href="mailto:info@sparkshealthcaresolutions.com">info@sparkshealthcaresolutions.com</a></div></section>';continue
  split=(not groups or len(groups)==1) and key=='home'
  style='soft' if idx%3==1 else ''
  body+=f'<section class="section {style}" id="{sid}"><div class="wrap">'
  if split:
   illustration='holistic-integration' if idx==1 else 'collaborative-intelligence'
   body+='<div class="feature-split">'+img(illustration,alt='',cls='feature-art')+'<div><p class="eyebrow">'+('A MORE CONNECTED PERSPECTIVE' if idx==1 else 'DISCOVERY THROUGH CONNECTION')+f'</p><h2>{E(heading)}</h2>'+paras(bs)
   body+=f'<a class="text-link" href="/{"about" if idx==1 else "ecosystem"}">{"Learn more about our approach" if idx==1 else "Explore the ecosystem"}</a></div></div>'
  else:
   body+=f'<div class="section-heading"><div><span class="gold-rule"></span><h2>{E(heading)}</h2></div><div class="section-intro">'+paras(opening)+'</div></div>'
   if groups:
    layout='three' if len(groups)==3 else 'two' if len(groups)==2 else 'rows'
    if heading=='Meet the Team':layout='team'
    body+=f'<div class="content-grid {layout}">'
    for j,(name,ps) in enumerate(groups):
     partner=key=='home' and idx==2
     body+='<article class="content-item">'
     if partner:body+=img(images[list(labels)[j+1]],cls='partner-art',alt='')
     elif key=='home':body+=f'<span class="motif motif-{j}" aria-hidden="true"><i></i><i></i><i></i></span>'
     description=paras(ps)
     if key=='about' and name.startswith('Ellie Volckhausen'):description=description.replace('BØLT Creative','<a class="bio-link" href="https://bolt-studios.com/">BØLT Creative</a>')
     display_name=E(name).replace(' / BØLT, ', ' / BØLT<br>') if key=='about' and name.startswith('Ellie Volckhausen') else E(name)
     body+=f'<h3>{display_name}</h3>'+description
     if partner:body+=f'<a class="text-link" href="{list(routes.values())[j+1]}">Explore partnership</a>'
     body+='</article>'
    body+='</div>'
   elif opening:pass
  body+='</div></section>'
 if key=='ecosystem':body+='<div class="ecosystem-contact wrap"><a class="button" href="mailto:mary@sparkshealthcaresolutions.com">Learn more about PM4MH</a></div>'
 footer='<footer><div class="wrap footer-grid"><div>'+img('logo',cls='footer-logo',alt='Sparks Healthcare Solutions')+'<p>When science embraces real life,<br>healing begins.</p></div><div><h3>Explore</h3>'+a('home')+a('ecosystem')+a('about')+'</div><div><h3>Our partners</h3>'+''.join(a(k) for k in list(labels)[1:4])+'</div><div><h3>Let’s connect</h3><a href="mailto:info@sparkshealthcaresolutions.com">info@sparkshealthcaresolutions.com</a></div></div><div class="wrap footer-bottom">© 2026 Sparks Healthcare Solutions, LLC. All rights reserved.</div></footer>'
 page='<!doctype html><html lang="en" data-design-layout="atelier" data-design-palette="dark" data-design-font="manrope"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+E(labels[key])+' | Sparks Healthcare Solutions</title><meta name="description" content="'+E(next(v for t,v in intro if t=='p'))+'"><link rel="stylesheet" href="/style.css"><script src="/app.js" defer></script></head><body data-page="'+key+'"><a class="skip" href="#main">Skip to content</a><header><div class="wrap header-inner">'+nav+'</div></header><main id="main" tabindex="-1">'+hero+body+'</main>'+footer+'</body></html>'
 base_url='https://shs-website-drab.vercel.app'
 social_title='Making Precision Medicine Work for Mental Health' if key=='home' else labels[key]+' | Sparks Healthcare Solutions'
 description=next(v for t,v in intro if t=='p')
 metadata='<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png"><link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">'
 for name,value in [('og:type','website'),('og:site_name','Sparks Healthcare Solutions'),('og:title',social_title),('og:description',description),('og:url',base_url+routes[key]),('og:image',base_url+'/assets/social-card-v3.png'),('og:image:width','1200'),('og:image:height','630'),('og:image:alt','Making Precision Medicine Work for Mental Health — Sparks Healthcare Solutions')]:
  metadata+='<meta property="'+name+'" content="'+E(value)+'">'
 for name,value in [('twitter:card','summary_large_image'),('twitter:title',social_title),('twitter:description',description),('twitter:image',base_url+'/assets/social-card-v3.png')]:
  metadata+='<meta name="'+name+'" content="'+E(value)+'">'
 page=page.replace('</head>',metadata+'</head>')
 for asset in ['style.css','app.js']:
  version=hashlib.sha256((D/asset).read_bytes()).hexdigest()[:12]
  page=page.replace('/'+asset+'"','/'+asset+'?v='+version+'"')
 target=D/('index.html' if key=='home' else key.replace('%26','&')+'.html');target.write_text(page)
print('Built six pages with source section order preserved.')
