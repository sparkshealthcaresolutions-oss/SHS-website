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
 if name=='cognitive-wellness-extended':variants=' data-art-light="/assets/cognitive-wellness-extended-background-removed.png" data-art-dark="/assets/cognitive-wellness-extended-background-removed.png"'
 if name=='logo':variants=' data-art-light="/assets/logo.png" data-art-dark="/assets/logo-reverse-horizontal.svg"'
 return f'<img{variants} class="{cls}" src="/assets/{name}.png" alt="{E(alt)}" '+('loading="lazy"' if lazy else 'fetchpriority="high"')+'>'
def paras(blocks):return ''.join(f'<{"h3" if t=="h4" else t}>{E(v)}</{"h3" if t=="h4" else t}>' for t,v in blocks)
nav='<a href="/" class="brand" aria-label="Sparks Healthcare Solutions home"><img data-art-light="/assets/logo.png" data-art-dark="/assets/logo-reverse-horizontal.svg" src="/assets/logo.png" alt="Sparks Healthcare Solutions" width="250" height="87"></a><button class="menu-toggle" aria-expanded="false" aria-controls="navigation">Menu</button><nav id="navigation" aria-label="Main navigation">'+a('home')+'<details class="dropdown"><summary>Partners</summary><div>'+''.join(a(k) for k in list(labels)[1:4])+'</div></details>'+a('ecosystem')+a('about')+'<a class="button small" href="mailto:info@sparkshealthcaresolutions.com">Let’s connect</a></nav>'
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
  hero+=f'<p class="hero-deck">{E(intro[1][1])}</p><div class="actions"><a class="button" href="#what-we-do">Discover our work</a><a class="text-link" href="/about">Our approach</a></div>'
 else:hero+=paras(intro[1:])+f'<a class="text-link" href="#{slug(sections[0][0])}">Explore {E(labels[key].lower())}</a>'
 hero+='</div><div class="hero-art">'+img(images[key],alt='',lazy=False)+'</div></section>'
 if key=='home':hero+='<div class="intro-band"><div class="wrap intro-grid"><p class="lead">'+E(intro[2][1])+'</p><p>'+E(intro[3][1])+'</p></div></div>'
 body=''
 for idx,(heading,bs) in enumerate(sections):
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
 page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+E(labels[key])+' | Sparks Healthcare Solutions</title><meta name="description" content="'+E(next(v for t,v in intro if t=='p'))+'"><link rel="stylesheet" href="/style.css"><script src="/app.js" defer></script></head><body data-page="'+key+'"><a class="skip" href="#main">Skip to content</a><header><div class="wrap header-inner">'+nav+'</div></header><main id="main">'+hero+body+'</main>'+footer+'</body></html>'
 for asset in ['style.css','app.js']:
  version=hashlib.sha256((D/asset).read_bytes()).hexdigest()[:12]
  page=page.replace('/'+asset+'"','/'+asset+'?v='+version+'"')
 target=D/('index.html' if key=='home' else key.replace('%26','&')+'.html');target.write_text(page)
print('Built six pages with source section order preserved.')
