import cooler, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, LinearSegmentedColormap
from matplotlib.patches import Circle, Polygon
## Makes img/hic_features.png, img/hic_loop_zoom.png and img/hichip_vs_hic.png.
## Run from the book's root after img/call_dots_chr2.py (needs cooler, cooltools, matplotlib).
## Data: cooltools' HFF Micro-C test map, cooltools.download_data("HFF_MicroC", data_dir="hicdata").
OUT="img/"
P="hicdata/test.mcool"
fall=LinearSegmentedColormap.from_list("fall",["#ffffff","#ffffe0","#ffd28c","#f5823c","#c8281e","#5a0a0a","#000000"])
plt.rcParams.update({"font.family":"sans-serif","font.size":10})
def mat(res,chrom,s,e):
    c=cooler.Cooler(f"{P}::resolutions/{res}")
    return c.matrix(balance=True).fetch((chrom,s,e))
def draw(ax,m,s,e,res):
    v=m[np.isfinite(m)&(m>0)]
    ax.imshow(m,cmap=fall,norm=LogNorm(vmin=np.percentile(v,3),vmax=np.percentile(v,99.7)),
              extent=(s,e,e,s),interpolation="none")
    ax.set_xticks([]); ax.set_yticks([])
def mb(x): return f"{x/1e6:g} Mb"
dots=pd.read_csv("dots_chr2.tsv",sep="\t")

# ---- Figure 1: what you can see
fig,axs=plt.subplots(1,3,figsize=(13,4.6))
s,e=20_000_000,80_000_000; draw(axs[0],mat(100000,"chr2",s,e),s,e,1e5)
axs[0].set_title("A/B compartments\nchr2: 20–80 Mb, 100 kb bins",fontsize=10)
s,e=46_000_000,50_000_000; draw(axs[1],mat(10000,"chr2",s,e),s,e,1e4)
axs[1].set_title("TADs\nchr2: 46–50 Mb, 10 kb bins",fontsize=10)
s,e=47_000_000,48_500_000; draw(axs[2],mat(10000,"chr2",s,e),s,e,1e4)
sub=dots[(dots.start1>=s)&(dots.end2<=e)]
for _,r in sub.iterrows():
    x=(r.start2+r.end2)/2; y=(r.start1+r.end1)/2
    axs[2].add_patch(Circle((x,y),22000,fill=False,ec="#2c7bb6",lw=1.4))
axs[2].set_title(f"Loops (dots), {len(sub)} circled\nchr2: 47–48.5 Mb, 10 kb bins",fontsize=10)
fig.tight_layout(); fig.savefig(OUT+"hic_features.png",dpi=150,bbox_inches="tight",pad_inches=0.15); plt.close(fig)
print("loops in panel C:",len(sub))

# ---- Figure 2: one loop, zoomed
win=dots[(dots.start1>=46_000_000)&(dots.end2<=50_000_000)].copy()
win["oe"]=win["count"]/win["la_exp.donut.value"] if "count" in win else 1
r=win.sort_values("oe",ascending=False).iloc[0]
A=(r.start1+r.end1)/2; B=(r.start2+r.end2)/2; pad=250_000
s=int((A-pad)//10000*10000); e=int((B+pad)//10000*10000)
fig,ax=plt.subplots(figsize=(5.6,5.6))
draw(ax,mat(10000,"chr2",s,e),s,e,1e4)
ax.add_patch(Circle((B,A),25000,fill=False,ec="#2c7bb6",lw=2))
ax.axhline(A,color="#2c7bb6",lw=0.8,ls=":"); ax.axvline(B,color="#2c7bb6",lw=0.8,ls=":")
ax.annotate("loop: anchor A contacts anchor B\nmore than its neighbours",xy=(B+18000,A-18000),xytext=(B-0.05*(e-s),s+0.08*(e-s)),
            fontsize=9,color="#1a4f7a",arrowprops=dict(arrowstyle="->",color="#1a4f7a"),ha="right")
ax.set_yticks([A]); ax.set_yticklabels(["anchor A"],fontsize=9)
ax.set_xticks([B]); ax.set_xticklabels(["anchor B"],fontsize=9); ax.xaxis.tick_top()
ax.text(0.02,0.02,"diagonal",transform=ax.transAxes,fontsize=8,rotation=-45,color="#555")
ax.set_xlabel(f"chr2:{s/1e6:.2f}–{e/1e6:.2f} Mb, 10 kb bins (HFF Micro-C)",fontsize=8.5)
fig.tight_layout(); fig.savefig(OUT+"hic_loop_zoom.png",dpi=150); plt.close(fig)
print("zoom loop at", int(r.start1), int(r.start2))

# ---- Figure 3: Hi-C vs HiChIP (simulated)
rng=np.random.default_rng(1); n=120
i,j=np.indices((n,n)); d=np.abs(i-j)+1
base=1/d**1.0
for a,b in [(20,45),(45,80),(80,110)]:
    base[a:b,a:b]*=2.2
for a,b in [(20,45),(45,80),(20,80),(80,110)]:
    base[a,b]=base[b,a]=base[a,b]*6
hic=rng.poisson(base*400)+0.0
peaks=[20,45,80,110,60]
cov=np.full(n,0.08); 
for p in peaks: cov[max(p-1,0):p+2]=1.0
hichip=rng.poisson(base*400*np.outer(cov,cov)*1.0+base*400*0.02)+0.0
fig,axs=plt.subplots(1,2,figsize=(9,4.6))
for ax,m,t in [(axs[0],hic,"Hi-C: every bin is covered"),(axs[1],hichip,"HiChIP: only rows/columns through\nChIP-peak bins are covered")]:
    v=m[m>0]; ax.imshow(np.where(m>0,m,np.nan),cmap=fall,norm=LogNorm(vmin=np.percentile(v,5),vmax=np.percentile(v,99.5)),interpolation="none")
    ax.set_xticks([]); ax.set_yticks([]); ax.set_title(t,fontsize=10)
for p in peaks:
    axs[1].annotate("",xy=(-1,p),xytext=(-7,p),arrowprops=dict(arrowstyle="->",color="#2c7bb6"),annotation_clip=False)
axs[1].text(-9,-4,"peak bins",color="#2c7bb6",fontsize=8.5,ha="left")
fig.suptitle("Simulated maps, for illustration only",fontsize=9,y=0.03)
fig.tight_layout(rect=(0,0.05,1,1)); fig.savefig(OUT+"hichip_vs_hic.png",dpi=150); plt.close(fig)
