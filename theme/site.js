const one=(s,root=document)=>root.querySelector(s),many=(s,root=document)=>Array.from(root.querySelectorAll(s));
const single=!!window.pictures,reduce=matchMedia('(prefers-reduced-motion: reduce)'),page=one('#page');
const present=id=>document.getElementById(id),form=one('#request'),booking=one('#viewing'),zoom=one('#zoom'),summary=one('#summary');
const resolve=s=>s.replace(/@@([\w.-]+)@@/g,(_,key)=>window.pictures[key]);
function fragment(id){const f=present(id).content.cloneNode(true);for(const el of many('[src],[srcset]',f))for(const key of ['src','srcset'])if(el.hasAttribute(key))el.setAttribute(key,resolve(el.getAttribute(key)));return f}
if(single){window.scenes=window.scenes.map(resolve);page.append(fragment('start'));history.scrollRestoration='manual'}
const landing=one('#landing'),baseTitle=document.title;
let current=document.body.dataset.initial,selected=current,filter='All',index=0,caller=null,photos=[];
const visual=()=>one('.property')||landing;
const currentSlug=()=>one('.plate.active')?.dataset.slug||'';
function jump(id){const el=present(id);if(!el)return;el.scrollIntoView({block:'start',behavior:'instant'});if(el.hasAttribute('tabindex'))el.focus({preventScroll:true})}
function choose(slug){if(!slug)return;selected=slug;for(const a of many('.plate')){const yes=a.dataset.slug===slug;a.classList.toggle('active',yes)}}
function narrow(kind,slug){if(!landing)return;filter=kind;for(const b of many('[data-kind]'))b.setAttribute('aria-pressed',String(b.dataset.kind===kind));for(const a of many('.plate'))a.hidden=kind!=='All'&&kind!==a.dataset.setting;const rows=many('.plate:not([hidden])');rows.forEach((a,i)=>a.dataset.slot=i);one('#count').textContent=rows.length+' homes';choose((rows.find(a=>a.dataset.slug===slug)||rows[0]).dataset.slug)}
if(landing){
 for(const a of many('.plate')){
  a.addEventListener('focus',()=>choose(a.dataset.slug));
 }
 for(const btn of many('[data-kind]'))btn.onclick=()=>narrow(btn.dataset.kind,currentSlug());
}
function save(origin){history.replaceState({...history.state,y:scrollY,kind:filter,selection:currentSlug(),origin:origin?.id||''},'')}
function restore(state){if(!landing||current)return;if(state?.kind)narrow(state.kind,state.selection);if(Number.isFinite(state?.y)){scrollTo(0,state.y);present(state.origin)?.focus({preventScroll:true})}else if(location.hash)jump(location.hash.slice(1))}
function showRoute(state){
 const id=location.hash.startsWith('#home/')?location.hash.slice(6):'';
 const slug=present('tpl-'+id)?id:'';const changed=slug!==current;
 if(changed){one('.property')?.remove();landing.hidden=!!slug;current=slug;selected=slug;
  if(slug){page.append(fragment('tpl-'+slug));document.title=one('.property h1').textContent+', '+baseTitle;one('.property h1').focus({preventScroll:true})}
  else {document.title=baseTitle;dispatchEvent(new Event('resize'))}
  motionSetup();
 }
 if(current)scrollTo(0,state?.y||0);else restore(state);
 if(!current&&!location.hash&&!state?.y)scrollTo(0,0);
}
function navigate(href,a){save(a);history.pushState({from:current||'landing'},'',href);showRoute(history.state)}
function today(){const f=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Manila',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());return ['year','month','day'].map(k=>f.find(x=>x.type===k).value).join('-')}
function openDialog(d,from){caller=from;save(from);history.pushState({...history.state,overlay:d.id},'');d.showModal();d.scrollTop=0}
function dismiss(){const d=one('dialog[open]');if(!d)return;if(history.state?.overlay)history.back();else d.close()}
function gallery(delta){index=(index+delta+photos.length)%photos.length;const b=photos[index],img=one('img',b).cloneNode();img.removeAttribute('loading');img.sizes='100vw';img.alt=b.dataset.label;one('#large').replaceChildren(img);one('#legend').textContent=`${index+1} / ${photos.length}\u2003${img.alt}`}
for(const d of [booking,zoom]){
 d.oncancel=e=>{e.preventDefault();dismiss()};d.onclose=()=>{if(caller?.isConnected)caller.focus({preventScroll:true})};
 d.onclick=e=>{if(e.target!==d)return;const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dismiss()};
}
zoom.onkeydown=e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft')gallery(e.key==='ArrowRight'?1:-1)};
one('#next').onclick=()=>gallery(1);one('#prev').onclick=()=>gallery(-1);
let draftFor='';
function edit(){summary.hidden=true;form.hidden=false;booking.scrollTop=0}
one('#edit').onclick=()=>{edit();one('#house').focus()};
const setup=window.setup,outcome=one('#outcome'),sendButton=one('#request .solid');
form.onsubmit=async e=>{
 e.preventDefault();const date=one('#date');date.min=today();if(!form.reportValidity())return;
 const details={Home:one('#house').selectedOptions[0].textContent,When:new Date(date.value+'T12:00').toLocaleDateString('en-PH',{dateStyle:'long'})+', '+one('#slot').value,Name:one('#visitor').value.trim(),Email:one('#email').value,Mobile:one('#mobile').value.trim()};
 const lines=Object.entries(details).filter(x=>x[1]).map(x=>setup.demo?x[1]:x[0]+': '+x[1]).join('\n');let said='Nothing was sent. No viewing has been booked.';
 if(!setup.demo&&setup.address){
  sendButton.disabled=true;sendButton.textContent='Sending';
  try{const body=new FormData();for(const [k,v] of Object.entries({...setup.extra,...details,email:details.Email}))body.append(k,v);
   const r=await fetch(setup.address,{method:'POST',body,headers:{Accept:'application/json'}});if(!r.ok)throw Error(r.status);const reply=await r.json().catch(()=>({}));if(reply.success===false||reply.success==='false')throw Error('refused');
   said='Sent. '+setup.first+' will reply to confirm the time.'}
  catch(_){said='This did not send. Please contact '+setup.first+' directly'+(setup.reach?': '+setup.reach:'')+'.'}
  sendButton.disabled=false;sendButton.textContent='Send request';
 }else if(!setup.demo){
  location.href='mailto:'+setup.email+'?subject='+encodeURIComponent('Viewing request: '+details.Home)+'&body='+encodeURIComponent(lines);
  said='Your email app should open with this message. Press send there to finish. If it does not open, write to '+setup.email+'.';
 }
 one('#preview-text').textContent=lines;outcome.textContent=said;summary.hidden=false;form.hidden=true;booking.scrollTop=0;one('#edit').focus();
};
document.addEventListener('click',e=>{
 const b=e.target.closest('a,button');if(!b||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button!==0)return;
 if(b.hasAttribute('data-close')){if(b.closest('#summary')){form.reset();draftFor='';one('#preview-text').textContent=''}dismiss();return}
 if(b.matches('.book')){const context=current||selected||currentSlug();one('#date').min=today();if(context!==draftFor)one('#house').value=context;draftFor=context;edit();openDialog(booking,b);return}
 if(b.matches('.enlarge')){photos=many('.enlarge',visual());index=photos.indexOf(b);gallery(0);openDialog(zoom,b);return}
 if(b.matches('[data-stop]')){const root=b.closest('.location');for(const x of many('[data-stop]',root))x.setAttribute('aria-pressed',String(x===b));for(const x of many('[data-point]',root))x.classList.toggle('picked',x.dataset.point===b.dataset.stop);one('.mapkey',root).textContent=b.dataset.name+', '+b.dataset.time+' min';return}
 if(b.matches('[data-top]')){e.preventDefault();scrollTo(0,0);one('h1',visual()).focus({preventScroll:true});return}
 if(b.matches('a[data-slug]')){if(!current)choose(b.dataset.slug);if(single){e.preventDefault();navigate(b.hash,b)}else save(b);return}
 if(single&&b.matches('a[href^="#"]')){e.preventDefault();if(b.matches('.all')&&history.state?.from==='landing')history.back();else navigate(b.hash,b)}
});
addEventListener('popstate',e=>{
 const opened=one('dialog[open]');if(opened&&!e.state?.overlay){opened.close();return}
 if(e.state?.overlay){const d=present(e.state.overlay);if(d&&!d.open)d.showModal();return}
 if(single)showRoute(e.state);else if(!current)restore(e.state);
});
if(history.state?.overlay)history.replaceState({...history.state,overlay:null},'');
if(!single&&landing){history.scrollRestoration='manual';restore(history.state);addEventListener('pageshow',()=>{const state=history.state;restore(state);if(state?.origin)requestAnimationFrame(()=>{if(history.state?.origin===state.origin)restore(state)})})}
let moving=[],pending=false;
function draw(){pending=false;if(reduce.matches||current)return;for(const el of moving){const r=el.getBoundingClientRect();if(r.bottom>0&&r.top<innerHeight)el.style.setProperty('--shift',`${(0.5-(r.top+r.height/2-innerHeight/2)/(innerHeight+r.height))*10}%`)}}
function queue(){if(!pending&&!current&&!reduce.matches){pending=true;requestAnimationFrame(draw)}}
function motionSetup(){moving=many('.drift');if(reduce.matches)for(const el of moving)el.style.removeProperty('--shift');queue()}
if(landing){const aut=one('.autograph');if('IntersectionObserver' in window){const obs=new IntersectionObserver(entries=>{if(entries.some(x=>x.isIntersecting)){aut.classList.add('signed');obs.disconnect()}});obs.observe(aut)}else aut.classList.add('signed');addEventListener('scroll',queue,{passive:true});addEventListener('resize',queue);reduce.addEventListener('change',motionSetup);motionSetup()}
if(single)showRoute(history.state);

/* A still opening has no walk-through script, so its two buttons are wired here. */
if(landing&&!one('#frame canvas')){one('#mark').onclick=()=>scrollTo(0,0);one('#homes').onclick=()=>jump('homes-list');document.body.classList.add('ready')}
