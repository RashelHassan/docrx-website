#!/usr/bin/env python3
"""Browser-based WCAG AA text-contrast inventory for the generated static pages.

Diagnostic only; this is not a full WCAG conformance test.
Run through the repository's temporary browser-audit CI step.
"""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
import json

ROOT = Path(__file__).resolve().parents[1]

EVALUATE = r"""
() => {
  const rgb = (value) => {
    const m = value.match(/rgba?\(([^)]+)\)/i);
    if (!m) return null;
    const p = m[1].split(',').map(x => parseFloat(x.trim()));
    return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1};
  };
  const over = (fg,bg) => {
    const a=fg.a+bg.a*(1-fg.a);
    if (!a) return {r:255,g:255,b:255,a:0};
    return {
      r:(fg.r*fg.a+bg.r*bg.a*(1-fg.a))/a,
      g:(fg.g*fg.a+bg.g*bg.a*(1-fg.a))/a,
      b:(fg.b*fg.a+bg.b*bg.a*(1-fg.a))/a,a
    };
  };
  const lum = c => {
    const f=v => {v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4};
    return .2126*f(c.r)+.7152*f(c.g)+.0722*f(c.b);
  };
  const ratio = (a,b) => {
    const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);
  };
  const selector = el => {
    const bits=[];
    for(let n=el;n&&n.nodeType===1&&bits.length<4;n=n.parentElement){
      let v=n.tagName.toLowerCase();
      if(n.id)v+='#'+n.id;
      if(n.classList&&n.classList.length)v+='.'+[...n.classList].slice(0,3).join('.');
      bits.unshift(v);
    }
    return bits.join(' > ');
  };
  const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  const rows=[]; let total=0, checked=0, gradientAffected=0;
  while(walker.nextNode()){
    const node=walker.currentNode, text=node.nodeValue.replace(/\s+/g,' ').trim();
    if(!text)continue;
    const el=node.parentElement;
    if(!el||/^(SCRIPT|STYLE|NOSCRIPT|SVG|PATH|TITLE)$/i.test(el.tagName))continue;
    if(!el.getClientRects().length)continue;
    total++;
    const cs=getComputedStyle(el);
    if(cs.display==='none'||cs.visibility==='hidden')continue;
    const chain=[];
    for(let n=el;n&&n.nodeType===1;n=n.parentElement)chain.push(n);
    let opacity=1, gradient=false;
    let bg={r:255,g:255,b:255,a:1};
    for(let i=chain.length-1;i>=0;i--){
      const st=getComputedStyle(chain[i]);
      opacity*=Number.isFinite(parseFloat(st.opacity))?parseFloat(st.opacity):1;
      if(st.backgroundImage&&st.backgroundImage!=='none')gradient=true;
      const layer=rgb(st.backgroundColor);
      if(layer&&layer.a>0)bg=over({...layer,a:layer.a*opacity},bg);
    }
    if(opacity<=0)continue;
    const fg=rgb(cs.color);
    if(!fg)continue;
    const effective=over({...fg,a:fg.a*opacity},bg);
    const r=ratio(effective,bg);
    const size=parseFloat(cs.fontSize)||0, weight=parseInt(cs.fontWeight,10)||400;
    const large=size>=24||(size>=18.67&&weight>=700);
    const need=large?3:4.5;
    checked++;
    if(r+0.0001<need){
      rows.push({
        ratio:Number(r.toFixed(2)),required:need,fg:cs.color,
        bg:'rgb('+Math.round(bg.r)+', '+Math.round(bg.g)+', '+Math.round(bg.b)+')',
        fontSize:cs.fontSize,fontWeight:cs.fontWeight,gradientBackground:gradient,ariaHidden:!!el.closest('[aria-hidden="true"]'),
        selector:selector(el),text:text.slice(0,110)
      });
      if(gradient)gradientAffected++;
    }
  }
  rows.sort((a,b)=>a.ratio-b.ratio);
  return {textNodes:total,checked,failures:rows.length,
    accessibleFailures:rows.filter(x=>!x.ariaHidden).length,
    decorativeFailures:rows.filter(x=>x.ariaHidden).length,gradientAffected,
    worst:rows.slice(0,120),
    debug:[...document.querySelectorAll('.fc-stage .fc-tx p, .fc-stage .fc-tx h3, .hero .acts .btn, .row .m s')].slice(0,16).map(el=>({
      text:el.innerText,color:getComputedStyle(el).color,opacity:getComputedStyle(el).opacity,
      ancestors:(()=>{const a=[];for(let n=el;n&&n.nodeType===1;n=n.parentElement){
        const c=getComputedStyle(n);a.push({tag:n.tagName,cls:String(n.className),
          bg:c.backgroundColor,opacity:c.opacity,position:c.position,transform:c.transform,
          ariaHidden:n.getAttribute('aria-hidden')});}return a;})()
    }))};
}
"""

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server=ThreadingHTTPServer(("127.0.0.1",0),lambda *a,**kw:QuietHandler(*a,directory=str(ROOT),**kw))
Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=["--no-sandbox"])
        for name in ("index.html","en.html"):
            page=browser.new_page(viewport={"width":1440,"height":1000},reduced_motion="reduce")
            page.goto(f"http://127.0.0.1:{server.server_port}/{name}",wait_until="domcontentloaded",timeout=60000)
            page.add_style_tag(content="*,*::before,*::after{animation:none!important;transition:none!important}.rv.pre{opacity:1!important;translate:none!important}")
            page.evaluate("document.querySelectorAll('.rv.pre').forEach(el => el.classList.remove('pre'))")
            result=page.evaluate(EVALUATE)
            print("CONTRAST_AUDIT "+name+" "+json.dumps(result,ensure_ascii=False))
            page.close()
        browser.close()
finally:
    server.shutdown()
