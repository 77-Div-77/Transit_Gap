"""Render the three comparisons from the exported statistics."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

out=Path("results/figures")
out.mkdir(exist_ok=True,parents=True)
ink,teal,red,grey="#132c40","#006e69","#b63746","#74678f"
plt.rcParams.update({"text.color":ink,"axes.labelcolor":ink,"ytick.color":ink,"xtick.color":ink,
                     "font.size":11,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.spines.bottom":False,"axes.spines.left":False,"pdf.fonttype":42})
def read(name):
    with open("results/tables/"+name+"_statistics.csv") as f:
        return list(csv.DictReader(f))
def start(title,sub):
    fig=plt.figure(figsize=(11.69,8.27))
    fig.text(.045,.91,title,fontsize=23,weight="bold")
    fig.text(.045,.855,sub,fontsize=12)
    return fig
def save(name,note):
    fig.text(.045,.095,note,fontsize=10)
    fig.text(.045,.04,"TransitGap Bengaluru    /    9 Dec 2026    /    GBA wards, WorldPop 2025, VTransit GTFS, © OpenStreetMap contributors",fontsize=9)
    for ext in ("png","pdf"):
        fig.savefig(out/(name+"."+ext),dpi=300)
    plt.close(fig)
def split(ax,rows):
    for i,r in enumerate(rows):
        left=0
        for field,c in zip(("combined_pct","underserved_pct","combined_unknown_pct"),(teal,red,grey)):
            n=float(r[field])
            ax.barh(i,n,left=left,color=c,height=.65)
            ax.text(left+n/2,i,f"{n:.1f}%",color="white",ha="center",va="center",fontsize=10,weight="bold")
            left+=n
    ax.set_xlim(0,100)
    ax.set_xticks([])
    ax.invert_yaxis()
    ax.tick_params(length=0,pad=10)
def key(y):
    for x,t,c in zip((.15,.38,.62),("Metro access","Confirmed gap","Unresolved"),(teal,red,grey)):
        fig.text(x,y,"■  "+t,color=c,weight="bold")
rows=sorted(read("corporation"),key=lambda r:-float(r["combined_pct"]))
fig=start("Metro access across five corporations","Each bar represents all measured residents in one corporation. The last columns show index completeness.")
key(.77)
ax=fig.add_axes([.15,.20,.61,.51])
split(ax,rows)
ax.set_yticks(range(len(rows)),[r["corporation"] for r in rows])
for x,field,label,fmt in [(107,"weighted_A","Mean A",".3f"),(123,"scored_pct","Scored",".1f")]:
    ax.text(x,-.77,label,weight="bold",ha="center")
    for i,r in enumerate(rows):
        ax.text(x,i,format(float(r[field]),fmt)+("%" if x==123 else ""),ha="center",va="center")
save("07_corporations","Mean A is weighted by residents with complete scores. Scored is their share of the corporation’s measured population.")
wards=read("ward")
fig=start("Which wards have the largest gaps?","The number of affected residents and the local share of residents answer different planning questions.")
for j,(rank,field,title,c) in enumerate([("rank_absolute","underserved_pop","Residents in the gap",red),("rank_percentage","underserved_pct","Share of ward population",teal)]):
    sel=sorted(wards,key=lambda r:int(r[rank]))[:8]
    ax=fig.add_axes([.205+.485*j,.20,.245,.555])
    ax.set_title(title,loc="left",pad=14,weight="bold")
    vals=[float(r[field]) for r in sel]
    ax.barh(range(8),vals,color=c,height=.55)
    ax.set_yticks(range(8),[r["ward_name"].split(" - ")[-1] for r in sel],fontsize=9)
    ax.tick_params(length=0,pad=7)
    ax.invert_yaxis()
    ax.set_xticks([])
    for i,v in enumerate(vals):
        ax.text(v+max(vals)*.025,i,f"{v:.1f}%" if j else f"{v:,.0f}",va="center",fontsize=9)
save("08_priority_wards","Top eight of 369 wards by each measure. Unresolved residents remain in the denominator and are excluded from the gap.")
r=read("city")[0]
fig=start("How many residents can reach metro?",f"Across 369 wards, WorldPop provides an estimated {float(r['population']):,.0f} residents with usable population counts.")
key(.765)
ax=fig.add_axes([.15,.608,.785,.118])
split(ax,[r])
ax.set_yticks([0],["All residents"])
ax=fig.add_axes([.24,.205,.57,.33])
for i,(field,label) in enumerate(zip(("bus","direct","assisted","combined"),("Any bus stop","Direct metro","Bus-assisted metro","Either metro option"))):
    n=float(r[field+"_pct"])
    ax.barh(i,n,color=teal if i==3 else "#386487",height=.59)
    ax.text(n+1,i,f"{n:.2f}%   ·   {float(r[field+'_pop']):,.0f}",va="center")
    ax.text(-1,i,label,ha="right",va="center")
ax.set_xlim(0,60)
ax.invert_yaxis()
ax.axis("off")
save("09_city_coverage",f"Mode counts overlap. The {float(r['both_pop']):,.0f} residents with both metro options count once in the combined total. Bus access alone does not qualify.")
