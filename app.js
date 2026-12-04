const menu=document.querySelector('.menu-toggle'),nav=document.querySelector('nav');
menu.addEventListener('click',()=>{const open=menu.getAttribute('aria-expanded')!=='true';menu.setAttribute('aria-expanded',String(open));nav.classList.toggle('open',open);menu.textContent=open?'Close':'Menu'});
const dropdown=document.querySelector('.dropdown');
document.addEventListener('click',e=>{if(!dropdown.contains(e.target))dropdown.open=false});
document.addEventListener('keydown',e=>{if(e.key==='Escape'){dropdown.open=false;if(nav.classList.contains('open')){nav.classList.remove('open');menu.setAttribute('aria-expanded','false');menu.textContent='Menu';menu.focus()}}});
const path=decodeURIComponent(location.pathname).replace(/\/$/,'')||'/';
nav.querySelectorAll('a').forEach(a=>{if((decodeURIComponent(new URL(a.href).pathname).replace(/\/$/,'')||'/')===path)a.setAttribute('aria-current','page')});

// Local design comparison controls; selections persist across preview pages.
(()=>{
 const defaults={layout:'classic',font:'lato',palette:'white',spacing:'balanced'};
 const choices={layout:['classic','atelier'],font:['lato','manrope','source','editorial'],palette:['white','gold','aqua','watercolor','dark'],spacing:['balanced','airy']};
 let settings={...defaults};
 try{const saved=JSON.parse(localStorage.getItem('shs-design-options')||'{}');for(const k in choices)if(choices[k].includes(saved[k]))settings[k]=saved[k]}catch{}
 // Return existing previews to the simpler composition for this background study.
 try{if(localStorage.getItem('shs-background-study')!=='1'){settings.layout='classic';settings.palette='gold';localStorage.setItem('shs-design-options',JSON.stringify(settings));localStorage.setItem('shs-background-study','1')}}catch{}
 const sheet=document.createElement('link');sheet.rel='stylesheet';sheet.href='/font-options.css';document.head.append(sheet);
 const studio=document.createElement('aside');studio.className='design-studio';studio.setAttribute('aria-label','Local design preview');
 studio.innerHTML=`<button class="studio-toggle" aria-expanded="false" aria-controls="design-panel">Design options</button><div id="design-panel" hidden><div class="studio-heading"><strong>Explore the design</strong><button type="button" class="studio-close" aria-label="Close design options">×</button></div><p>Compare backgrounds and typography.</p><label for="design-layout">Design direction</label><select id="design-layout"><option value="classic">Original · open &amp; understated</option><option value="atelier">Atelier · bold editorial</option></select><label for="design-font">Typography</label><select id="design-font"><option value="lato">Lato · current brand</option><option value="manrope">Manrope · modern &amp; refined</option><option value="source">Source Sans 3 · open &amp; human</option><option value="editorial">Georgia + Lato · editorial</option></select><label for="design-palette">Background</label><select id="design-palette"><option value="white">Clean white</option><option value="gold">Warm ivory wash</option><option value="aqua">Pale aqua wash</option><option value="watercolor">Subtle watercolor</option><option value="dark">Dark · midnight navy</option></select><label for="design-spacing">Spacing</label><select id="design-spacing"><option value="balanced">Balanced</option><option value="airy">Airy</option></select><p class="studio-note">Logo artwork stays unchanged. Saved in this browser.</p><button type="button" class="studio-reset">Reset options</button><span class="studio-status" role="status" aria-live="polite"></span></div>`;
 document.body.append(studio);
 const panel=studio.querySelector('#design-panel'),toggle=studio.querySelector('.studio-toggle');
 // Keep the original text nodes so switching layouts restores casing and preserves markup.
 const headingText=[...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].map(heading=>{
  const walker=document.createTreeWalker(heading,NodeFilter.SHOW_TEXT),nodes=[];
  while(walker.nextNode())nodes.push({node:walker.currentNode,text:walker.currentNode.nodeValue});
  return nodes;
 });
 const minorWords=new Set(['a','an','the','and','but','or','nor','for','so','yet','as','at','by','in','of','on','per','to','up','via','with','from']);
 function applyHeadingCase(){
  for(const nodes of headingText){
   const full=nodes.map(item=>item.text).join('');
   const words=[...full.matchAll(/[\p{L}\p{N}]+(?:[’'][\p{L}]+)*/gu)];let index=0;
   for(const item of nodes){
    item.node.nodeValue=settings.layout!=='atelier'?item.text:item.text.replace(/[\p{L}\p{N}]+(?:[’'][\p{L}]+)*/gu,word=>{
     const n=index++,lower=word.toLowerCase();
     const afterBreak=n>0&&/[:—]/.test(full.slice(words[n-1].index+words[n-1][0].length,words[n].index));
     if(n>0&&n<words.length-1&&!afterBreak&&minorWords.has(lower))return lower;
     return word.charAt(0).toUpperCase()+word.slice(1);
    });
   }
  }
 }
 function apply(){applyHeadingCase();document.querySelectorAll('img[data-art-dark]').forEach(img=>{img.src=settings.palette==='dark'?img.dataset.artDark:img.dataset.artLight});for(const k in choices){document.documentElement.dataset['design'+k[0].toUpperCase()+k.slice(1)]=settings[k];studio.querySelector('#design-'+k).value=settings[k]}}
 function save(){try{localStorage.setItem('shs-design-options',JSON.stringify(settings));studio.querySelector('.studio-status').textContent='Preview updated and saved.'}catch{studio.querySelector('.studio-status').textContent='Preview updated for this page.'}}
 function setOpen(open){panel.hidden=!open;toggle.setAttribute('aria-expanded',String(open));if(open)studio.querySelector('#design-font').focus();else toggle.focus()}
 toggle.addEventListener('click',()=>setOpen(panel.hidden));studio.querySelector('.studio-close').addEventListener('click',()=>setOpen(false));
 studio.addEventListener('keydown',e=>{if(e.key==='Escape')setOpen(false)});
 for(const k in choices)studio.querySelector('#design-'+k).addEventListener('change',e=>{settings[k]=e.target.value;apply();save()});
 studio.querySelector('.studio-reset').addEventListener('click',()=>{settings={...defaults};apply();save()});apply();
})();
