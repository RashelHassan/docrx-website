(function(){
"use strict";
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var EN=document.documentElement.lang==="en";
var bn=function(s){return EN?String(s):String(s).replace(/\d/g,function(d){return "০১২৩৪৫৬৭৮৯"[d]})};
var reduce=window.matchMedia&&matchMedia("(prefers-reduced-motion:reduce)").matches;

/* 1. app screens scale to the box they sit in */
var fits=$$(".fit");
function fit(el){var w=el.clientWidth;if(w)el.style.setProperty("--k",(w/parseFloat(el.style.getPropertyValue("--w"))).toFixed(4))}
if("ResizeObserver" in window){var ro=new ResizeObserver(function(es){es.forEach(function(e){fit(e.target)})});fits.forEach(function(el){ro.observe(el)})}
else{var all=function(){fits.forEach(fit)};addEventListener("resize",all);all()}

/* 2. pad switch in the hero */
$$("[data-padsw]").forEach(function(b){
  b.addEventListener("click",function(){
    var on=b.getAttribute("aria-checked")!=="true";
    $$("[data-padsw]").forEach(function(x){x.setAttribute("aria-checked",on)});
    $$("[data-pad-on]").forEach(function(x){x.hidden=!on});
    $$("[data-pad-off]").forEach(function(x){x.hidden=on});
  });
});

/* 3. price picker, all numbers from the config block */
var cfgEl=$("#pricing-cfg");
if(cfgEl){
  var cfg=JSON.parse(cfgEl.textContent),root=$("#pk"),pt=20+20,pk=0;
  var fmt=function(n){return bn(n.toLocaleString("en-US"))};
  var money=function(n){return "৳"+(n<10&&n>0&&n%1?bn(n.toFixed(1)):fmt(Math.round(n)))};
  var phases=[{k:"launch",o:cfg.launch},{k:"after",o:cfg.after}];
  var opts=[{rate:cfg.perRxPaisa,label:cfg.noPackLabel}].concat(cfg.packages.filter(function(p){return p.picker}).map(function(p){return {rate:p.ratePaisa,label:p.rx}}));
  var render=function(){
    var rx=pt*cfg.workDays,rate=opts[pk].rate/100,base=cfg.perRxPaisa/100;
    $("[data-o=pt]",root).textContent=bn(pt);$("[data-o=rx]",root).textContent=fmt(rx);
    phases.forEach(function(ph){
      var row=$("[data-row="+ph.k+"]",root),free=ph.o.freeRx,paid=Math.max(0,rx-free),used=Math.min(rx,free);
      var nw=paid*rate,old=paid*base,same=Math.abs(rate-base)<1e-9;
      var set=function(n,v){$("[data-o="+n+"]",row).textContent=v};
      set("day",money(nw/cfg.workDays));set("dayold",money(old/cfg.workDays));set("mon",money(nw));set("monold",money(old));
      $$("[data-old]",row).forEach(function(x){x.hidden=same});
      set("free",fmt(used));set("paid",fmt(paid));
      $(".f",row).style.width=(used/rx*100).toFixed(1)+"%";$(".c",row).style.width=(paid/rx*100).toFixed(1)+"%";
    });
    $("[data-o=fn]",root).textContent=opts[pk].note;
    $$("[data-pk]",root).forEach(function(b,i){b.setAttribute("aria-pressed",i===pk)});
    $$("[data-pt]").forEach(function(b){b.setAttribute("aria-pressed",+b.dataset.pt===pt)});
  };
  opts.forEach(function(o,i){o.note=cfg.notes[i]});
  $$("[data-pk]",root).forEach(function(b,i){b.addEventListener("click",function(){pk=i;render()})});
  $$("[data-pt]").forEach(function(b){b.addEventListener("click",function(){pt=+b.dataset.pt;render()})});
  pk=opts.length-1;render();
}

/* 4. free-things carousel */
$$(".fc").forEach(function(fc){
  var cs=$$(".fc-c",fc),n=cs.length,i=0,cnt=$("[data-cnt]",fc),tabs=$$(".fc-tabs button",fc),x0=null;
  fc.classList.add("js");
  function go(k){
    i=(k+n)%n;
    cs.forEach(function(c,j){var d=(j-i+n)%n;if(d>n/2)d-=n;c.dataset.p=d;c.setAttribute("aria-hidden",d===0?"false":"true")});
    tabs.forEach(function(t,j){t.setAttribute("aria-current",j===i)});
    if(cnt)cnt.textContent=bn(i+1)+" / "+bn(n);
  }
  $$("[data-fc=pv]",fc).forEach(function(b){b.addEventListener("click",function(){go(i-1)})});
  $$("[data-fc=nx]",fc).forEach(function(b){b.addEventListener("click",function(){go(i+1)})});
  cs.forEach(function(c,j){c.addEventListener("click",function(){if(j!==i)go(j)})});
  tabs.forEach(function(t,j){t.addEventListener("click",function(){go(j)})});
  var st=$(".fc-stage",fc);
  st.addEventListener("pointerdown",function(e){x0=e.clientX});
  st.addEventListener("pointerup",function(e){if(x0===null)return;var d=e.clientX-x0;x0=null;if(Math.abs(d)>48)go(d<0?i+1:i-1)});
  st.addEventListener("pointercancel",function(){x0=null});
  fc.addEventListener("keydown",function(e){if(e.key==="ArrowLeft"){go(i-1)}else if(e.key==="ArrowRight"){go(i+1)}});
  go(0);
});

/* 5. gentle reveal as sections are reached (does nothing without IntersectionObserver) */
if("IntersectionObserver" in window){
  var vh=innerHeight,seen=new Map();
  var RV=".band .h2,.band .lead,.band .small,.band .pc,.band .dg,.band .fc-stage,.band .fc-tabs,.qc,.acw,.cta-band .in";
  var hidden=function(el){var r=el.getBoundingClientRect();return r.top>vh*.92};
  $$(RV).forEach(function(el){
    if(!hidden(el))return;
    var p=el.parentNode,n=seen.get(p)||0;seen.set(p,n+1);
    el.style.setProperty("--d",Math.min(n,4)*60+"ms");el.classList.add("rv","pre");
  });
  $$(".pc.al,.pc.ld").forEach(function(el){
    $$(".col,.rr",el).forEach(function(c,i){c.style.setProperty("--i",i)});
    if(hidden(el))el.classList.add("bars-pre");
  });
  var io=new IntersectionObserver(function(es){es.forEach(function(e){
    if(e.isIntersecting||e.boundingClientRect.bottom<0){e.target.classList.remove("pre","bars-pre");io.unobserve(e.target)}
  })},{threshold:.12,rootMargin:"0px 0px -6% 0px"});
  $$(".rv,.bars-pre").forEach(function(el){io.observe(el)});
}

/* 6. quotes row: arrows when it overflows, one card per click */
$$("#quotes").forEach(function(sec){
  var row=$(".qs",sec),pv=$("[data-qs=pv]",sec),nx=$("[data-qs=nx]",sec);
  function upd(){
    var over=row.scrollWidth>row.clientWidth+4;sec.classList.toggle("qs-on",over);
    pv.disabled=row.scrollLeft<=4;nx.disabled=row.scrollLeft+row.clientWidth>=row.scrollWidth-4;
  }
  function step(d){var c=$(".qc",row),w=c.getBoundingClientRect().width+16;row.scrollBy({left:d*w,behavior:reduce?"auto":"smooth"})}
  pv.addEventListener("click",function(){step(-1)});nx.addEventListener("click",function(){step(1)});
  row.addEventListener("scroll",upd,{passive:true});addEventListener("resize",upd);upd();
});

/* 7. outcomes accordion: one item always stays open, so the picture never goes blank */
$$(".o-i summary").forEach(function(sm){
  sm.addEventListener("click",function(e){if(sm.parentNode.open)e.preventDefault()});
});

/* 8. features hub: chips and arrows move the card row */
$$(".hub").forEach(function(h){
  var row=$(".hub-row",h),cards=$$(".hc",row),chips=$$(".chips2 button",h),pv=$("[data-hub=pv]",h),nx=$("[data-hub=nx]",h),raf=0;
  h.classList.add("js");
  var padL=function(){return parseFloat(getComputedStyle(row).paddingLeft)||0};
  var pos=function(c){return c.offsetLeft-padL()};
  var cur=function(){
    if(row.scrollLeft+row.clientWidth>=row.scrollWidth-4)return cards.length-1;
    var best=0,d=1e9;cards.forEach(function(c,i){var x=Math.abs(pos(c)-row.scrollLeft);if(x<d){d=x;best=i}});return best;
  };
  var upd=function(){
    var i=cur();chips.forEach(function(c,j){c.setAttribute("aria-current",j===i)});
    pv.disabled=row.scrollLeft<=4;nx.disabled=row.scrollLeft+row.clientWidth>=row.scrollWidth-4;
  };
  var go=function(i){i=Math.max(0,Math.min(cards.length-1,i));row.scrollTo({left:pos(cards[i]),behavior:reduce?"auto":"smooth"})};
  chips.forEach(function(c,i){c.addEventListener("click",function(){go(i)})});
  pv.addEventListener("click",function(){go(cur()-1)});nx.addEventListener("click",function(){go(cur()+1)});
  row.addEventListener("scroll",function(){cancelAnimationFrame(raf);raf=requestAnimationFrame(upd)},{passive:true});
  addEventListener("resize",upd);upd();
});
})();
