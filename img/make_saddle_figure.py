## Makes img/hic_compartments_saddle.png: E1 track under a 100 kb map, plus a saddle plot.
## Needs hicdata/test.mcool (HFF Micro-C) and hicdata/chr2.fa, chr17.fa (UCSC hg38).
import cooler, cooltools, bioframe, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, LinearSegmentedColormap
OUT="img/"
fall=LinearSegmentedColormap.from_list("fall",["#ffffff","#ffffe0","#ffd28c","#f5823c","#c8281e","#5a0a0a","#000000"])
clr=cooler.Cooler("hicdata/test.mcool::resolutions/100000")
cens=pd.DataFrame({"chrom":["chr2","chr17"],"mid":[93_900_000,25_100_000]})   # hg38 centromere midpoints (approx.)
arms=bioframe.make_chromarms(clr.chromsizes,cens)
arms=arms[arms.chrom.isin(clr.chromnames)].reset_index(drop=True)
seqs=bioframe.load_fasta(["hicdata/chr2.fa","hicdata/chr17.fa"],engine="pyfaidx")
bins=clr.bins()[:]
gc=bioframe.frac_gc(bins[["chrom","start","end"]],seqs)
ev,eig=cooltools.eigs_cis(clr,phasing_track=gc,view_df=arms,n_eigs=3,ignore_diags=2)
cvd=cooltools.expected_cis(clr=clr,view_df=arms)
S,C=cooltools.saddle(clr,cvd,eig[["chrom","start","end","E1"]],"cis",n_bins=38,qrange=(0.025,0.975),view_df=arms)
sad=np.log2(S/C)[1:-1,1:-1]
k=7; AA=np.nanmean((S/C)[1:-1,1:-1][-k:,-k:]); BB=np.nanmean((S/C)[1:-1,1:-1][:k,:k]); AB=np.nanmean((S/C)[1:-1,1:-1][:k,-k:]); BA=np.nanmean((S/C)[1:-1,1:-1][-k:,:k])
strength=(AA+BB)/(AB+BA); print("strength",round(strength,2))
s,e=20_000_000,80_000_000
m=clr.matrix(balance=True).fetch(("chr2",s,e)); v=m[np.isfinite(m)&(m>0)]
e1=eig[(eig.chrom=="chr2")&(eig.start>=s)&(eig.end<=e)]
fig=plt.figure(figsize=(11,5.4))
ax=fig.add_axes([0.04,0.24,0.42,0.68]); axe=fig.add_axes([0.04,0.08,0.42,0.14],sharex=ax)
ax.imshow(m,cmap=fall,norm=LogNorm(vmin=np.percentile(v,3),vmax=np.percentile(v,99.7)),extent=(s,e,e,s),interpolation="none",aspect="auto")
ax.set_xticks([]); ax.set_yticks([]); ax.set_title("chr2: 20–80 Mb, 100 kb bins",fontsize=10)
x=(e1.start+e1.end)/2; y=e1.E1.values
axe.fill_between(x,y,0,where=y>0,color="#c8281e",step="mid",lw=0); axe.fill_between(x,y,0,where=y<0,color="#2c7bb6",step="mid",lw=0)
axe.set_xlim(s,e); axe.set_yticks([]); axe.set_ylabel("E1",fontsize=9); axe.set_xticks([])
axe.text(1.01,0.75,"A (E1 > 0)",transform=axe.transAxes,color="#c8281e",fontsize=8.5); axe.text(1.01,0.1,"B (E1 < 0)",transform=axe.transAxes,color="#2c7bb6",fontsize=8.5)
ax2=fig.add_axes([0.6,0.12,0.33,0.76])
im=ax2.imshow(sad,cmap="coolwarm",vmin=-1,vmax=1)
n=sad.shape[0]; ax2.set_xticks([0,n-1]); ax2.set_xticklabels(["B","A"]); ax2.set_yticks([0,n-1]); ax2.set_yticklabels(["B","A"])
ax2.set_title(f"Saddle plot (chr2 + chr17)\ncompartment strength = {strength:.2f}",fontsize=10)
ax2.set_xlabel("bins sorted by E1 →"); ax2.set_ylabel("bins sorted by E1 →")
cb=fig.colorbar(im,ax=ax2,fraction=0.046,pad=0.04); cb.set_label("log2 observed / expected")
fig.savefig(OUT+"hic_compartments_saddle.png",dpi=150,bbox_inches="tight",pad_inches=0.15)
