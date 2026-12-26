(()=>{if(!document.querySelector("#frame canvas"))return;

'use strict';
const $=s=>document.querySelector(s),frame=$('#frame'),canvas=$('canvas'),g=canvas.getContext('2d',{alpha:false}),title=$('h1'),shade=$('.shade'),caption=$('#caption'),arrow=$('#advance'),back=$('#again'),bar=$('#track'),panel=$('dialog'),calm=matchMedia('(prefers-reduced-motion:reduce)');
const clamp=x=>Math.max(0,Math.min(1,x)),mix=(x,y,t)=>x+(y-x)*t,S=(x,a,b)=>{let t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
let images=[],w,h,dpr,travel,port,ready=false,last=0,job=0,at=0;
function soften(photo){const a=document.createElement('canvas');a.width=photo.width;a.height=photo.height;const c=a.getContext('2d');c.drawImage(photo,0,0);c.globalCompositeOperation='destination-in';for(let [u,v] of [[a.width,0],[0,a.height]]){const f=c.createLinearGradient(0,0,u,v);for(let [t,o] of [[0,0],[.085,1],[.915,1],[1,0]])f.addColorStop(t,`rgba(0,0,0,${o})`);c.fillStyle=f;c.fillRect(0,0,a.width,a.height)}return a}
function size(){w=frame.clientWidth;h=frame.clientHeight;if(!w||!h)return;port=w<=h;travel=Math.max(1,$('.journey').offsetHeight-h);dpr=Math.min(3,devicePixelRatio||1,Math.sqrt(6200000/(w*h)));canvas.width=Math.ceil(w*dpr);canvas.height=Math.ceil(h*dpr);g.setTransform(canvas.width/w,0,0,canvas.height/h,0,0);g.imageSmoothingQuality='medium';at=clamp(scrollY/travel);if(ready)paint(at)}
function put(i,x,y,W,H,a=1){if(a<=0)return;g.globalAlpha=a;g.drawImage(images[i],x,y,W,H);g.globalAlpha=1}
function fill(i,x,y,W,H,f=.5,v=.5){let im=images[i],k=Math.max(W/im.width,H/im.height);put(i,x+(W-im.width*k)*f,y+(H-im.height*k)*v,im.width*k,im.height*k)}
function exterior(p){
 const W_=window.setup.walk,D=W_.door,I=W_.inset;
 const dusk=S(p,.06,.255),a=S(p,.04,.34),z=S(p,.215,.655),r=w/h;
 const H0=Math.max(w*9/16,h*(port?.57:.66)),W0=H0*16/9;
 const H1=Math.max(w*9/16,h),W1=H1*16/9;
 const end=Math.min(7.4,Math.max(1.05*w/(D.width*W1),h/(D.height*H1)));
 const H=mix(H0,H1,a)*Math.pow(end,z),W=H*16/9;
 const x0=(w-W0)*(port?.58:.5),y0=h-H0+Math.max(0,H0-.68*h)*.62;
 const cx=mix(x0+D.x*W0,(w-W1)*(port?.58:.5)+D.x*W1,a);
 const cy=mix(y0+D.y*H0,(h-H1)*.45+D.y*H1,a);
 const k=H/H1,follow=clamp((1-1/Math.max(1,k))/(1-1/end));
 const x=Math.min(0,Math.max(w-W,mix(cx,w/2,follow)-D.x*W));
 const y=Math.min(H,Math.max(h-H,mix(cy,h/2,follow)-D.y*H));
 if(dusk<1)put(0,x,y-H,W,2*H);put(1,x,y-H,W,2*H,dusk);
 put(2,x+I.left*W,y+I.top*H,I.width*W,I.height*H,S(k,1.12,1.72));
}
function paint(progress){
 const p=calm.matches?(progress<.22?0:progress<.46?.23:progress<.78?.755:1):progress;
 const cut=S(p,.55,.677),unfold=S(p,.765,.978),coast=S(p,.881,.947),fade=S(p,.91,.985),end=p>.914;
 g.fillStyle='#f7f2e8';g.fillRect(0,0,w,h);
 if(cut<1)exterior(p);
 const bw=Math.min(w*(port?.72:.32),h*(port?.73:.61)),bh=Math.min(bw*(port?1.08:.676),h*.43),bottom=Math.min(h*.48+bh*.5,h-((h<=510&&!port)?139:168));
 if(cut>0){g.save();let W=mix(w,bw,unfold),H=mix(h,bh,unfold),x=(w-W)/2,y=mix(0,bottom-bh,unfold);
  g.beginPath();g.rect(x+w*(1-cut),y,Math.max(0,W-w*(1-cut)),H);g.clip();
  if(coast<1){const inset=(1-cut)*.11;fill(3,x-W*inset/2,y-H*inset/2,W*(1+inset),H*(1+inset),.49,.51)}
  if(coast>0){g.globalAlpha=coast;const im=images[4],k=Math.max(W/im.width,H/im.height);g.drawImage(im,x+(W-im.width*k)*.43,y+(H-im.height*k)*.47,im.width*k,im.height*k);g.globalAlpha=1}
  g.restore()}
 const leave=S(p,.015,.132);title.style.opacity=1-leave;title.style.transform=`translateY(${-50-leave*35}%)`;shade.style.opacity=1-unfold;
 caption.style.opacity=fade;caption.style.top=(bottom+Math.min(30,h*.038))+'px';caption.setAttribute('aria-hidden',fade<.5);
 frame.classList.toggle('light',unfold>.24);bar.style.transform=`scaleX(${progress})`;
 if(back.hidden===end){const focus=document.activeElement===(end?arrow:back);arrow.hidden=end;back.hidden=!end;if(focus)(end?back:arrow).focus({preventScroll:true})}
}
function tick(now){job=0;if(!ready||frame.closest("[hidden]"))return;const to=clamp(scrollY/travel),dt=Math.min(65,Math.max(1,now-last));last=now;if(to===at)return;at=calm.matches||Math.abs(at-to)<.00022||Math.abs(at-to)>.38?to:mix(at,to,1-Math.exp(-dt/54));paint(at);if(to!==at)request()}
function request(){if(!job)job=requestAnimationFrame(tick)}
function go(where){scrollTo({top:travel*where,behavior:calm.matches?'instant':'smooth'})}
$('#mark').onclick=()=>go(0);back.onclick=()=>jump('peninsula');$('#homes').onclick=()=>jump('homes-list');arrow.onclick=()=>go([.235,.755,1].find(n=>n>scrollY/travel+.01)||1);
addEventListener('resize',size);addEventListener('scroll',request,{passive:true});calm.addEventListener('change',size);size();
/* 4K for large screens, a lighter copy for phones and small laptops. */
const sharp=Math.max(innerWidth,innerHeight)*(devicePixelRatio||1)>2600;
Promise.all((window.scenes).map(async src=>{if(!sharp)src=src.replace('.webp','-light.webp');const img=new Image;img.src=src;await img.decode();return img})).then(list=>{images=list;images[2]=soften(images[2]);ready=true;size();document.body.classList.add('ready')}).catch(()=>{canvas.hidden=true;$('.journey').classList.add('fallback');arrow.onclick=back.onclick});

})();