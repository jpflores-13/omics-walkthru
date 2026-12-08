#!/bin/bash
## Download small practice datasets for the ChIP / CUT&Tag, ATAC and Hi-C modules:
## the first N read pairs of public runs, streamed from ENA (no SRA Toolkit needed).
##
## Usage:  bash practice-data/get_module_data.sh <chip|atac|hic> [outdir] [read_pairs]
##   chip : K562 CTCF ChIP-seq (2 reps) + inputs (2 reps), PRJNA900264, 2x50 bp
##          K562 CUT&Tag H3K4me3, H3K27me3 and IgG, PRJNA512492, 2x25 bp
##   atac : GM12878 ATAC-seq, 50k cells, reps 2 and 3, PRJNA207663 (Buenrostro 2013), 2x50 bp
##   hic  : GM12878 in situ Hi-C (MboI), HIC001, PRJNA266318 (Rao 2014), 2x101 bp
## Defaults: outdir = practice_<module>, read_pairs = 2000000 (hic: 4000000)
## Writes <name>_R1_001.fastq.gz / <name>_R2_001.fastq.gz and a samplesheet.tsv.
## Needs curl and gzip.

set -euo pipefail
MOD=${1:?"give a module: chip, atac or hic"}
OUT=${2:-practice_${MOD}}
case $MOD in
  chip) N=${3:-2000000}; RUNS="SRR22257258 K562_CTCF_ChIP_rep1
SRR22257257 K562_CTCF_ChIP_rep2
SRR22257250 K562_CTCF_input_rep1
SRR22257249 K562_CTCF_input_rep2
SRR8383516 K562_H3K4me3_CUTTag
SRR8754600 K562_H3K27me3_CUTTag
SRR8754611 K562_IgG_CUTTag";;
  atac) N=${3:-2000000}; RUNS="SRR891269 GM12878_ATAC_rep1
SRR891270 GM12878_ATAC_rep2";;
  hic)  N=${3:-4000000}; RUNS="SRR1658570 GM12878_HiC_HIC001";;
  *) echo "unknown module: $MOD (chip, atac or hic)"; exit 1;;
esac
mkdir -p "$OUT"; ABS=$(cd "$OUT" && pwd)

## ENA FASTQ path: vol1/fastq/<first 6 chars>/<00X | 0XX | XXX or nothing>/<run>/<run>_<1|2>.fastq.gz
ena_url() {
  local r=$1 n=$2 d=${1:3} p=${1:0:6} s=""
  case ${#d} in 7) s="00${d: -1}/";; 8) s="0${d: -2}/";; 9) s="${d: -3}/";; esac
  echo "https://ftp.sra.ebi.ac.uk/vol1/fastq/${p}/${s}${r}/${r}_${n}.fastq.gz"
}

printf "name\trun\tRead1\tRead2\tdirectory\n" > "$OUT/samplesheet.tsv"
echo "$RUNS" | while read -r run name; do
  for r in 1 2; do
    f="$OUT/${name}_R${r}_001.fastq.gz"
    if [ -s "$f" ]; then echo "have $f"; continue; fi
    echo "fetching first $N pairs of ${run}_${r} -> $f"
    for try in 1 2 3; do      # ENA is sometimes slow: retry
      ( curl -sL --retry 3 "$(ena_url "$run" "$r")" | gzip -dc | head -n $(( N * 4 )) | gzip > "$f" ) || true
      [ -s "$f" ] && break; echo "  retry $try"; sleep 10
    done
  done
  printf "%s\t%s\t%s_R1_001.fastq.gz\t%s_R2_001.fastq.gz\t%s/\n" "$name" "$run" "$name" "$name" "$ABS" >> "$OUT/samplesheet.tsv"
done
echo; echo "Read pairs per file:"
for f in "$OUT"/*_R1_001.fastq.gz; do echo -e "  $(basename "$f")\t$(( $(gzip -dc "$f" | wc -l) / 4 ))"; done
