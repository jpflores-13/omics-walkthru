## Calls loops on chr2 of the HFF Micro-C test map -> dots_chr2.tsv (used by make_hic_figures.py).
import cooler, cooltools, bioframe, pandas as pd
c=cooler.Cooler("hicdata/test.mcool::resolutions/10000")
view=pd.DataFrame({"chrom":["chr2"],"start":[0],"end":[c.chromsizes["chr2"]],"name":["chr2"]})
exp=cooltools.expected_cis(c,view_df=view,nproc=4)
d=cooltools.dots(c,expected=exp,view_df=view,max_loci_separation=2_000_000,nproc=4)
d.to_csv("dots_chr2.tsv",sep="\t",index=False)
d["sep"]=d.start2-d.start1
cols=[x for x in d.columns if "obs" in x.lower() or "la_exp" in x.lower()][:3]
print(len(d)); print(d[["chrom1","start1","start2","sep"]+cols].head(40).to_string())
