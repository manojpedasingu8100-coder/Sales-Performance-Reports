"""Local Python alternative to Power BI: build a one-page interactive HTML report."""
import json
from data import read, clean

PAGE = """<!doctype html><meta charset="utf-8"><title>Retail Sales Report</title>
<style>
body{font-family:system-ui,sans-serif;max-width:900px;margin:auto;padding:16px;color:#1d2430;background:#fff}
.k{display:inline-block;border:1px solid #ccd;border-radius:8px;padding:10px 18px;margin:8px 8px 0 0}
.k b{display:block;font-size:1.4em}.row{display:flex;gap:8px;align-items:center;margin:4px 0}
.row span{width:110px}.bar{background:#4655c4;height:16px}select{margin-right:12px;padding:4px}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #ddd;padding:4px;text-align:left}
</style>
<h1>Retail Sales Report</h1>
<p>Local Python alternative to Power BI. Synthetic data, observed values only (no forecasts).</p>
<label>Region <select id="region"></select></label><label>Product <select id="product"></select></label>
<div id="kpi"></div>
<h2>Revenue by product (INR)</h2><div id="byProduct"></div>
<h2>Revenue by region (INR)</h2><div id="byRegion"></div>
<h2>Revenue by month (INR)</h2><div id="byMonth"></div>
<h2>Sales rows</h2><table id="rows"></table>
<script>
const DATA=__DATA__, $=id=>document.getElementById(id), fmt=n=>Math.round(n).toLocaleString('en-IN');
for(const k of ['region','product']){
  $(k).innerHTML=['All',...new Set(DATA.map(r=>r[k]).sort())].map(v=>`<option>${v}</option>`).join('');
  $(k).onchange=draw;
}
function bars(id,d,key){
  const t={};d.forEach(r=>{const g=key(r);t[g]=(t[g]||0)+r.revenue});
  const max=Math.max(...Object.values(t),1);
  $(id).innerHTML=Object.keys(t).sort().map(g=>`<div class="row"><span>${g}</span><div class="bar" style="width:${t[g]/max*60}%"></div>${fmt(t[g])}</div>`).join('')||'No data';
}
function draw(){
  const d=DATA.filter(r=>['region','product'].every(k=>$(k).value==='All'||r[k]===$(k).value));
  const rev=d.reduce((s,r)=>s+r.revenue,0), units=d.reduce((s,r)=>s+r.quantity,0);
  $('kpi').innerHTML=[['Revenue (INR)',fmt(rev)],['Units',units],['Sales',d.length]].map(([a,b])=>`<div class="k">${a}<b>${b}</b></div>`).join('');
  bars('byProduct',d,r=>r.product);bars('byRegion',d,r=>r.region);bars('byMonth',d,r=>r.date.slice(0,7));
  const c=['date','product','region','unit_price','quantity','revenue'];
  $('rows').innerHTML='<tr>'+c.map(x=>`<th>${x}</th>`).join('')+'</tr>'+d.map(r=>'<tr>'+c.map(x=>`<td>${r[x]}</td>`).join('')+'</tr>').join('');
}
draw();
</script>"""

def main():
    rows = clean(read("Sales.csv"), read("Products.csv"))
    with open("Retail_Report.html", "w", encoding="utf-8") as f:
        f.write(PAGE.replace("__DATA__", json.dumps(rows).replace("<", "\\u003c")))
    print(f"Retail_Report.html built from {len(rows)} rows, total revenue {sum(r['revenue'] for r in rows):.2f}")

if __name__ == "__main__":
    main()
