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

CSS = """:root{--bg:#fbfaf6;--card:#fff;--ink:#1b1d21;--muted:#5b616b;--line:#e4e2da;--acc:#b45309;--acc2:#fef3c7;--ok:#166534;--okbg:#dcfce7;--no:#6b7280;--nobg:#f3f4f6;--pend:#1e40af;--pendbg:#dbeafe}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink)}
header,main,footer{max-width:1080px;margin:0 auto;padding:0 20px}header{padding-top:28px}
.top{font-size:.9rem;color:var(--muted)}.top a{color:var(--muted)}
h1{font-size:clamp(1.6rem,3.2vw,2.3rem);line-height:1.2;margin:6px 0}.lede{color:var(--muted);margin:0 0 24px;max-width:740px}
.grid{display:grid;grid-template-columns:1.2fr 1fr;gap:20px;align-items:start}@media(max-width:860px){.grid{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px}
legend{font-weight:650;margin-bottom:10px;font-size:.85rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}fieldset{border:0;padding:0;margin:0 0 18px}
.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px}
label{display:block;font-size:.88rem;color:var(--muted)}
input,select{width:100%;margin-top:4px;padding:9px 10px;border:1px solid var(--line);border-radius:8px;font:inherit;color:var(--ink);background:#fff}
input:focus,select:focus{outline:2px solid var(--acc);border-color:var(--acc)}
.result{position:sticky;top:16px}.big{font-size:2.4rem;font-weight:750;color:var(--acc);line-height:1.1}.sub{color:var(--muted);font-size:.9rem}
.kpis{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:14px}.kpi{background:var(--bg);border-radius:10px;padding:10px 12px}.kpi b{display:block;font-size:1.25rem}.kpi span{font-size:.8rem;color:var(--muted)}
.law{border-radius:10px;padding:12px 14px;margin-top:16px;font-size:.92rem}.law.ok{background:var(--okbg);color:var(--ok)}.law.no{background:var(--nobg);color:#374151}.law.pend{background:var(--pendbg);color:var(--pend)}
.law a{color:inherit}
table{width:100%;border-collapse:collapse;font-size:.92rem}th,td{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:.8rem;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
.tag{display:inline-block;border-radius:999px;padding:1px 9px;font-size:.78rem;font-weight:600;white-space:nowrap}.tag.ok{background:var(--okbg);color:var(--ok)}.tag.soon{background:var(--acc2);color:var(--acc)}
article{max-width:780px;margin:40px auto 0}article h2{font-size:1.4rem;margin-top:36px}article h3{font-size:1.05rem;margin-bottom:4px}
.aff{border:1px dashed var(--line);border-radius:10px;padding:14px;margin-top:16px;font-size:.92rem}
.chart{display:flex;align-items:flex-end;gap:3px;height:90px;margin-top:14px}.chart div{flex:1;background:#fcd34d;border-radius:3px 3px 0 0;position:relative}.chart div.pay{background:#16a34a}
footer{color:var(--muted);font-size:.85rem;padding:40px 20px;border-top:1px solid var(--line);margin-top:48px}footer a{color:var(--muted)}
"""

def law_status(code):
    l = LAWS.get(code)
    if not l: return None
    return "in effect" if l["effective"].split(" (")[0] in ("May 7, 2025","July 29, 2026","August 12, 2026","October 1, 2026","July 1, 2026") or l["effective"].startswith("2026") else "from " + l["effective"].split(" (")[0]

def footer():
    return f"""<footer><p>Estimates only. Production uses state-average sun hours; your site, shading and equipment will differ. Law summaries are not legal advice — check the linked bill text and your utility. Data updated {UPDATED}.</p>
<p><a href="./">Calculator</a> · <a href="about.html">About</a> · <a href="privacy.html">Privacy</a></p><p>© 2026 Plug-In Solar Calculator</p></footer><script src="ads.js" defer></script>"""

def head(title, desc, path, extra=""):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="claude:search" content="A plug-in balcony solar calculator for US states. Pick a state and kit to see yearly production, savings, payback and whether a state law allows it, with a table of state laws. Amber form beside a savings card with a payback bar chart."><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{SITE}/{path}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:type" content="website">
<style>{CSS}</style>{extra}</head><body>"""

def laws_table():
    rows=""
    for code,l in sorted(LAWS.items(), key=lambda kv: CODE2NAME[kv[0]]):
        name=CODE2NAME[code]; st=law_status(code)
        tag=f'<span class="tag ok">In effect</span>' if st=="in effect" else f'<span class="tag soon">{html.escape(st.capitalize())}</span>'
        rows+=f'<tr><td><a href="{slug(name)}.html">{name}</a></td><td>{l["cap"]:,} W</td><td>{tag}</td><td>{html.escape(l["notice"])}</td></tr>'
    return f'<table><thead><tr><th>State</th><th>Max size</th><th>Status</th><th>Utility notice</th></tr></thead><tbody>{rows}</tbody></table>'

def calculator(default_state="California"):
    state_opts="".join(f'<option value="{v[0]}"{" selected" if k==default_state else ""}>{k}</option>' for k,v in STATES.items())
    kit_opts="".join(f'<option value="{i}">{html.escape(k[0])} — ${k[3]:,}</option>' for i,k in enumerate(KITS))+'<option value="custom">Custom</option>'
    data=json.dumps({"states":{v[0]:{"name":k,"c":v[1],"psh":v[2]} for k,v in STATES.items()},
        "laws":{c:{"cap":l["cap"],"eff":l["effective"],"status":law_status(c),"notice":l["notice"],"page":slug(CODE2NAME[c])+".html"} for c,l in LAWS.items()},
        "pending":PENDING,"kits":KITS})
    return f"""<div class="grid">
<form class="card" onsubmit="return false" autocomplete="off">
 <fieldset><legend>Where you live</legend><div class="row">
  <label>State<select id="st">{state_opts}</select></label>
  <label>Electricity price (¢/kWh)<input id="c" type="number" step="0.01" min="0"></label>
  <label>Peak sun hours / day<input id="psh" type="number" step="0.01" min="0"></label>
 </div></fieldset>
 <fieldset><legend>Your system</legend><div class="row">
  <label>Kit<select id="kit">{kit_opts}</select></label>
  <label>Panel power (W)<input id="dc" type="number" min="0" value="800"></label>
  <label>Inverter output limit (W)<input id="ac" type="number" min="0" value="800"></label>
  <label>System cost ($)<input id="cost" type="number" min="0" value="939"></label>
 </div></fieldset>
 <fieldset><legend>Placement</legend><div class="row">
  <label>Mounting
   <select id="mount">
    <option value="1">Tilted, facing south (best)</option>
    <option value="0.85">Tilted, facing east or west</option>
    <option value="0.72" selected>Balcony railing, facing south (vertical)</option>
    <option value="0.55">Balcony railing, facing east or west</option>
    <option value="0.35">Facing north</option>
   </select></label>
  <label>Shading
   <select id="shade"><option value="1">None</option><option value="0.85" selected>Some (trees, railings)</option><option value="0.65">Heavy</option></select></label>
  <label>Share of output you use
   <select id="self">
    <option value="0.6">Low daytime use (~60%)</option>
    <option value="0.8" selected>Typical: fridge, router, WFH (~80%)</option>
    <option value="0.95">High daytime use or battery (~95%)</option>
   </select></label>
  <label>Yearly price rise (%)<input id="esc" type="number" step="0.5" min="0" value="3"></label>
 </div>
 <p class="sub">Plug-in systems usually get no credit for power sent back to the grid, so only the electricity you use at the time counts as savings.</p>
 </fieldset>
</form>
<aside class="card result" aria-live="polite">
 <div class="sub">Estimated first-year savings</div>
 <div class="big" id="save">$0</div>
 <div class="sub" id="savesub"></div>
 <div class="kpis">
  <div class="kpi"><b id="kwh">0</b><span>kWh produced per year</span></div>
  <div class="kpi"><b id="pay">–</b><span>payback</span></div>
  <div class="kpi"><b id="ten">$0</b><span>net savings over 10 years</span></div>
  <div class="kpi"><b id="co2">0</b><span>lb CO₂ avoided per year</span></div>
 </div>
 <div class="chart" id="chart" title="Cumulative savings minus cost, years 1–15"></div>
 <div class="sub" style="font-size:.78rem">Cumulative net savings, years 1–15 (green = paid back)</div>
 <div class="law" id="law"></div>
</aside>
</div>
<script>
const D={data};
const $=i=>document.getElementById(i);const v=i=>Math.max(0,parseFloat($(i).value)||0);
const usd=x=>(x<0?"−$":"$")+Math.round(Math.abs(x)).toLocaleString("en-US");
function setState(){{const s=D.states[$("st").value];$("c").value=s.c;$("psh").value=s.psh;law();calc();}}
function setKit(){{const k=$("kit").value;if(k==="custom")return;const K=D.kits[+k];$("dc").value=K[1];$("ac").value=K[2];$("cost").value=K[3];calc();}}
function law(){{const c=$("st").value,s=D.states[c],L=D.laws[c],el=$("law");
 if(L){{el.className="law ok";el.innerHTML=`<strong>${{s.name}} allows plug-in solar</strong> up to ${{L.cap.toLocaleString()}} W — ${{L.status==="in effect"?"in effect now":L.status}}. ${{L.notice}} <a href="${{L.page}}">Read the ${{s.name}} rules →</a>`;
   if(v("ac")>L.cap)el.innerHTML+=`<br><strong>Your inverter (${{v("ac")}} W) is above the ${{L.cap}} W limit.</strong>`;}}
 else if(D.pending[c]){{el.className="law pend";el.innerHTML=`<strong>${{s.name}}: not yet legal by statute.</strong> ${{D.pending[c]}} Until then, ask your utility before plugging in.`;}}
 else{{el.className="law no";el.innerHTML=`<strong>${{s.name}} has no plug-in solar law yet.</strong> Connecting any generator to your wiring normally requires a utility interconnection agreement — check with your utility first.`;}}}}
function calc(){{
 const dcEff=Math.min(v("dc"),v("ac")*1.3);
 const kwh=dcEff/1000*v("psh")*365*0.77*parseFloat($("mount").value)*parseFloat($("shade").value);
 const used=kwh*parseFloat($("self").value), price=v("c")/100, esc=v("esc")/100, cost=v("cost");
 const y1=used*price;let cum=-cost,pay=null,ten=0,bars=[];
 for(let y=1;y<=15;y++){{const s=y1*Math.pow(1+esc,y-1)*Math.pow(0.995,y-1);const prev=cum;cum+=s;if(pay===null&&cum>=0)pay=y-1+(-prev)/s;if(y===10)ten=cum;bars.push(cum);}}
 $("save").textContent=usd(y1);$("savesub").textContent=`${{usd(y1/12)}} per month · ${{Math.round(used).toLocaleString()}} kWh used at ${{v("c").toFixed(1)}}¢`;
 $("kwh").textContent=Math.round(kwh).toLocaleString();$("pay").textContent=pay===null?"15+ yrs":pay.toFixed(1)+" yrs";
 $("ten").textContent=usd(ten);$("co2").textContent=Math.round(used*0.81).toLocaleString();
 const mx=Math.max(...bars.map(Math.abs),1);
 $("chart").innerHTML=bars.map((b,i)=>`<div class="${{b>=0?"pay":""}}" style="height:${{Math.abs(b)/mx*100}}%;opacity:${{b>=0?1:.55}}" title="Year ${{i+1}}: ${{usd(b)}}"></div>`).join("");
 law();
}}
$("st").addEventListener("change",setState);$("kit").addEventListener("change",setKit);
["c","psh","dc","ac","cost","mount","shade","self","esc"].forEach(i=>$(i).addEventListener("input",()=>{{if(["dc","ac","cost"].includes(i))$("kit").value="custom";calc()}}));
const q=new URLSearchParams(location.search);if(q.get("state")&&D.states[q.get("state")])$("st").value=q.get("state");
$("kit").value="2";setKit();setState();
</script>"""

FAQ=[
("What is plug-in (balcony) solar?","A small solar system — usually 1 to 4 panels and a microinverter, up to about 1,200 W — that plugs into a regular wall outlet. The power it makes is used by appliances in your home first, lowering your bill. It needs no roof work and suits renters."),
("How much can a plug-in solar panel save?","An 800 W kit on a south-facing balcony typically produces 500–900 kWh a year. At the US average price of about 18¢/kWh that is roughly $70–$130 a year; in California, Hawaii or New England, where power costs 27–47¢, savings can be two to three times higher."),
("Which states allow balcony solar?","As of December 2026, ten states have plug-in solar laws: Utah, Maine, Vermont, Colorado, Connecticut and Maryland (in effect), plus Virginia, New Hampshire, California (from January 1, 2027) and New Jersey (from March 1, 2027). New York's bill awaits the governor's signature."),
("Do I get paid for power sent to the grid?","Usually not. Plug-in systems are exempt from interconnection, which typically also means no net-metering credit. Size the system to your daytime use, or add a battery."),
("Is it safe to plug solar into an outlet?","Certified systems use microinverters with anti-islanding: they stop sending power within a fraction of a second when they lose grid power, so the plug is not live when unplugged. Use only kits certified to UL 1741 or UL 3700 and stay within your state's wattage cap."),
]

def faq_html():
    return "<h2>Frequently asked questions</h2>"+"".join(f"<h3>{q}</h3><p>{a}</p>" for q,a in FAQ)
def faq_ld():
    return '<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]})+'</script>'

AFF = """<div class="aff"><strong>Shopping for a kit?</strong> Check that it is certified to UL 1741 or UL 3700 and that its inverter output is within your state's limit. <a href="#" rel="sponsored nofollow">Compare current plug-in solar kit prices →</a></div>"""

index = head("Plug-In Solar Calculator: Balcony Solar Savings & State Laws (2026)",
  "Estimate savings and payback for plug-in balcony solar in your state, using EIA electricity prices and local sun hours. Plus which US states allow it and their rules.", "",
  '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebApplication","name":"Plug-In Solar Calculator","applicationCategory":"UtilitiesApplication","operatingSystem":"Any","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}}</script>'+faq_ld()) + f"""
<header><h1>Plug-In Solar Calculator</h1>
<p class="lede">See what a balcony or plug-in solar kit would save in your state — using your state's electricity price and sun hours — and whether it is legal where you live. Updated {UPDATED}.</p></header>
<main>{calculator()}
<article>{AFF}
<h2>Which states allow plug-in solar? (December 2026)</h2>
<p>Ten states have passed laws that let you plug a small solar system into an outlet without an interconnection agreement. New York's SUNNY Act is awaiting the governor's signature.</p>
{laws_table()}
<h2>How this calculator works</h2>
<p><strong>Production</strong> = panel watts × peak sun hours × 365 × 0.77 (real-world losses, from NREL PVWatts) × a mounting factor × a shading factor. Panels mounted vertically on a railing produce roughly 25–30% less than tilted ones. If the panels are much larger than the inverter's output limit, the extra is clipped.</p>
<p><strong>Savings</strong> = the electricity you use as it is produced × your state's average residential price (EIA, January–September 2026). Exported power is assumed to earn nothing. Savings grow with your price-rise assumption and panels lose about 0.5% output a year.</p>
<p><strong>CO₂</strong> uses the US average grid emissions rate of about 0.81 lb per kWh.</p>
{faq_html()}
</article></main>{footer()}</body></html>"""
open(os.path.join(HERE,"index.html"),"w").write(index)

# state pages
for code,l in LAWS.items():
    name=CODE2NAME[code]; c,psh=STATES[name][1],STATES[name][2]; st=law_status(code)
    kwh=800*psh*365*0.77*0.72*0.85/1000; save=kwh*0.8*c/100
    reqs="".join(f"<li>{html.escape(r)}</li>" for r in l["reqs"])
    page = head(f"Balcony Solar in {name}: Rules, Limits & Savings (2026)",
      f"Is plug-in balcony solar legal in {name}? {l['cap']:,} W limit, {('in effect' if st=='in effect' else st)}. Rules, utility notice and estimated savings at {c:.1f}¢/kWh.", slug(name)+".html") + f"""
<header><p class="top"><a href="./">Plug-In Solar Calculator</a> › {name}</p><h1>Plug-in (balcony) solar in {name}</h1>
<p class="lede">{name} allows plug-in solar up to <strong>{l['cap']:,} W</strong> under {html.escape(l['bill'])}. Status: <strong>{'in effect' if st=='in effect' else st}</strong>. Updated {UPDATED}.</p></header>
<main><article style="margin-top:0">
<div class="law ok"><strong>Utility notice:</strong> {html.escape(l['notice'])}</div>
<h2>The rules</h2><ul>{reqs}</ul>
<table><tbody><tr><th>Law</th><td>{html.escape(l['bill'])}</td></tr><tr><th>Signed</th><td>{l['signed']}</td></tr><tr><th>Effective</th><td>{html.escape(l['effective'])}</td></tr><tr><th>Maximum size</th><td>{l['cap']:,} W</td></tr><tr><th>Source</th><td><a href="{l['src']}" rel="nofollow">Official text</a></td></tr></tbody></table>
<h2>What it could save in {name}</h2>
<p>{name}'s average residential electricity price is <strong>{c:.2f}¢/kWh</strong> (EIA, January–September 2026) and it gets about <strong>{psh} peak sun hours</strong> a day. A typical 800 W kit on a south-facing balcony railing with some shading would produce about <strong>{kwh:,.0f} kWh</strong> a year and save roughly <strong>${save:,.0f} a year</strong> if you use 80% of it.</p>
<p><a href="./?state={code}"><strong>Run the calculator for your setup in {name} →</strong></a></p>
{AFF}
<h2>Other states</h2>{laws_table()}
</article></main>{footer()}</body></html>"""
    open(os.path.join(HERE,slug(name)+".html"),"w").write(page)
print("built", len(LAWS), "state pages")
