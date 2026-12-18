"""Builds the plug-in solar site: index.html + one page per state that has a plug-in solar law.
Data checked 2026-12-18 (see research_notes/calculator_data.md). Re-run after editing DATA."""
import json, os, html
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://kubaflo.github.io/plug-in-solar-calculator"
UPDATED = "December 18, 2026"

# state: (code, cents/kWh YTD Sep 2026 EIA, peak sun hours)
STATES = {
"Alabama":("AL",16.53,5.21),"Alaska":("AK",27.38,3.17),"Arizona":("AZ",15.30,6.54),"Arkansas":("AR",13.85,5.18),
"California":("CA",32.35,6.08),"Colorado":("CO",16.92,5.66),"Connecticut":("CT",27.44,4.53),"Delaware":("DE",18.08,4.80),
"District of Columbia":("DC",24.96,4.90),"Florida":("FL",15.25,5.48),"Georgia":("GA",15.58,5.17),"Hawaii":("HI",46.64,5.82),
"Idaho":("ID",13.14,5.22),"Illinois":("IL",19.22,4.51),"Indiana":("IN",17.04,4.66),"Iowa":("IA",14.60,4.75),
"Kansas":("KS",15.33,5.39),"Kentucky":("KY",14.12,4.79),"Louisiana":("LA",13.28,5.32),"Maine":("ME",30.33,4.55),
"Maryland":("MD",21.34,4.88),"Massachusetts":("MA",30.27,4.70),"Michigan":("MI",21.88,4.47),"Minnesota":("MN",16.54,4.61),
"Mississippi":("MS",14.98,5.26),"Missouri":("MO",14.49,5.03),"Montana":("MT",14.28,4.76),"Nebraska":("NE",13.03,4.98),
"Nevada":("NV",13.35,6.41),"New Hampshire":("NH",27.12,4.58),"New Jersey":("NJ",24.14,4.66),"New Mexico":("NM",15.53,6.42),
"New York":("NY",29.17,4.50),"North Carolina":("NC",15.00,5.25),"North Dakota":("ND",12.62,4.45),"Ohio":("OH",18.84,4.54),
"Oklahoma":("OK",14.01,5.50),"Oregon":("OR",15.49,4.06),"Pennsylvania":("PA",21.24,4.79),"Rhode Island":("RI",29.14,4.70),
"South Carolina":("SC",15.97,5.33),"South Dakota":("SD",14.75,4.86),"Tennessee":("TN",13.73,4.82),"Texas":("TX",16.01,5.22),
"Utah":("UT",13.21,5.39),"Vermont":("VT",24.02,4.36),"Virginia":("VA",17.03,5.01),"Washington":("WA",14.47,3.95),
"West Virginia":("WV",15.64,4.57),"Wisconsin":("WI",19.09,4.58),"Wyoming":("WY",14.09,5.36),
}

# Enacted laws. status: "in effect" / "from <date>"
LAWS = {
"UT":dict(bill="HB 340 (2025), Utah Code §54-15-601",signed="March 25, 2025",effective="May 7, 2025",cap=1200,
  notice="No utility notification required.",
  reqs=["Standard 120 V outlet, up to 1,200 W","Meets the National Electrical Code and is certified by a nationally recognized testing lab (UL or equivalent)","Must not energize the building during a power outage (anti-islanding)","No interconnection agreement, utility approval, fees or extra equipment"],
  src="https://le.utah.gov/Session/2025/bills/enrolled/HB0340.pdf"),
"VA":dict(bill="HB 395 / SB 250 (Acts 2026 ch. 1052 and ch. 998), Va. Code §56-596.8",signed="April 22, 2026",effective="January 1, 2027",cap=1200,
  notice="Utility notification required on the State Corporation Commission form; the utility has 15 days to respond.",
  reqs=["Up to 1,200 W per customer or dwelling unit","NEC compliant and certified by a nationally recognized testing lab, with anti-islanding","No interconnection agreement, approval or fees","Landlords with more than 4 units cannot ban it but may set reasonable limits; tenants give 7 days' notice","HOA covenants are not overridden"],
  src="https://law.lis.virginia.gov/vacodeupdates/title56/section56-596.8/"),
"ME":dict(bill="LD 1730 (P.L. 2026 ch. 644), 35-A MRSA §3475",signed="April 6, 2026",effective="July 29, 2026",cap=1200,
  notice="Up to 420 W: no notice. 420–1,200 W: licensed electrician, dedicated circuit, and utility notice within 30 days.",
  reqs=["Two tiers: up to 420 W, and 420–1,200 W per service address","UL 3700, a comparable testing-lab standard, or NEC compliance","Must shut off within 0.2 seconds of a grid outage","No interconnection application, agreement or fees; no net billing credit"],
  src="https://legislature.maine.gov/legis/bills/display_ps.asp?LD=1730&snum=132"),
"MD":dict(bill="HB 1532 (Utility RELIEF Act, ch. 353), PUA §7-321",signed="May 12, 2026",effective="2026 (emergency bill; consumer counsel cites July 1, 2026)",cap=1200,
  notice="You must notify your utility before installing.",
  reqs=["Up to 1,200 W, one system per meter, residential only","UL or equivalent testing-lab certification","No interconnection agreement or fees","If the utility requires a disconnect switch, the customer pays for it"],
  src="https://psc.maryland.gov/regulated-utilities/electricity/renewable-energy/balcony-solar/"),
"CO":dict(bill="HB26-1007 (Session Laws ch. 127), CRS §40-2-140",signed="May 7, 2026",effective="August 12, 2026 (sales and HOA rules from January 1, 2027)",cap=1920,
  notice="Your utility may require notice.",
  reqs=["Up to 1,920 W — the highest cap in the US — one system per address","Testing-lab listed with anti-islanding; from 2027 units over 391 W must be UL-listed to be sold","No approval or fees","HOA bans are void; reasonable HOA rules are allowed"],
  src="https://leg.colorado.gov/bills/hb26-1007"),
"CT":dict(bill="HB 5340 (Public Act 26-127, §§9–10)",signed="June 4, 2026",effective="October 1, 2026",cap=1200,
  notice="No utility notification required.",
  reqs=["Up to 1,200 W, one device on a 120 V outlet","Testing-lab listing plus UL 1741, NEC and IEEE 1547","Anti-islanding protection","No interconnection agreement, approval or fees"],
  src="https://www.cga.ct.gov/2026/ACT/PA/PDF/2026PA-00127-R00HB-05340-PA.PDF"),
"VT":dict(bill="S.202 (Act 149)",signed="June 2026",effective="July 1, 2026",cap=1200,
  notice="No approval or fees.",
  reqs=["Up to 1,200 W per meter","UL 3700 or equivalent plus IEEE 1547-2018","Not eligible for net metering"],
  src="https://legislature.vermont.gov/bill/status/2026/S.0202"),
"NH":dict(bill="SB 540-FN (ch. 262), RSA 362-A:10",signed="July 2026",effective="January 1, 2027",cap=1200,
  notice="Utility notice is optional and for notification purposes only.",
  reqs=["Up to 1,200 W AC per metered customer","Certified by a nationally recognized testing lab","No interconnection agreement, approval or fees"],
  src="https://gc.nh.gov/bill_status/billinfo.aspx?id=1317"),
"NJ":dict(bill="S2368/A4836, Garden State Balcony Solar Act (P.L.2026 c.82)",signed="September 1, 2026",effective="March 1, 2027",cap=1200,
  notice="No utility approval required.",
  reqs=["Up to 1,200 W","UL 3700, NEC and Uniform Construction Code (devices up to 400 W have lighter rules)","No interconnection, metering, fees or approvals","Landlords and HOAs cannot ban it but may set reasonable limits; towns cannot ban it or require permits"],
  src="https://pub.njleg.gov/Bills/2026/PL26/82_.PDF"),
"CA":dict(bill="SB 868, Plug and Play Solar Act",signed="September 30, 2026",effective="January 1, 2027",cap=1200,
  notice="No utility permission or fees.",
  reqs=["Up to 1,200 W AC per dwelling","UL or testing-lab certified","Exempt from interconnection rules until January 2030"],
  src="https://www.gov.ca.gov/2026/09/30/governor-gavin-newsom-signs-landmark-solar-package-to-unleash-more-clean-energy-in-california/"),
}
PENDING = {
"NY":"The SUNNY Act (S8512C / A9111C) passed the legislature and was sent to the governor on December 8, 2026. It is awaiting signature.",
"MA":"Plug-in solar is part of an energy bill (H.5175 / S.3166) that has been in conference committee since July 2026.",
"RI":"A plug-in solar bill (H7269) did not pass in 2026.",
}
for c in ["AZ","DE","DC","HI","IL","MI","MN","NC","OH","PA"]:
    PENDING.setdefault(c,"Plug-in solar bills have been introduced but none has been enacted yet.")

# (label, DC watts, AC cap, price)
KITS = [
 ("Bright Saver 180 W (non-member price)",180,180,399),
 ("Bright Saver 360 W (non-member price)",360,360,599),
 ("NAZ Solar Electric 870 W kit",870,800,939),
 ("EcoFlow STREAM Ultra + 2×400 W panels (with battery)",800,1200,1999),
 ("Typical 1,200 W kit",1200,1200,2600),
]

def slug(name): return name.lower().replace(" ","-")
CODE2NAME = {v[0]:k for k,v in STATES.items()}

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..800&display=swap" rel="stylesheet">'

CSS = """:root{color-scheme:light dark;--sky1:light-dark(#4aa8f0,#1d2b5c);--sky2:light-dark(#bfe3ff,#e0875a);--bg:light-dark(#ffffff,#14172a);--ink:light-dark(#10213a,#f1f3fb);--muted:light-dark(#4d5d74,#aab2cc);--line:light-dark(#dbe4ef,#2c3355);--wall:#d06a43;--wall2:#b4532f;--sun:#ffc21a;--soft:light-dark(#eef6ff,#1b2038);--ok:light-dark(#0f6b3a,#7fe0a8);--okbg:light-dark(#dcf5e6,#12301f);--pend:light-dark(#1d4ed8,#a9c2ff);--pendbg:light-dark(#e3ecff,#1b2550);--nobg:light-dark(#f1f2f5,#22263a)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Archivo,system-ui,sans-serif;overflow-x:clip}
h1,h2,.num{font-family:Archivo,system-ui,sans-serif;font-stretch:125%;font-weight:800;line-height:1.05;letter-spacing:-.01em}
a{color:inherit;text-underline-offset:3px}
.band{padding-block:clamp(28px,4vw,64px);padding-left:max(5vw,16px);padding-right:max(5vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.sky{background:linear-gradient(180deg,var(--sky1),var(--sky2));color:#fff;padding-bottom:0;position:relative;overflow:hidden}
nav{display:flex;justify-content:space-between;gap:12px;align-items:center;font-weight:700;margin-bottom:clamp(16px,3vw,36px)}
nav b{font-stretch:125%;font-size:1.15rem}nav a{text-decoration:none}nav span{font-weight:500;opacity:.9;font-size:.92rem}
.hero{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:clamp(16px,3vw,48px);align-items:end}
@media(max-width:860px){.hero{grid-template-columns:1fr}}
.hero .txt{padding-bottom:clamp(28px,5vw,72px);text-shadow:0 1px 0 rgba(0,0,0,.08)}
.kicker{font-weight:700;margin:0 0 8px;opacity:.95}
h1{font-size:clamp(2.1rem,4.6vw,3.3rem);margin:0 0 18px}
.save{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.save .num{font-size:clamp(3.6rem,9vw,6.6rem);color:#fff}
.save span{font-size:1.15rem;font-weight:700}
#savesub{margin:6px 0 0;font-weight:500;opacity:.95}
svg.scene{display:block;width:100%;height:auto}
.panel .glass{fill:#16274a}.panel .cell{stroke:#3d5f9c;stroke-width:1}.panel .shine{fill:#9cc6ff;opacity:.28}
.panel{transition:opacity .3s}.panel.off{opacity:0}
.sunrays line{stroke:var(--sun);stroke-width:6;stroke-linecap:round}
.calc{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:clamp(20px,4vw,56px)}
@media(max-width:860px){.calc{grid-template-columns:1fr}}
fieldset{border:0;padding:0;margin:0 0 22px}
legend{font-weight:800;font-stretch:125%;font-size:1.05rem;margin-bottom:10px}
.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}
label{display:grid;align-content:start;gap:5px;font-size:.92rem;font-weight:600;color:var(--muted)}
input,select{width:100%;font:inherit;font-size:16px;font-weight:600;color:var(--ink);background:var(--bg);border:2px solid var(--line);border-radius:12px;padding:11px 12px;min-height:46px}
input:focus,select:focus{outline:none;border-color:var(--sky1)}
select option{background:var(--bg);color:var(--ink)}
.hint{color:var(--muted);font-size:.9rem;margin:8px 0 0}
.out{background:var(--soft);border-radius:20px;padding:clamp(18px,2.5vw,28px);align-self:start;position:sticky;top:16px}
.kpis{display:grid;grid-template-columns:1fr 1fr;gap:18px 16px}
.kpi .num{display:block;font-size:clamp(1.6rem,3vw,2.2rem)}
.kpi span{font-size:.88rem;color:var(--muted)}
.pay{margin-top:22px}
.pay h3{margin:0 0 8px;font-size:.95rem}
.bars{display:flex;align-items:center;gap:3px;height:120px;position:relative}
.bars div{flex:1;position:relative;height:100%}
.bars i{position:absolute;left:0;right:0;border-radius:4px}
.bars i.neg{background:var(--wall);opacity:.75}.bars i.pos{background:var(--sun)}
.bars::after{content:"";position:absolute;left:0;right:0;top:50%;border-top:2px solid var(--ink);opacity:.5}
.yrs{display:flex;justify-content:space-between;font-size:.8rem;color:var(--muted);margin-top:4px}
.law{border-radius:14px;padding:14px 16px;margin-top:20px;font-size:.95rem}
.law.ok{background:var(--okbg);color:var(--ok)}.law.pend{background:var(--pendbg);color:var(--pend)}.law.no{background:var(--nobg)}
.wallband{background:var(--wall);color:#fff}
.wallband h2{font-size:clamp(1.9rem,4vw,3rem);margin:0 0 10px}
.wallband p{max-width:60ch;margin:0 0 24px}
.states{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}
.st{display:block;background:rgba(255,255,255,.12);border:2px solid rgba(255,255,255,.35);border-radius:16px;padding:14px 16px;text-decoration:none;min-height:44px}
.st:hover,.st:focus-visible{background:rgba(255,255,255,.22);outline:none}
.st b{display:block;font-stretch:125%;font-size:1.15rem}
.st .w{display:block;height:8px;border-radius:4px;background:var(--sun);margin:10px 0 8px}
.st small{display:block;font-size:.85rem;opacity:.95}
.tag{display:inline-block;border-radius:999px;padding:2px 10px;font-size:.78rem;font-weight:700;background:#fff;color:var(--wall2)}
.tag.now{background:var(--sun);color:#3a2600}
.pending{margin-top:18px;font-size:.95rem;opacity:.95}
article{max-width:70ch}
article h2{font-size:clamp(1.6rem,3vw,2.2rem);margin:36px 0 10px}
article h3{font-size:1.05rem;margin:20px 0 4px}
.cta{display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between;align-items:center;background:var(--sun);color:#2b1d00}
.cta p{margin:0;max-width:56ch;font-size:1.05rem}
.cta a{background:#10213a;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:999px}
.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:.95rem}th,td{text-align:left;padding:10px 8px;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--muted);font-size:.85rem}
ul.req{padding-left:1.1em}ul.req li{margin:6px 0}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:16px;margin:24px 0}
.facts div{background:var(--soft);border-radius:16px;padding:14px 16px}.facts .num{display:block;font-size:1.7rem}.facts span{color:var(--muted);font-size:.88rem}
.crumb{font-weight:600;opacity:.95}.crumb a{color:#fff}
footer{color:var(--muted);font-size:.9rem;border-top:1px solid var(--line)}footer p{margin:4px 0}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
"""

def law_status(code):
    l = LAWS.get(code)
    if not l: return None
    return "in effect" if l["effective"].split(" (")[0] in ("May 7, 2025","July 29, 2026","August 12, 2026","October 1, 2026","July 1, 2026") or l["effective"].startswith("2026") else "from " + l["effective"].split(" (")[0]

def footer():
    return f"""<footer class="band"><div class="wrap"><p>Estimates only. Production uses state-average sun hours; your site, shading and equipment will differ. Law summaries are not legal advice — check the linked bill text and your utility. Data updated {UPDATED}.</p>
<p><a href="./">Calculator</a> · <a href="about.html">About</a> · <a href="privacy.html">Privacy</a> · © 2026 Plug-In Solar Calculator</p></div></footer><script src="ads.js" defer></script>"""

def head(title, desc, path, extra=""):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="claude:search" content="A plug-in balcony solar calculator for US states. Pick a state and kit to see yearly production, savings, payback and whether a state law allows it. Illustrated as a sunny apartment balcony with solar panels on the railing, sky-blue and terracotta.">
<meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{SITE}/{path}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="website">
{FONTS}<style>{CSS}</style>{extra}</head><body>"""

def nav():
    return '<nav><a href="./"><b>Plug-in solar calculator</b></a><span>Updated ' + UPDATED + '</span></nav>'

def states_grid():
    out=""
    for code,l in sorted(LAWS.items(), key=lambda kv: CODE2NAME[kv[0]]):
        name=CODE2NAME[code]; st=law_status(code)
        tag='<span class="tag now">In effect</span>' if st=="in effect" else f'<span class="tag">{html.escape((st[0].upper()+st[1:]))}</span>'
        out+=f'<a class="st" href="{slug(name)}.html"><b>{name}</b><span class="w" style="width:{l["cap"]/1920*100:.0f}%"></span><small>Up to {l["cap"]:,} W · {tag}</small></a>'
    return f'<div class="states">{out}</div>'

def laws_table():
    rows=""
    for code,l in sorted(LAWS.items(), key=lambda kv: CODE2NAME[kv[0]]):
        name=CODE2NAME[code]; st=law_status(code)
        rows+=f'<tr><td><a href="{slug(name)}.html">{name}</a></td><td>{l["cap"]:,} W</td><td>{"In effect" if st=="in effect" else html.escape((st[0].upper()+st[1:]))}</td></tr>'
    return f'<div class="scroll"><table><thead><tr><th>State</th><th>Max size</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table></div>'

# Balcony scene. Light from the upper left. Panels are shown/hidden to match the system size.
SCENE = """<svg class="scene" viewBox="0 0 640 520" role="img" aria-label="An apartment balcony with solar panels on the railing, plugged into a wall outlet, under the sun">
 <g id="sun" style="transition:transform .4s;transform-origin:120px 110px">
  <circle cx="120" cy="110" r="78" fill="#fff3b0" opacity=".35"/>
  <g class="sunrays">""" + "".join(f'<line x1="{120+70*__import__("math").cos(a/8*6.2832):.1f}" y1="{110+70*__import__("math").sin(a/8*6.2832):.1f}" x2="{120+92*__import__("math").cos(a/8*6.2832):.1f}" y2="{110+92*__import__("math").sin(a/8*6.2832):.1f}"/>' for a in range(8)) + """</g>
  <circle cx="120" cy="110" r="52" fill="var(--sun)"/>
  <path d="M84 92a52 52 0 0 1 52-34" stroke="#fff6c9" stroke-width="7" fill="none" stroke-linecap="round" opacity=".8"/>
 </g>
 <path d="M0 470 Q90 440 170 460 T330 452 L330 520 L0 520Z" fill="#ffffff" opacity=".18"/>
 <!-- building -->
 <rect x="250" y="40" width="390" height="480" fill="var(--wall)"/>
 <rect x="250" y="40" width="14" height="480" fill="#e8875f"/>
 <rect x="560" y="40" width="80" height="480" fill="var(--wall2)" opacity=".55"/>
 <!-- upper window -->
 <rect x="330" y="70" width="150" height="110" rx="4" fill="#2a4f86"/><rect x="330" y="70" width="150" height="110" rx="4" fill="none" stroke="#f6e3d6" stroke-width="8"/>
 <path d="M338 78 L400 78 L346 172 L338 172Z" fill="#9cc6ff" opacity=".35"/><line x1="405" y1="74" x2="405" y2="176" stroke="#f6e3d6" stroke-width="6"/>
 <!-- balcony door -->
 <rect x="350" y="230" width="140" height="190" rx="4" fill="#1f3c69"/><rect x="350" y="230" width="140" height="190" rx="4" fill="none" stroke="#f6e3d6" stroke-width="8"/>
 <path d="M358 238 L430 238 L366 412 L358 412Z" fill="#9cc6ff" opacity=".3"/><line x1="420" y1="234" x2="420" y2="416" stroke="#f6e3d6" stroke-width="6"/>
 <!-- outlet -->
 <rect x="512" y="262" width="26" height="38" rx="5" fill="#f6e3d6"/><circle cx="525" cy="274" r="3" fill="#5a3a2a"/><circle cx="525" cy="288" r="3" fill="#5a3a2a"/>
 <!-- plant --><g transform="translate(-262 -66)">
 <path d="M548 420 Q540 380 520 360 M552 420 Q556 372 580 350 M550 420 Q548 390 552 366" stroke="#2f7d4a" stroke-width="5" fill="none" stroke-linecap="round"/>
 <ellipse cx="520" cy="358" rx="12" ry="7" fill="#3f9a5c" transform="rotate(-30 520 358)"/><ellipse cx="580" cy="349" rx="13" ry="7" fill="#3f9a5c" transform="rotate(25 580 349)"/><ellipse cx="553" cy="364" rx="10" ry="6" fill="#4fb06c"/>
 <path d="M534 420 L566 420 L560 446 L540 446Z" fill="#8a3d22"/></g>
 <!-- slab + shadow -->
 <rect x="232" y="446" width="408" height="18" fill="#f2dccd"/><rect x="232" y="464" width="408" height="10" fill="#9c4526"/>
 <path d="M250 474 L640 474 L640 520 L290 520Z" fill="#000" opacity=".12"/>
 <!-- cable from panels to outlet -->
 <path id="cable" d="M288 334 C288 300 500 300 512 288" stroke="#1b1b1b" stroke-width="5" fill="none" stroke-linecap="round"/>
 <!-- railing posts -->
 <rect x="232" y="318" width="408" height="10" rx="3" fill="#2e2e33"/><rect x="232" y="318" width="408" height="3" fill="#6f7380"/>
 """ + "".join(f'<rect x="{240+i*44}" y="326" width="6" height="120" fill="#2e2e33"/>' for i in range(10)) + """
 <!-- panels on the railing, front face -->
 """ + "".join(f'''<g class="panel" id="pn{i}" transform="translate({242+i*98} 334)"><rect width="92" height="104" rx="3" fill="#cfd6e2"/><rect class="glass" x="4" y="4" width="84" height="96" rx="2"/>{"".join(f'<line class="cell" x1="{4+c*21}" y1="4" x2="{4+c*21}" y2="100"/>' for c in range(1,4))}{"".join(f'<line class="cell" x1="4" y1="{4+r*24}" x2="88" y2="{4+r*24}"/>' for r in range(1,4))}<path class="shine" d="M4 4 L46 4 L4 60Z"/></g>''' for i in range(4)) + """
</svg>"""

def calculator(default_state="California"):
    state_opts="".join(f'<option value="{v[0]}"{" selected" if k==default_state else ""}>{k}</option>' for k,v in STATES.items())
    kit_opts="".join(f'<option value="{i}">{html.escape(k[0])} — ${k[3]:,}</option>' for i,k in enumerate(KITS))+'<option value="custom">Custom</option>'
    data=json.dumps({"states":{v[0]:{"name":k,"c":v[1],"psh":v[2]} for k,v in STATES.items()},
        "laws":{c:{"cap":l["cap"],"status":law_status(c),"notice":l["notice"],"page":slug(CODE2NAME[c])+".html"} for c,l in LAWS.items()},
        "pending":PENDING,"kits":KITS})
    hero=f"""<header class="band sky"><div class="wrap">{nav()}
<div class="hero"><div class="txt">
 <p class="kicker">Balcony solar · savings and state laws</p>
 <h1>What a plug&#8209;in solar kit saves you</h1>
 <div class="save"><b class="num" id="save">$0</b><span>a year</span></div>
 <p id="savesub"></p>
</div>{SCENE}</div></div></header>"""
    form=f"""<section class="band"><div class="wrap calc">
<form onsubmit="return false" autocomplete="off">
 <fieldset><legend>Where you live</legend><div class="row">
  <label>State<select id="st">{state_opts}</select></label>
  <label>Electricity price (¢/kWh)<input id="c" type="number" step="0.01" min="0"></label>
  <label>Peak sun hours a day<input id="psh" type="number" step="0.01" min="0"></label>
 </div></fieldset>
 <fieldset><legend>Your kit</legend><div class="row">
  <label style="grid-column:1/-1">Kit<select id="kit">{kit_opts}</select></label>
  <label>Panel power (W)<input id="dc" type="number" min="0" value="800"></label>
  <label>Inverter limit (W)<input id="ac" type="number" min="0" value="800"></label>
  <label>System cost ($)<input id="cost" type="number" min="0" value="939"></label>
 </div></fieldset>
 <fieldset><legend>Placement and use</legend><div class="row">
  <label>Mounting<select id="mount">
    <option value="1">Tilted, facing south (best)</option>
    <option value="0.85">Tilted, facing east or west</option>
    <option value="0.72" selected>Balcony railing, facing south</option>
    <option value="0.55">Balcony railing, facing east or west</option>
    <option value="0.35">Facing north</option></select></label>
  <label>Shading<select id="shade"><option value="1">None</option><option value="0.85" selected>Some (trees, railings)</option><option value="0.65">Heavy</option></select></label>
  <label>Share of output you use<select id="self">
    <option value="0.6">Low daytime use (~60%)</option>
    <option value="0.8" selected>Typical: fridge, router, WFH (~80%)</option>
    <option value="0.95">High daytime use or battery (~95%)</option></select></label>
  <label>Yearly price rise (%)<input id="esc" type="number" step="0.5" min="0" value="3"></label>
 </div>
 <p class="hint">Plug-in systems usually earn nothing for power sent to the grid, so only electricity you use as it's made counts as savings. Prices: EIA, Jan–Sep 2026. Kit prices checked Dec 2026.</p></fieldset>
</form>
<aside class="out" aria-live="polite">
 <div class="kpis">
  <div class="kpi"><b class="num" id="kwh">0</b><span>kWh made a year</span></div>
  <div class="kpi"><b class="num" id="pay">–</b><span>payback</span></div>
  <div class="kpi"><b class="num" id="ten">$0</b><span>net after 10 years</span></div>
  <div class="kpi"><b class="num" id="co2">0</b><span>lb CO₂ avoided a year</span></div>
 </div>
 <div class="pay"><h3>Money in your pocket, years 1–15</h3><div class="bars" id="chart"></div><div class="yrs"><span>Year 1</span><span>Year 15</span></div></div>
 <div class="law" id="law"></div>
</aside></div></section>
<script>
{{
const D={data};
const $=i=>document.getElementById(i);const v=i=>Math.max(0,parseFloat($(i).value)||0);
const usd=x=>(x<0?"−$":"$")+Math.round(Math.abs(x)).toLocaleString("en-US");
function law(){{const c=$("st").value,s=D.states[c],L=D.laws[c],el=$("law");
 if(L){{el.className="law ok";el.innerHTML=`<strong>${{s.name}} allows plug-in solar</strong> up to ${{L.cap.toLocaleString()}} W — ${{L.status==="in effect"?"in effect now":L.status}}. ${{L.notice}} <a href="${{L.page}}">Read the ${{s.name}} rules</a>`;
   if(v("ac")>L.cap)el.innerHTML+=`<br><strong>Your inverter (${{v("ac")}} W) is above the ${{L.cap.toLocaleString()}} W limit.</strong>`;}}
 else if(D.pending[c]){{el.className="law pend";el.innerHTML=`<strong>${{s.name}}: not yet legal by statute.</strong> ${{D.pending[c]}} Until then, ask your utility before plugging in.`;}}
 else{{el.className="law no";el.innerHTML=`<strong>${{s.name}} has no plug-in solar law yet.</strong> Connecting a generator to your wiring normally needs a utility interconnection agreement — check with your utility first.`;}}}}
function scene(){{const n=Math.max(1,Math.min(4,Math.ceil(v("dc")/300)));for(let i=0;i<4;i++)$("pn"+i).classList.toggle("off",i>=n);
 const px=242+(n-1)*98+46;$("cable").setAttribute("d",`M${{px}} 334 C${{px}} 296 504 300 514 290`);
 $("sun").style.transform=`scale(${{(0.7+v("psh")/10).toFixed(2)}})`;}}
function calc(){{
 const dcEff=Math.min(v("dc"),v("ac")*1.3);
 const kwh=dcEff/1000*v("psh")*365*0.77*parseFloat($("mount").value)*parseFloat($("shade").value);
 const used=kwh*parseFloat($("self").value),price=v("c")/100,esc=v("esc")/100,cost=v("cost");
 const y1=used*price;let cum=-cost,pay=null,ten=0,bars=[];
 for(let y=1;y<=15;y++){{const s=y1*Math.pow(1+esc,y-1)*Math.pow(0.995,y-1);const prev=cum;cum+=s;if(pay===null&&cum>=0)pay=y-1+(-prev)/s;if(y===10)ten=cum;bars.push(cum);}}
 $("save").textContent=usd(y1);
 $("savesub").textContent=`${{D.states[$("st").value].name}} · ${{usd(y1/12)}} a month · ${{Math.round(used).toLocaleString()}} kWh used at ${{v("c").toFixed(1)}}¢`;
 $("kwh").textContent=Math.round(kwh).toLocaleString();$("pay").textContent=pay===null?"15+ yrs":pay.toFixed(1)+" yrs";
 $("ten").textContent=usd(ten);$("co2").textContent=Math.round(used*0.81).toLocaleString();
 const mx=Math.max(...bars.map(Math.abs),1);
 $("chart").innerHTML=bars.map((b,i)=>{{const h=Math.abs(b)/mx*50;return `<div title="Year ${{i+1}}: ${{usd(b)}}"><i class="${{b>=0?"pos":"neg"}}" style="${{b>=0?`bottom:50%;height:${{h}}%`:`top:50%;height:${{h}}%`}}"></i></div>`}}).join("");
 scene();law();
}}
function setState(){{const s=D.states[$("st").value];$("c").value=s.c;$("psh").value=s.psh;calc();}}
function setKit(){{const k=$("kit").value;if(k==="custom")return;const K=D.kits[+k];$("dc").value=K[1];$("ac").value=K[2];$("cost").value=K[3];calc();}}
$("st").addEventListener("change",setState);$("kit").addEventListener("change",setKit);
["c","psh","dc","ac","cost","mount","shade","self","esc"].forEach(i=>$(i).addEventListener("input",()=>{{if(["dc","ac","cost"].includes(i))$("kit").value="custom";calc()}}));
const q=new URLSearchParams(location.search);if(q.get("state")&&D.states[q.get("state")])$("st").value=q.get("state");
$("kit").value="2";setKit();setState();
}}
</script>"""
    return hero+form

FAQ=[
("What is plug-in (balcony) solar?","A small solar system — usually 1 to 4 panels and a microinverter, up to about 1,200 W — that plugs into a regular wall outlet. The power it makes is used by appliances in your home first, lowering your bill. It needs no roof work and suits renters."),
("How much can a plug-in solar panel save?","An 800 W kit on a south-facing balcony typically produces 500–900 kWh a year. At the US average price of about 18¢/kWh that is roughly $70–$130 a year; in California, Hawaii or New England, where power costs 27–47¢, savings can be two to three times higher."),
("Which states allow balcony solar?","As of December 2026, ten states have plug-in solar laws: Utah, Maine, Vermont, Colorado, Connecticut and Maryland (in effect), plus Virginia, New Hampshire, California (from January 1, 2027) and New Jersey (from March 1, 2027). New York's bill awaits the governor's signature."),
("Do I get paid for power sent to the grid?","Usually not. Plug-in systems are exempt from interconnection, which typically also means no net-metering credit. Size the system to your daytime use, or add a battery."),
("Is it safe to plug solar into an outlet?","Certified systems use microinverters with anti-islanding: they stop sending power within a fraction of a second when they lose grid power, so the plug is not live when unplugged. Use only kits certified to UL 1741 or UL 3700 and stay within your state's wattage cap."),
]
def faq_html(): return "<h2>Questions people ask</h2>"+"".join(f"<h3>{q}</h3><p>{a}</p>" for q,a in FAQ)
def faq_ld(): return '<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]})+'</script>'

CTA = """<section class="band cta"><p><strong>Shopping for a kit?</strong> Check it's certified to UL 1741 or UL 3700 and that its inverter output is within your state's limit.</p><a href="#" rel="sponsored nofollow">Compare plug-in solar kits</a></section>"""

LAWBAND = f"""<section class="band wallband"><div class="wrap">
<h2>Ten states say yes</h2>
<p>These states let you plug a small solar system into an outlet without an interconnection agreement. Bar length shows each state's size limit; Colorado allows the most, 1,920 W.</p>
{states_grid()}
<p class="pending" style="margin-top:22px"><strong>Next up, New York:</strong> {html.escape(PENDING["NY"])}</p>
</div></section>"""

index = head("Plug-In Solar Calculator: Balcony Solar Savings & State Laws (2026)",
  "Estimate savings and payback for plug-in balcony solar in your state, using EIA electricity prices and local sun hours. Plus which US states allow it and their rules.", "",
  '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebApplication","name":"Plug-In Solar Calculator","applicationCategory":"UtilitiesApplication","operatingSystem":"Any","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}</script>'+faq_ld()) + calculator() + LAWBAND + CTA + f"""
<main class="band"><div class="wrap"><article>
<h2>How the numbers work</h2>
<p><strong>Production</strong> = panel watts × peak sun hours × 365 × 0.77 (real-world losses, from NREL PVWatts) × a mounting factor × a shading factor. Panels hung vertically on a railing make roughly 25–30% less than tilted ones. Panels much larger than the inverter's limit get clipped.</p>
<p><strong>Savings</strong> = electricity you use as it's made × your state's average residential price (EIA, January–September 2026). Exported power earns nothing here. Savings rise with your price assumption; panels lose about 0.5% a year.</p>
<p><strong>CO₂</strong> uses the US average grid rate of about 0.81 lb per kWh.</p>
{faq_html()}
</article></div></main>{footer()}</body></html>"""
open(os.path.join(HERE,"index.html"),"w").write(index)

for code,l in LAWS.items():
    name=CODE2NAME[code]; c,psh=STATES[name][1],STATES[name][2]; st=law_status(code)
    kwh=800*psh*365*0.77*0.72*0.85/1000; save=kwh*0.8*c/100
    reqs="".join(f"<li>{html.escape(r)}</li>" for r in l["reqs"])
    status='in effect' if st=='in effect' else st
    page = head(f"Balcony Solar in {name}: Rules, Limits & Savings (2026)",
      f"Is plug-in balcony solar legal in {name}? {l['cap']:,} W limit, {status}. Rules, utility notice and estimated savings at {c:.1f}¢/kWh.", slug(name)+".html") + f"""
<header class="band sky"><div class="wrap">{nav()}
<p class="crumb"><a href="./">All states</a> › {name}</p>
<h1>Balcony solar in {name}</h1>
<div class="save" style="padding-bottom:clamp(28px,4vw,56px)"><b class="num">{l['cap']:,} W</b><span>allowed · {status}</span></div>
</div></header>
<main class="band"><div class="wrap"><article>
<div class="law ok" style="margin-top:0"><strong>Utility notice:</strong> {html.escape(l['notice'])}</div>
<div class="facts">
 <div><b class="num">{c:.1f}¢</b><span>average price per kWh (EIA, Jan–Sep 2026)</span></div>
 <div><b class="num">{psh}</b><span>peak sun hours a day</span></div>
 <div><b class="num">${save:,.0f}</b><span>a year from a typical 800 W balcony kit</span></div>
</div>
<h2>The rules</h2><ul class="req">{reqs}</ul>
<div class="scroll"><table><tbody><tr><th>Law</th><td>{html.escape(l['bill'])}</td></tr><tr><th>Signed</th><td>{l['signed']}</td></tr><tr><th>Effective</th><td>{html.escape(l['effective'])}</td></tr><tr><th>Maximum size</th><td>{l['cap']:,} W</td></tr><tr><th>Source</th><td><a href="{l['src']}" rel="nofollow">Official text</a></td></tr></tbody></table></div>
<h2>What it could save</h2>
<p>A typical 800 W kit on a south-facing railing with some shade would make about <strong>{kwh:,.0f} kWh</strong> a year in {name} and save roughly <strong>${save:,.0f} a year</strong> if you use 80% of it.</p>
<p><a href="./?state={code}"><strong>Run the calculator for your own setup in {name}</strong></a></p>
<h2>Other states</h2>{laws_table()}
</article></div></main>{CTA}{footer()}</body></html>"""
    open(os.path.join(HERE,slug(name)+".html"),"w").write(page)
print("built", len(LAWS), "state pages")
