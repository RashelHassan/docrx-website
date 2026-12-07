#!/usr/bin/env python3
"""Builds the site pages from the files in ../content.

  ../content/bn.txt, en.txt   every word on the site (edit these)
  ../content/settings.json    links, WhatsApp number, prices
  site.css, site.js, frags.json, *.b64   design, behaviour and the drawn app screens (not words)

Writes index.html, en.html, privacy.html, privacy-en.html, terms.html, terms-en.html into the repo root.
Run:  python3 _build/build.py     (GitHub also runs it by itself whenever content/ changes)
"""
import json,re,html,os,sys,base64,subprocess
sys.dont_write_bytecode=True
D=os.path.dirname(os.path.abspath(__file__))+'/'
ROOT=os.path.dirname(D.rstrip('/'))+'/'
sys.path.insert(0,D)
import content as CT
F=json.load(open(D+'frags.json',encoding='utf-8'))
C=json.load(open(ROOT+'content/settings.json',encoding='utf-8'))
TX={'bn':CT.load(ROOT+'content/bn.txt'),'en':CT.load(ROOT+'content/en.txt')}
CT.check(TX['bn'],TX['en'])
P=C['pricing']
rd=lambda f:open(D+f,encoding='utf-8').read().strip()
q=lambda v:html.escape(v,quote=True)
BNT=str.maketrans('0123456789','০১২৩৪৫৬৭৮৯')
GREEN,TERRA='#0D3F3A','#EE7B5D'   # TERRA is the coral accent used for drawn lines; text-safe coral is --terra in site.css
APP=q(C['appUrl'])
FILES={'bn':{'home':'index.html','privacy':'privacy.html','terms':'terms.html'},
       'en':{'home':'en.html','privacy':'privacy-en.html','terms':'terms-en.html'}}
# the Bangla wording drawn inside the app screens, mapped to content keys
CALLOUT={'এক ট্যাপে যোগ, ডোজ আগে থেকেই বসানো':'callout.add_one_tap_preset','এক ট্যাপে যোগ':'callout.add_one_tap',
 'পছন্দ হলে এক ট্যাপে প্রেসক্রিপশনে':'callout.add_to_rx','পছন্দ হলে এক ট্যাপে':'callout.add_short',
 'আগের ভিজিটের ওষুধ এক ট্যাপে কপি':'callout.copy_last','এক ট্যাপে কপি':'callout.copy_short',
 'আপনি ডাকলেন, রিসেপশনে সঙ্গে সঙ্গে দেখা যায়':'callout.you_call','আপনি ডাকলেন':'callout.you_call_short',
 'দুই পাতা হলে নিজে ভাগ হয়':'callout.multi_page'}

css0=F['css']; css0=css0[css0.find('<style>')+7:css0.find('</style>')].replace('%%','%')
css0=css0[:css0.index('.sc .tl label{transition')]
css0=css0.replace('body{margin:0}\n','').replace('a{color:inherit;text-decoration:none}\n','')
APPCSS=css0
SITECSS=rd('site.css')+'\n.fc-stage{touch-action:pan-y}\n'
tag=lambda t:f'<span class="tag">{t}</span>'

class Lang:
    def __init__(s,lg):
        s.lg=lg; s.B=lg=='bn'; s.tx=TX[lg]; s.FN=FILES[lg]
    def has(s,k): return k in s.tx
    def t(s,k,**kw):
        if k not in s.tx: raise SystemExit(f'content/{s.lg}.txt has no line for: {k}')
        v=s.tx[k]
        try: return CT.PH.sub(lambda m:str(kw[m.group(1)]),v)
        except KeyError as e: raise SystemExit(f'{k}: the page does not know the word {e}. Check the {{curly}} words.')
    def bn(s,x): return str(x).translate(BNT) if s.B else str(x)
    def nf(s,x):
        v=f'{x:,}' if isinstance(x,int) else ('%g'%x)
        return s.bn(v)
    def items(s,prefix,field=''):
        i=1;out=[]
        while s.has(f'{prefix}.{i}{field}'): out.append(i); i+=1
        return out

def build(LG):
    L=Lang(LG); B=L.B; t=L.t; bn=L.bn; nf=L.nf; FN=L.FN
    N=lambda x:f'<span class="num">{x}</span>'
    def pic(inner,w,h,label,cls='',style=''):
        return f'<div class="fit {cls}" style="--w:{w};--h:{h};{style}" role="img" aria-label="{q(label)}"><div class="fi" aria-hidden="true">{inner}</div></div>'
    def deskimg(h):
        return re.sub(r'/_blob/[0-9a-f]+','data:image/webp;base64,'+rd('deskm.b64'),h)
    def callouts(h):
        for src,key in CALLOUT.items(): h=h.replace('>'+src+'<','>'+t(key)+'<')
        return h
    LOGO='data:image/svg+xml;base64,'+rd('docrx-logo-dark.b64')
    _svg=base64.b64decode(rd('docrx-logo-dark.b64')).decode().replace('#FFFFFF','#0D3F3A')
    LOGO_L='data:image/svg+xml;base64,'+base64.b64encode(_svg.encode()).decode()
    # The Bangla homepage is the domain root; never expose /index.html in the language switch.
    other='/en.html' if B else '/'
    bar=''
    if C.get('announcement',{}).get('show'):
        bar=(f'<div class="ann" role="region" aria-label="{q(t("bar.label"))}"><div class="in"><span>{t("bar.text",lrx=nf(P["launch"]["freeRx"]),lmo=nf(P["launch"]["months"]))}</span>'
             f'<a href="{APP}">{t("cta.request")}</a></div></div>')
    def header(anchor,alt=None):
        o=alt or other
        lang=(f'<a class="lt" href="{o}" lang="en" hreflang="en">English</a>' if B else f'<a class="lt" href="{o}" lang="bn" hreflang="bn">বাংলা</a>')
        return bar+f'''<header class="top"><div class="tb"><a class="logo" href="{anchor}#top" aria-label="{q(t('nav.logo_label'))}"><img src="{LOGO_L}" alt="DocRx" width="98" height="32"></a>
<div class="rt"><nav aria-label="{q(t('nav.menu_label'))}"><a href="{anchor}#features">{t('nav.features')}</a><a href="{anchor}#price">{t('nav.pricing')}</a><a href="{anchor}#faq">{t('nav.faq')}</a></nav>
{lang}<a class="btn go" href="{APP}">{t('cta.request')}</a></div></div></header>'''
    wa=C['whatsapp']
    footer=f'''<footer class="ft"><div class="in"><img src="{LOGO}" alt="DocRx" width="94" height="30"><ul><li><a href="{FN['privacy']}">{t('footer.privacy')}</a></li><li><a href="{FN['terms']}">{t('footer.terms')}</a></li><li><a href="https://wa.me/{C['whatsappIntl']}">{t('footer.contact')} <span class="num">{wa}</span></a></li><li><span>{t('footer.tagline')}</span></li></ul></div></footer>'''

    # ---------- hero ----------
    sw=t('hero.pad_switch')
    def hero_pic(inner,w,h,label,left,top):
        switch=f'<button type="button" class="pill light a" role="switch" aria-checked="false" data-padsw style="position:absolute;left:{left}px;top:{top}px;animation-delay:.15s;gap:12px"><span class="trk" aria-hidden="true"><i></i></span>{sw}</button>'
        return f'<div class="fit" style="--w:{w};--h:{h}" role="group" aria-label="{q(label)}"><div class="fi"><div aria-hidden="true">{inner}</div>{switch}</div></div>'
    def padwin(k,w,left,top,delay):
        return (f'<div class="u win a" data-ui style="position:absolute;left:{left}px;top:{top}px;width:{w}px;animation-delay:{delay}s;border-color:transparent">'
                f'<div data-pad-off>{F["pad_off_"+k]}</div><div data-pad-on hidden>{F["pad_on_"+k]}</div></div>')
    padlabel=t('hero.pad_label')
    hero_wide=(f'<div class="a hint" style="position:absolute;left:372px;top:34px;animation-delay:.25s">{t("hero.hint_on")}</div>'
      +padwin('d',672,24,92,.05)
      +f'<div style="position:absolute;left:24px;top:610px">{F["search_sat_d"]}</div>'
      +f'<div class="hint" style="position:absolute;left:380px;top:846px">{t("hero.hint_sample")}</div>')
    hero_ph=(padwin('p',650,-258,170,.05)
      +f'<div style="position:absolute;left:16px;top:76px">{F["search_sat_p"]}</div>')
    curve=f'<svg class="crv" viewBox="0 0 110 300" fill="none" aria-hidden="true"><path d="M104 4C30 40 4 130 18 220C24 258 40 280 66 292" stroke="{TERRA}" stroke-width="3" stroke-linecap="round"/><circle cx="104" cy="4" r="6" fill="{TERRA}"/></svg>'
    hero=f'''<section class="hero" id="top" aria-labelledby="h1"><div class="in">
<div class="h-l"><h1 id="h1">{t('hero.h1')}</h1>
<p class="sub">{t('hero.sub')}</p>
<p class="pl"><b>{t('hero.free',lrx=nf(P['launch']['freeRx']),lmo=nf(P['launch']['months']),arx=nf(P['after']['freeRx']))}</b> {t('hero.price_big')} {t('hero.price_unit')}</p>
<div class="acts"><a class="btn" href="{APP}">{t('cta.request')}</a><a class="btn ol" href="#demo">{t('hero.see_how')}</a></div>
<p class="note">{t('hero.access_note')}</p></div>
<div class="h-r">{curve}<div class="pnl">
<div class="v-w" style="width:100%">{hero_pic(hero_wide,720,888,padlabel,24,24)}</div>
<div class="v-p" style="width:100%;max-width:520px">{hero_pic(hero_ph,390,620,padlabel,16,16)}</div>
</div></div></div></section>'''

    # ---------- outcomes accordion + at a glance ----------
    TB=F['tabs']
    OUT=[(TB[0]['phone'],TB[0]['pdim'],TB[0]['tint'][0]),(TB[3]['phone'],TB[3]['pdim'],TB[3]['tint'][0]),(TB[1]['phone'],TB[1]['pdim'],TB[1]['tint'][0]),
         (TB[4]['phone'],TB[4]['pdim'],TB[4]['tint'][0]),(TB[5]['phone'],TB[5]['pdim'],TB[5]['tint'][0]),(F['car_comp'][3],[350,250],TB[6]['tint'][0])]
    oi=L.items('out','.t')
    items='';stage='';css_o=''
    for k,i in enumerate(oi):
        pic_h,(pw,ph),tint=OUT[k]; ttl=t(f'out.{i}.t')
        ph_html=callouts(deskimg(pic_h))
        items+=(f'<details class="o-i" id="o{k}"{" open" if k==0 else ""} name="outc"><summary><span>{ttl}</span><span class="pm" aria-hidden="true"></span></summary>'
                f'<div class="o-b"><p>{t(f"out.{i}.d")}</p><div class="o-m" style="--g:{tint}">{pic(ph_html,pw,ph,ttl)}</div></div></details>')
        stage+=f'<div class="o-s s{k}" style="--g:{tint}">{pic(ph_html,pw,ph,ttl)}</div>'
        css_o+=f'.o-w:has(#o{k}[open]) .s{k}{{display:flex}}'
    css_o+='.o-w:not(:has(.o-i[open])) .s0{display:flex}'
    outcomes=f'''<section class="band acc-band" id="outcomes" aria-labelledby="oh"><div class="in"><h2 class="h2 ctr" id="oh">{t('out.h2')}</h2><div class="o-w"><div class="o-l">
<div class="o-list" role="group" aria-label="{q(t('out.label'))}">{items}</div><p class="o-cta"><a class="btn" href="{APP}">{t('cta.request')}</a></p></div>
<div class="o-r"><div class="o-st">{stage}</div></div></div></div></section>'''
    gl=[(t('hero.fact1_value'),t('hero.fact1_label')),(t('hero.fact2_value'),t('hero.fact2_label')),(nf(C['calculators']),t('glance.calc')),(t('hero.fact3_value'),t('hero.fact3_label'))]
    glance=(f'<section class="band glance" aria-labelledby="gh"><div class="in"><h2 class="h2 ctr" id="gh">{t("glance.h2")}</h2><ul>'
            +''.join(f'<li><b class="disp">{v}</b><span>{lb}</span></li>' for v,lb in gl)+
            f'</ul><div class="gcard"><div><h3>{t("glance.card_t")}</h3><p>{t("hero.access_note")}</p></div><a class="btn" href="{APP}">{t("cta.request")}</a></div></div></section>')

    # ---------- features hub: chips + a row of tinted cards ----------
    TBH=F['tabs']; HUBMAP=[0,1,3,4,5,6]
    ck='<svg width="22" height="22" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#0D3F3A"/><path d="M7 12.5l3.2 3.2L17 8.8" stroke="#F6F2E9" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    hcards='';hchips=''
    for k,ti in enumerate(HUBMAP):
        tb=TBH[ti]; i=k+1; nm=t(f'hub.{i}.name')
        lis=''.join(f'<li>{ck}<span>{t(f"hub.{i}.c{j}")}</span></li>' for j in range(1,9) if L.has(f'hub.{i}.c{j}'))
        pw,ph=tb['pdim']; shot=callouts(deskimg(tb['phone']))
        hcards+=(f'<li class="hc" style="--bg:{tb["tint"][1]};--g:{tb["tint"][0]}"><div class="ht"><h3>{nm}</h3><p class="hl">{t(f"hub.{i}.lead")}</p><ul class="hk">{lis}</ul></div>'
                 f'<div class="hp">{pic(shot,pw,ph,nm)}</div></li>')
        hchips+=f'<button type="button">{nm}</button>'
    harr=lambda d:f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>'
    hctl=(f'<div class="hctl"><button type="button" class="fc-btn pv" data-hub="pv" aria-label="{q(t("free.prev"))}">{harr("M19 12H5M12 5l-7 7 7 7")}</button>'
          f'<button type="button" class="fc-btn nx" data-hub="nx" aria-label="{q(t("free.next"))}">{harr("M5 12h14M12 5l7 7-7 7")}</button></div>')
    tabs=(f'<section class="band hub" id="features" aria-labelledby="fh"><div class="in"><div class="hub-h"><h2 class="h2" id="fh">{t('hub.h2')}</h2>{hctl}</div>'
          f'<div class="chips2" role="group" aria-label="{q(t("hub.aria"))}">{hchips}</div></div>'
          f'<ul class="hub-row" tabindex="0" aria-label="{q(t("hub.aria"))}">{hcards}</ul></section>')
    tab_css=''

    # ---------- why DocRx ----------
    wico=['<path d="M7 3h8l4 4v14H7z M15 3v4h4 M10 12h6 M10 16h6"/>','<path d="M12 3l8 3v6c0 4.5-3.4 7.8-8 9-4.6-1.2-8-4.5-8-9V6z M8.5 12l2.5 2.5 4.5-5"/>','<path d="M12 4a4 4 0 100 8 4 4 0 000-8z M4.5 20c.8-3.6 3.7-5.5 7.5-5.5s6.7 1.9 7.5 5.5"/>']
    wcols=''.join(f'<li><span class="wi"><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{wico[i-1]}</svg></span><h3>{t(f"why.{i}.t")}</h3><p>{t(f"why.{i}.d")}</p></li>' for i in (1,2,3))
    why=f'<section class="band why" aria-labelledby="wh"><div class="in"><h2 class="h2 ctr" id="wh">{t("why.h2")}</h2><div class="wbox"><ul class="wcol">{wcols}</ul></div></div></section>'

    # ---------- desk to pad ----------
    arrH=f'<svg class="h" height="24" viewBox="0 0 340 24" preserveAspectRatio="none" aria-hidden="true"><circle cx="6" cy="12" r="6" fill="{TERRA}"/><path d="M6 12H334" stroke="{TERRA}" stroke-width="2.4" stroke-dasharray="8 6" stroke-linecap="round" fill="none"/><circle cx="334" cy="12" r="6" fill="{TERRA}"/></svg>'
    arrV=f'<svg class="v" width="40" height="64" viewBox="0 0 40 64" aria-hidden="true"><path d="M20 4V52" fill="none" stroke="{TERRA}" stroke-width="2.4" stroke-dasharray="8 6" stroke-linecap="round"/><path d="M12 46L20 58L28 46" fill="none" stroke="{TERRA}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    diagram=f'''<section class="band demo" id="demo" aria-labelledby="dh"><div class="in"><h2 class="h2" id="dh" style="text-align:center">{t('diagram.h2')}</h2>
<p class="lead" style="text-align:center;margin:12px auto 0;max-width:700px">{t('diagram.lead')}</p>
<div class="dg"><div class="cd u" lang="en"><span class="pill lab">{t('diagram.reception')}</span>{F["desk_vitals"]}</div><div class="lk">{arrH}{arrV}</div><div class="cd u" lang="en"><span class="pill lab">{t('diagram.doctor')}</span>{F["pad_oe"]}</div></div></div></section>'''

    # ---------- pricing ----------
    Lc=P['launch'];A=P['after'];wd=P['workDays'];base=P['perRxPaisa']
    lm=nf(Lc['months'])
    ico_ai=f'<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="{TERRA}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/></svg>'
    months=Lc['months']+2
    cols='';mo='';ais=''
    for i in range(months):
        lo=i>=Lc['months']; v=A['freeRx'] if lo else Lc['freeRx']; ai=A['freeAi'] if lo else Lc['freeAi']
        cols+=f'<div class="col{" lo" if lo else ""}"><div class="v">{nf(v)}</div><div class="b" style="--v:{v}"></div></div>'
        mo+=f'<div>{t("allow.month")} {N(bn(i+1))}</div>'
        ais+=f'<div><span class="aip">{ico_ai}{N(nf(ai))}</span></div>'
    allow=f'''<section class="band" id="price" style="background:var(--surf)" aria-labelledby="ph1"><div class="in two"><div><h2 class="h2" id="ph1">{t('allow.h2')}</h2>
<p class="lead" style="margin-top:14px">{t('allow.lead',launch_months=lm)}</p>
<p style="margin-top:28px"><a class="btn" href="{APP}">{t('cta.request')}</a></p>
<p class="small" style="margin-top:14px">{t('allow.small',launch_months=lm)}</p></div>
<div class="pc al" role="group" aria-label="{q(t('allow.aria'))}"><p class="cap">{t('allow.cap')}</p>
<div class="brk"><div style="flex:{Lc['months']};--c:{GREEN}">{t('allow.launch',launch_months=lm)}</div><div style="flex:2;--c:#2A4942">{t('allow.after')}</div></div>
<div class="cols">{cols}</div><div class="mo">{mo}</div><div class="ai">{ais}</div></div></div></section>'''

    pk=P['packages']
    money=lambda x:'৳'+nf(int(x) if float(x).is_integer() else x)
    rows=''
    for i,p in enumerate(pk):
        off=f'<span class="off">{t("ladder.off",pct=nf(p["offPct"]))}</span>' if p['offPct'] else ''
        if p.get('ai'): full=t('ladder.name_rx_ai',rx=nf(p['rx']),ai=nf(p['ai']))
        else: full=t('ladder.name_rx',rx=nf(p['rx']))
        note=t('ladder.valid_ai') if p.get('ai') else ''
        w=round(p['ratePaisa']/base*100,1)
        rows+=(f'<li class="rr"><div class="rn"><b>{full}</b><span class="rv">{t("ladder.valid",months=N(nf(p["months"])))}{note}</span></div>'
               f'<div class="rt"><div class="rp"><b class="n">{nf(p["ratePaisa"])}</b><span class="u">{t("ladder.unit").replace("<br>"," ")}</span>{off}</div><div class="rbt"><div class="rb" style="--w:{w}%"></div></div></div>'
               f'<div class="rm">{money(p["price"])}</div></li>')
    ap=nf(P['aiPackNote']['ai'])
    ladder=f'''<section class="band" style="background:var(--sand)" aria-labelledby="ph2"><div class="in two rev"><div><h2 class="h2" id="ph2">{t('ladder.h2')}</h2>
<p class="lead" style="margin-top:14px">{t('ladder.lead')}</p></div>
<div class="pc ld" role="group" aria-label="{q(t('ladder.aria'))}"><p class="cap">{t('ladder.cap')}</p>
<ol class="rl">{rows}</ol>
<div class="ex">{ico_ai}<span><b style="font-weight:600">{t('ladder.ai_pack',ai=ap)}</b> {t('ladder.ai_pack_note')}</span></div></div></div></section>'''

    pick=[p for p in pk if p.get('picker')]
    def rowhtml(key,label):
        free=t('picker.free',n='<span class="num" data-o="free"></span>'); paid=t('picker.charged',n='<span class="num" data-o="paid"></span>')
        return f'''<div class="row" data-row="{key}"><div class="l">{label}</div><div class="d"><span>{t("picker.per_day")}</span><span class="nw num" data-o="day"></span><span class="old" data-old data-o="dayold"></span></div>
<div class="m">{t("picker.per_month")} <b class="num" data-o="mon"></b> <s data-old data-o="monold"></s></div><div class="meter" aria-hidden="true"><i class="f"></i><i class="c"></i></div>
<div class="ml"><span>{free}</span><span class="c">{paid}</span></div></div>'''
    nopack=t('picker.no_package')
    pchips=f'<button type="button" data-pk>{nopack}</button>'+''.join(f'<button type="button" data-pk>{t("picker.package_chip",rx=nf(p["rx"]))}</button>' for p in pick)
    ptchips=''.join(f'<button type="button" data-pt="{v}">{t("picker.patients_chip",n=bn(v))}</button>' for v in (20,40,70))
    notes=[t('picker.note_base',base=nf(base))]+[t('picker.note_package',rx=nf(p['rx']),rate=nf(p['ratePaisa']),months=nf(p['months'])) for p in pick]
    cfgjson=json.dumps({'workDays':wd,'perRxPaisa':base,'launch':Lc,'after':A,'packages':pk,'noPackLabel':nopack,'notes':notes},ensure_ascii=False)
    summ=t('picker.sum',pt=f'<b class="num" data-o="pt">{bn(40)}</b>',rx=f'<b class="num" data-o="rx">{nf(1040)}</b>')
    picker=f'''<section class="band" id="cost" style="background:var(--ground)" aria-labelledby="ph3"><div class="in two"><div><h2 class="h2" id="ph3">{t('picker.h2')}</h2>
<p class="lead" style="margin-top:14px">{t('picker.lead')}</p>
<div class="chips sq" role="group" aria-label="{q(t('picker.patients_aria'))}" style="margin-top:24px">{ptchips}</div>
<p class="small" style="margin-top:22px">{t('picker.small',days=N(nf(wd)))}</p></div>
<div class="pc pk" id="pk"><p class="sum">{summ}</p>
<div class="chips" role="group" aria-label="{q(t('picker.package_aria'))}">{pchips}</div>
<div aria-live="polite">{rowhtml("launch",t('picker.first',months=lm))}{rowhtml("after",t('picker.after'))}</div>
<p class="fn" data-o="fn"></p></div></div>
<script type="application/json" id="pricing-cfg">{cfgjson}</script></section>'''

    # ---------- free carousel ----------
    CAR=[(t(f'free.{i}.title'),t(f'free.{i}.text',calculators=N(nf(C['calculators']))),t(f'free.{i}.short')) for i in range(1,5)]
    cards=''
    for i,(ti,tx,sh) in enumerate(CAR):
        sn=f'<div class="fc-sn"><div class="v-w">{pic(F["car_wide"][i],640,316,ti)}</div><div class="v-p">{pic(F["car_comp"][i],350,250,ti)}</div></div>'
        cards+=f'<div class="fc-c" data-i="{i}">{sn}<div class="fc-tx"><h3>{ti}</h3><p>{tx}</p></div></div>'
    arr=lambda d:f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>'
    ctl=f'<div class="fc-ctl"><button type="button" class="fc-btn pv" data-fc="pv" aria-label="{q(t("free.prev"))}">{arr("M19 12H5M12 5l-7 7 7 7")}</button><span class="fc-cnt num" data-cnt aria-live="polite">{bn(1)} / {bn(len(CAR))}</span><button type="button" class="fc-btn nx" data-fc="nx" aria-label="{q(t("free.next"))}">{arr("M5 12h14M12 5l7 7-7 7")}</button></div>'
    ftabs=''.join(f'<button type="button">{sh}</button>' for _,_,sh in CAR)
    free=f'''<section class="band dk" id="free" aria-roledescription="carousel" aria-labelledby="fh2"><div class="in"><div class="fc"><div class="fc-head"><div><h2 class="h2" id="fh2">{t('free.h2')}</h2>
<p class="lead" style="margin-top:12px">{t('free.lead')}</p></div>{ctl}</div>
<div class="fc-stage">{cards}</div><div class="fc-tabs">{ftabs}</div></div></div></section>'''

    # ---------- quote (the one real quote, as a dark card) ----------
    qn=t('quotes.real_name'); ini=re.sub(r'^(ডা\.|Dr\.)\s*','',qn)[:1]
    quotes=(f'<section class="band qt" id="quotes" aria-labelledby="qh"><div class="in"><figure class="qbox"><h2 id="qh">{t("quotes.h2")}</h2>'
            f'<blockquote><q>{t("quotes.real_title")}</q><p>{t("quotes.real_body")}</p></blockquote>'
            f'<figcaption class="by"><span class="av" aria-hidden="true">{ini}</span><span><b>{qn}</b><span>{t("quotes.real_role")}</span></span></figcaption></figure></div></section>')

    # ---------- three tiles ----------
    tar='<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>'
    tiles=(f'<section class="band tiles" aria-labelledby="th"><div class="in"><h2 class="h2" id="th">{t("tiles.h2")}</h2><div class="tl3">'
           f'<a class="tile t1" href="#cost"><span class="e">{t("tiles.1.e")}</span><b>{t("picker.h2")}</b><p>{t("tiles.1.d")}</p><span class="go">{t("tiles.1.a")}{tar}</span></a>'
           f'<a class="tile t2" href="#free" data-fc-go="2"><span class="e">{t("tiles.2.e")}</span><b>{t("tiles.2.t",calculators=nf(C["calculators"]))}</b><p>{t("tiles.2.d")}</p><span class="go">{t("tiles.2.a")}{tar}</span></a>'
           f'<a class="tile t3" href="#faq" data-open="#faq-count"><span class="e">{t("tiles.3.e")}</span><b>{t("tiles.3.t")}</b><p>{t("tiles.3.d")}</p><span class="go">{t("tiles.3.a")}{tar}</span></a></div></div></section>')

    # ---------- faq ----------
    arrow=f'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#2A4942" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
    strip=('<div class="ls">'+f'<span class="st"><b>Draft</b><span>{t("faq.strip_free")}</span></span>{arrow}<span class="st c"><b>Finalised</b><span>{t("faq.strip_counted")}</span></span>{arrow}<span class="st c"><b>Revise</b><span>{t("faq.strip_new")}</span></span>{arrow}<span class="st c"><b>Delete</b><span>{t("faq.strip_still")}</span></span></div>')
    fkw=dict(launch_months=lm,launch_rx=nf(Lc['freeRx']),launch_ai=nf(Lc['freeAi']),after_rx=nf(A['freeRx']),after_ai=nf(A['freeAi']),strip=strip)
    def acc(prefix,open0=False):
        out=''
        for i in L.items(prefix,'.q'):
            out+=f'<details class="ac"{" id=faq-count" if (prefix=="faq.price" and i==1) else ""}{" open" if (open0 and i==1) else ""}><summary><span>{t(f"{prefix}.{i}.q")}</span><span class="pl" aria-hidden="true"></span></summary><div class="ans">{t(f"{prefix}.{i}.a",**fkw)}</div></details>'
        return f'<div class="acw">{out}</div>'
    faq=f'''<section class="band" id="faq" aria-labelledby="fqh"><div class="in fq"><div><h2 class="h2" id="fqh">{t('faq.h2')}</h2>
<p style="margin-top:20px;font-size:18px;line-height:1.7">{t('faq.help')} <a href="https://wa.me/{C['whatsappIntl']}" class="num" style="white-space:nowrap">{wa}</a></p></div>
<div><div class="grp"><h3 class="g">{t('faq.group_app')}</h3>{acc('faq.app',True)}</div><div class="grp"><h3 class="g">{t('faq.group_price')}</h3>{acc('faq.price')}</div></div></div></section>'''
    faq_entities=[]
    for prefix in ('faq.app','faq.price'):
        for i in L.items(prefix,'.q'):
            question=t(f'{prefix}.{i}.q')
            answer=t(f'{prefix}.{i}.a',**fkw)
            answer=html.unescape(re.sub(r'<[^>]*>',' ',answer))
            answer=re.sub(r'\s+',' ',answer).strip()
            faq_entities.append({"@type":"Question","name":question,"acceptedAnswer":{"@type":"Answer","text":answer}})
    faq_schema={"@type":"FAQPage","mainEntity":faq_entities}

    stp=''.join(f'<li><span class="sn disp">{N(bn(i)) if B else i}</span><div><b>{t(f"steps.{i}.t")}</b><p>{t(f"steps.{i}.d")}</p></div></li>' for i in (1,2,3))
    steps=(f'<section class="band steps" aria-labelledby="sth"><div class="in sgrid"><div class="sl"><h2 class="h2" id="sth">{t("steps.h2")}</h2>'
           f'<div class="acts"><a class="btn" href="{APP}">{t("cta.request")}</a><a class="btn ol" href="https://wa.me/{C["whatsappIntl"]}">{t("closing.wa")}</a></div></div>'
           f'<div class="sr"><ol class="stp">{stp}</ol></div></div></section>')
    closing=(f'<section class="cta-band" aria-labelledby="ch"><div class="in"><div class="cbox"><h2 id="ch">{t("closing.h2")}</h2>'
             f'<div class="acts"><a class="btn cr" href="{APP}">{t("cta.request")}</a><a class="btn ol" href="https://wa.me/{C["whatsappIntl"]}">{t("closing.wa")}</a></div></div></div></section>')

    FONTS=('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@400;500;600&family=Noto+Serif+Bengali:wght@500;700&family=Inter:wght@400;500;600&family=Lora:wght@600;700&display=swap' if B else
           'https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500..700&family=Plus+Jakarta+Sans:wght@400..700&family=Inter:wght@400;500;600&family=Lora:wght@600;700&family=Hind+Siliguri:wght@400;500&display=swap')
    DIGITS='https://fonts.googleapis.com/css2?family=Noto+Sans+Bengali:wght@400..700&text=%E0%A7%A6%E0%A7%A7%E0%A7%A8%E0%A7%A9%E0%A7%AA%E0%A7%AB%E0%A7%AC%E0%A7%AD%E0%A7%AE%E0%A7%AF%2C.%25%2B%E0%A7%B3&display=swap'
    fav='data:image/svg+xml;base64,'+rd('docrx-mark.b64')
    return dict(L=L,q=q,t=t,B=B,FN=FN,header=header,footer=footer,hero=hero,outcomes=outcomes,glance=glance,why=why,out_css=css_o,tabs=tabs,diagram=diagram,allow=allow,ladder=ladder,picker=picker,free=free,quotes=quotes,faq=faq,faq_schema=faq_schema,closing=closing,steps=steps,tiles=tiles,tab_css=tab_css,FONTS=FONTS,DIGITS=DIGITS,fav=fav)

def meta(S,title,desc,page,og_title=None,og_desc=None):
    q,B=S['q'],S['B']; LGc='bn' if B else 'en'
    og=f'<meta name="theme-color" content="#0D3F3A"><meta property="og:type" content="website"><meta property="og:site_name" content="DocRx"><meta property="og:title" content="{q(og_title or title)}"><meta property="og:description" content="{q(og_desc or desc)}"><meta property="og:locale" content="{"bn_BD" if B else "en_GB"}"><meta name="twitter:card" content="summary_large_image">'
    og+=f'<meta name="twitter:title" content="{q(og_title or title)}"><meta name="twitter:description" content="{q(og_desc or desc)}">'
    base=C['siteUrl'].rstrip('/') if C.get('siteUrl') else ''
    if base and page in FILES[LGc]:
        def public_url(lang):
            route='/' if page=='home' and lang=='bn' else '/'+FILES[lang][page]
            return base+route
        canonical=public_url(LGc)
        og+=f'<link rel="canonical" href="{q(canonical)}"><meta property="og:url" content="{q(canonical)}">'
        og+=f'<link rel="alternate" hreflang="bn" href="{q(public_url("bn"))}"><link rel="alternate" hreflang="en" href="{q(public_url("en"))}"><link rel="alternate" hreflang="x-default" href="{q(public_url("bn"))}">'
    img=C.get('ogImage') or (base+'/og.png' if base and os.path.exists(ROOT+'og.png') else '')
    if img: og+=f'<meta property="og:image" content="{q(img)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{q(og_title or title)}"><meta name="twitter:image" content="{q(img)}">'
    if page=='home':
        app={"@type":"SoftwareApplication","name":"DocRx","applicationCategory":"HealthApplication","operatingSystem":"Web","inLanguage":LGc,"description":desc,"offers":{"@type":"Offer","price":"0","priceCurrency":"BDT"}}
        if base: app["url"]=public_url(LGc)
        graph=[app,S['faq_schema']]
        # Google site names are declared on the domain root homepage only.
        if base and LGc=='bn':
            graph.insert(0,{"@type":"WebSite","name":"DocRx","alternateName":"docrxbd.com","url":base+'/'})
        ld={"@context":"https://schema.org","@graph":graph}
        og+='<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False).replace('</','<\\/')+'</script>'
    return og

def shell(S,title,desc,page,body,extra_css='',og_title=None,og_desc=None):
    q,B=S['q'],S['B']
    og=meta(S,title,desc,page,og_title,og_desc)
    doc=f'''<!doctype html><html lang="{'bn' if B else 'en'}"><head><meta charset="utf-8"><!-- GENERATED FILE. Do not edit here. Change the words in content/bn.txt or content/en.txt; prices and links in content/settings.json. --><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<script>/* Normalize the legacy homepage file URL. */if(location.pathname==="/index.html")location.replace("/"+location.search+location.hash);</script>
<title>{q(title)}</title><meta name="description" content="{q(desc)}"><link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png"><link rel="icon" type="image/png" sizes="192x192" href="/favicon-192x192.png"><link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">{og}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{S['FONTS']}"><link rel="stylesheet" href="{S['DIGITS']}">
<style>{APPCSS}
{SITECSS}
{extra_css}</style></head><body>
<a class="skip" href="#main">{S['t']('site.skip')}</a>
{body}
</body></html>'''
    doc=re.sub(r'/_blob/[0-9a-f]+','data:image/webp;base64,'+rd('deskm.b64'),doc)
    assert '@@' not in doc and '/_blob/' not in doc
    return doc

def home(LG):
    S=build(LG); t=S['t']
    body=(S['header']('')+f'\n<main id="main">{S["hero"]}{S["outcomes"]}{S["glance"]}{S["tabs"]}{S["why"]}{S["diagram"]}{S["allow"]}{S["ladder"]}{S["picker"]}{S["free"]}{S["steps"]}{S["quotes"]}{S["tiles"]}{S["faq"]}{S["closing"]}</main>\n'
          +S['footer']+f'\n<script>{rd("site.js")}</script>')
    return shell(S,t('site.title'),t('site.description'),'home',body,S['tab_css']+S['out_css'],t('site.og_title'),t('site.og_description'))

def legal(LG,kind):
    S=build(LG); t=S['t']; L=S['L']; B=S['B']; esc=S['q']
    def conv(s):
        s=esc(s).replace('{wa}',f'<a href="https://wa.me/{C["whatsappIntl"]}" class="num">{C["whatsapp"]}</a>')
        return re.sub(r'\[\[(.+?)\]\]',lambda m:tag(m.group(1)),s)
    secs=''
    for i in L.items(kind,'.h'):
        inner='';bul=[]
        def flush():
            nonlocal inner,bul
            if bul: inner+='<ul>'+''.join(f'<li>{conv(x)}</li>' for x in bul)+'</ul>'; bul=[]
        j=1
        while L.has(f'{kind}.{i}.{j}'):
            v=t(f'{kind}.{i}.{j}',wa='{wa}')
            if v.startswith('• '): bul.append(v[2:])
            else: flush(); inner+=f'<p>{conv(v)}</p>'
            j+=1
        flush()
        secs+=f'<section><h2>{esc(t(f"{kind}.{i}.h"))}</h2>{inner}</section>'
    title=t(f'{kind}.title'); intro=t(f'{kind}.intro')
    body=(S['header'](S['FN']['home'],FILES['en' if B else 'bn'][kind])+f'''\n<main id="main"><article class="legal"><p class="back"><a href="{S['FN']['home']}">← {t('legal.back')}</a></p>
<h1>{esc(title)}</h1><p class="meta">{esc(t('legal.date'))} {tag(esc(t('legal.draft')))}</p><p class="intro">{esc(intro)}</p>{secs}</article></main>\n'''+S['footer'])
    return shell(S,f"{title} · DocRx",intro,kind,body)

def notfound():
    Sb=build('bn'); Se=build('en'); tb,te=Sb['t'],Se['t']; esc=Sb['q']
    LOGO='data:image/svg+xml;base64,'+rd('docrx-logo-dark.b64')
    body=(f'<main id="main" class="nf"><img src="{LOGO}" alt="DocRx" width="94" height="30"><h1>{esc(tb("nf.h"))}</h1><p>{esc(tb("nf.p"))}</p>'
          f'<p><a class="btn" href="/">{esc(tb("nf.home"))}</a></p><hr><h1 lang="en">{esc(te("nf.h"))}</h1><p lang="en">{esc(te("nf.p"))}</p>'
          f'<p><a class="btn" href="/en.html" lang="en">{esc(te("nf.home"))}</a></p></main>')
    return shell(Sb,tb('nf.h')+' · DocRx',tb('nf.p'),'404',body,'.nf{max-width:560px;margin:0 auto;padding:clamp(40px,8vw,96px) var(--pad);text-align:left}.nf img{height:30px;width:auto;margin-bottom:28px;background:var(--green);padding:10px 14px;border-radius:8px;box-sizing:content-box}.nf h1{font-family:var(--disp);font-weight:700;font-size:clamp(26px,2vw + 16px,36px);line-height:1.4;color:var(--green)}.nf p{margin:12px 0 0;font-size:18px;line-height:1.6;color:var(--muted)}.nf hr{border:0;border-top:1px solid var(--line);margin:40px 0 32px}.nf .btn{margin-top:8px}')

def git_date(paths,pattern=None):
    cmd=['git','log','-1','--format=%cs']
    if pattern: cmd+=['-G',pattern]
    try:
        value=subprocess.check_output(cmd+['--']+paths,cwd=ROOT,stderr=subprocess.DEVNULL,text=True).strip()
        return value or None
    except (OSError,subprocess.CalledProcessError):
        return None

def page_lastmod(LG,page):
    # Content files combine homepage and legal copy, so track only the key
    # prefixes consumed by the specific generated page.
    content_path='content/'+LG+'.txt'
    prefixes=set()
    try:
        for line in open(ROOT+content_path,encoding='utf-8'):
            if '=' not in line or line.lstrip().startswith('#'): continue
            key=line.split('=',1)[0].strip()
            if '.' in key: prefixes.add(key.split('.',1)[0])
    except OSError:
        prefixes=set()
    if page=='home':
        prefixes-={'privacy','terms','legal','nf'}
    elif page=='privacy':
        prefixes={'nav','cta','bar','footer','legal','privacy'}
    elif page=='terms':
        prefixes={'nav','cta','bar','footer','legal','terms'}
    dates=[]
    common=git_date(['content/settings.json','_build/'])
    specific=git_date([content_path],r'^(?:'+ '|'.join(re.escape(x) for x in sorted(prefixes))+r')\\.')
    for value in (common,specific):
        if value: dates.append(value)
    return max(dates) if dates else None

def extras():
    for asset in ('favicon.svg','favicon-32x32.png','favicon-192x192.png','apple-touch-icon.png','site.webmanifest'):
        if not os.path.isfile(ROOT+asset):
            raise SystemExit(f'Required website icon asset is missing: {asset}')
    open(ROOT+'404.html','w',encoding='utf-8').write(notfound())
    base=C['siteUrl'].rstrip('/') if C.get('siteUrl') else ''
    open(ROOT+'robots.txt','w',encoding='utf-8').write('User-agent: *\\nAllow: /\\n'+(f'Sitemap: {base}/sitemap.xml\\n' if base else ''))
    sm=ROOT+'sitemap.xml'
    if base:
        urls=[]
        for LG in ("bn","en"):
            for page,fn in FILES[LG].items():
                loc=base+("/" if LG=="bn" and page=="home" else "/"+fn)
                lastmod=page_lastmod(LG,page)
                lastmod_xml=f'<lastmod>{lastmod}</lastmod>' if lastmod else ''
                alternates=(f'<xhtml:link rel="alternate" hreflang="bn" href="{base+("/" if page=="home" else "/"+FILES["bn"][page])}"/>'
                            f'<xhtml:link rel="alternate" hreflang="en" href="{base+"/"+FILES["en"][page]}"/>')
                if page=="home":
                    alternates+=f'<xhtml:link rel="alternate" hreflang="x-default" href="{base}/"/>'
                urls.append(f'<url><loc>{loc}</loc>{lastmod_xml}{alternates}</url>')
        sitemap=('<?xml version="1.0" encoding="UTF-8"?>'
                 '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                 'xmlns:xhtml="http://www.w3.org/1999/xhtml">'+''.join(urls)+'</urlset>')
        open(sm,'w',encoding='utf-8').write(sitemap)
    elif os.path.exists(sm): os.remove(sm)

if __name__=='__main__':
    for LG in ('bn','en'):
        for page,fn in FILES[LG].items():
            doc=home(LG) if page=='home' else legal(LG,page)
            open(ROOT+fn,'w',encoding='utf-8').write(doc)
            print(fn,len(doc))
    extras()
