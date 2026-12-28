"""Generate a reproducible, static catalog dashboard from the processed CSV.

Run: python -m src.build_dashboard
Optional social preview: python -m src.build_dashboard --preview (requires matplotlib).
No database credentials or external services are used.
"""
import argparse
import csv
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGION_LEVEL = {
    "Worldwide": "Global scope",
    "North America": "Continental", "Europe": "Continental",
    "United States (California)": "State", "United States (New Hampshire)": "State",
}


def load():
    with (ROOT / "data/processed/pepsico_products_clean.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def counts(rows, column):
    total = Counter(r[column] for r in rows)
    discontinued = Counter(r[column] for r in rows if r["status"] == "Discontinued")
    return [(label, n, discontinued[label]) for label, n in sorted(total.items(), key=lambda x: (-x[1], x[0]))]


def table(items, region=False):
    header = "<th>Scope</th>" if region else ""
    body = []
    for name, n, d in items:
        scope = f"<td>{REGION_LEVEL.get(name, 'Country')}</td>" if region else ""
        body.append(f"<tr><th scope='row'>{escape(name)}</th>{scope}<td>{n}</td><td>{n-d}</td><td>{d}</td><td>{d/n:.1%}</td></tr>")
    return ("<div class='table-wrap'><table><thead><tr><th>Label</th>" + header +
            "<th>Records</th><th>Active</th><th>Discontinued</th><th>Disc. share</th></tr></thead><tbody>" +
            "".join(body) + "</tbody></table></div>")


def html(rows):
    n = len(rows)
    categories = counts(rows, "category")
    regions = counts(rows, "region_served")
    d = sum(r["status"] == "Discontinued" for r in rows)
    unique = len({r["product_name"].lower() for r in rows})
    kpis = [("Validated records", n), ("Distinct product names", unique), ("Active records", n-d),
            ("Discontinued records", d), ("Normalized categories", len(categories)), ("Reported region labels", len(regions))]
    cards = "".join(f"<div><strong>{value}</strong><span>{label}</span></div>" for label, value in kpis)
    bars = "".join(f"<div class='bar'><span>{escape(label)}</span><progress max='{n}' value='{total}' aria-label='{escape(label)}: {total} of {n} records'></progress><b>{total}</b></div>" for label,total,_ in categories[:8])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'">
<title>Product catalog dashboard | Cameron Miller</title><meta name="description" content="Normalized historical catalog analysis, including categories and regional scope.">
<link rel="stylesheet" href="dashboard.css"></head>
<body><header><a href="https://ceva1738.github.io/">← Cameron Miller / Portfolio</a><a href="https://github.com/Ceva1738/pepsico-product-intelligence">Source code ↗</a></header>
<main><section class="hero"><p class="eyebrow">PEPSICO PRODUCT INTELLIGENCE</p><h1>Historical catalog dashboard</h1><p>Normalized product categories · Independent analysis · Launch years 1863–2021</p><p class="muted">Record counts and historical status, not sales or present-day performance.</p></section>
<section class="kpis" aria-label="Catalog totals">{cards}</section>
<section class="grid"><article><h2>Largest categories</h2><p class="muted">Top eight of {len(categories)} normalized categories · count of catalog records</p>{bars}</article>
<article class="insight"><p class="eyebrow">INVESTIGATION PRIORITY</p><h2>Sports Drink</h2><div class="large">7/11 <small>63.6%</small></div><p>Records marked discontinued, all reported in North America. That is a small historical cohort: one record changes this share by 9.1 percentage points.</p><h3>What to investigate</h3><p>Compare launch cohorts and time on market for Gatorade variants; check if discontinued items were replaced, relaunched, or concentrated in a channel or region.</p><h3>Data needed</h3><p>Discontinuation dates, stable product IDs, time-series unit sales and margins, distribution, promotions, product changes and comparable active variants. No causal or commercial performance claim is supported by this snapshot.</p></article></section>
<section><h2>Category breakdown</h2><p>Mapped Juices and Fruit Juices to Fruit Juice; Bottled Water to Water. Original labels remain in raw data. Flavored Water, Sparkling Water and Sparkling Juice remain separate.</p>{table(categories)}</section>
<section><h2>Reported geographic scope</h2><p>These 15 literal labels mix global, continental, country and state scopes. North America overlaps Canada, Mexico and US states; Europe overlaps several country labels; Worldwide can overlap all. Rows are grouped by their recorded label, not unique or mutually exclusive markets.</p>{table(regions, True)}</section>
<footer><p>Source: <a href="https://www.kaggle.com/datasets/mauryansshivam/pepsico-products-details-180-products">historical public Kaggle catalog</a> · {n} normalized records, {d/n:.2%} marked discontinued. No internal or official PepsiCo data. This browser report is generated from the cleaned CSV; the separately exported Power BI report predates category normalization.</p></footer></main></body></html>"""


CSS = """*{box-sizing:border-box}body{margin:0;background:#f8f5ef;color:#172b30;font:16px/1.55 system-ui,sans-serif}header{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;padding:1rem max(1.25rem,calc((100% - 1100px)/2));background:#14272b;color:white}a{color:inherit;text-underline-offset:3px}main{max-width:1100px;margin:auto;padding:2rem 1.25rem}h1,h2,h3,p{margin:0 0 .7rem}h1{font-size:clamp(2rem,5vw,3.4rem);line-height:1.1;letter-spacing:-.045em}h2{font-size:1.45rem;line-height:1.2}h3{font-size:1rem;margin-top:1rem}.eyebrow{font-size:.77rem;letter-spacing:.14em;font-weight:800;color:#a34f2f}.muted,footer{color:#52676a}.hero{padding:1rem 0 1.5rem}.kpis{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.8rem}.kpis div,article{border:1px solid #d7ded9;background:white;padding:1.2rem;border-radius:12px}.kpis strong{display:block;font-size:2.2rem;line-height:1.2;letter-spacing:-.05em}.kpis span{font-size:.86rem;color:#52676a}.grid{display:grid;grid-template-columns:1fr 1fr;gap:1rem}.bar{display:grid;grid-template-columns:7.3rem minmax(0,1fr) 2rem;align-items:center;gap:.5rem;margin:1rem 0;font-size:.85rem}progress{width:100%;height:1rem;accent-color:#286851}.bar b{text-align:right}.insight{background:#14272b;color:white}.insight .eyebrow{color:#f5be93}.large{font-size:3.3rem;font-weight:800;color:#f5be93;line-height:1.2}.large small{font-size:1.6rem}section{margin-bottom:1.8rem}.table-wrap{overflow-x:auto;border:1px solid #d7ded9;border-radius:10px;margin-top:1rem;background:white}table{width:100%;border-collapse:collapse;font-size:.9rem;white-space:nowrap}th,td{text-align:right;padding:.65rem .8rem;border-bottom:1px solid #e5e9e6}th:first-child{text-align:left}thead{background:#e6eeea}tbody th{font-weight:600}footer{font-size:.85rem;border-top:1px solid #d7ded9;padding-top:1rem}@media(max-width:650px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.grid{grid-template-columns:1fr}main{padding:1.2rem}.kpis div{padding:.9rem}}"""


def preview(rows, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n=len(rows); cats=counts(rows,"category"); d=sum(r["status"]=="Discontinued" for r in rows)
    plt.rcParams.update({"font.family":"DejaVu Sans","text.color":"#f8f5ef","axes.labelcolor":"#f8f5ef"})
    fig=plt.figure(figsize=(12,6.3),dpi=100,facecolor="#14272b")
    fig.text(.055,.91,"CAMERON MILLER  /  PRODUCT INTELLIGENCE",color="#f5be93",fontsize=12,weight="bold")
    fig.text(.055,.825,"Historical catalog dashboard",fontsize=30,weight="bold")
    fig.text(.055,.775,"Normalized categories · Independent portfolio project",fontsize=13,color="#c9dbd3")
    for x,val,label in [(.055,n,"Validated records"),(.29,len(cats),"Categories"),(.50,n-d,"Active records"),(.74,d,"Discontinued")]:
        fig.text(x,.655,str(val),fontsize=33,weight="bold")
        fig.text(x,.605,label,fontsize=12,color="#c9dbd3")
    ax=fig.add_axes([.22,.18,.42,.35],facecolor="#14272b")
    top=cats[:5][::-1]
    ax.barh([i[0] for i in top],[i[1] for i in top],color="#82c8a3",height=.63)
    for i,(_,total,_) in enumerate(top): ax.text(total+2,i,str(total),va="center",fontsize=12,color="#f8f5ef")
    ax.set_xlim(0,105);ax.set_xticks([]);ax.tick_params(axis="y",colors="#f8f5ef",length=0,labelsize=11)
    for spine in ax.spines.values(): spine.set_visible(False)
    fig.text(.055,.55,"TOP CATEGORIES BY RECORD COUNT",fontsize=10,weight="bold",color="#f5be93")
    fig.text(.69,.51,"SPORTS DRINK",fontsize=11,weight="bold",color="#f5be93")
    fig.text(.69,.42,"7 of 11",fontsize=28,weight="bold")
    fig.text(.69,.345,"marked discontinued",fontsize=12)
    fig.text(.69,.275,"Small historical cohort;\nno causal or sales claim.",fontsize=12,color="#c9dbd3",linespacing=1.4)
    fig.text(.055,.075,"Source: public historical Kaggle dataset  •  Reported catalog status, not market share",fontsize=10,color="#c9dbd3")
    fig.savefig(output,dpi=100,facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--preview",action="store_true")
    args=parser.parse_args()
    rows=load()
    output=ROOT/"dashboards"
    output.mkdir(exist_ok=True)
    (output/"catalog-dashboard.html").write_text(html(rows),encoding="utf-8")
    (output/"dashboard.css").write_text(CSS,encoding="utf-8")
    if args.preview: preview(rows, output/"catalog-dashboard.png")


if __name__ == "__main__":
    main()
