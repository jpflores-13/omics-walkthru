#!/bin/bash
## Practice data for the single-cell modules (10x Genomics public datasets, human PBMCs).
##
## Usage:  bash practice-data/get_singlecell_data.sh <scrna|scatac> [outdir] [--full]
##   scrna : pbmc_1k_v3 (Chromium 3' v3): filtered and raw feature-barcode matrices
##           (~45 MB) + the Cell Ranger web summary. --full also gets the FASTQs (5.5 GB).
##   scatac: 10k_pbmc_ATACv2_nextgem: peak-barcode matrix (.h5, 170 MB), per-barcode
##           metrics (singlecell.csv), and fragments for chr22 only (streamed with tabix).
##           --full downloads the whole fragments file instead (2.6 GB).
## Needs curl, tar; tabix (htslib) for the scatac chr22 subset.

set -euo pipefail
MOD=${1:?"give a module: scrna or scatac"}
OUT=${2:-practice_${MOD}}
FULL=${3:-}
mkdir -p "$OUT" && cd "$OUT"
get() { [ -s "$(basename "$1")" ] || { echo "downloading $(basename "$1")"; curl -L --retry 3 -C - -O "$1"; }; }

case $MOD in
scrna)
  B=https://cf.10xgenomics.com/samples/cell-exp/3.0.0/pbmc_1k_v3
  get $B/pbmc_1k_v3_filtered_feature_bc_matrix.tar.gz
  get $B/pbmc_1k_v3_raw_feature_bc_matrix.tar.gz
  get $B/pbmc_1k_v3_web_summary.html
  tar -xzf pbmc_1k_v3_filtered_feature_bc_matrix.tar.gz   # -> filtered_feature_bc_matrix/
  tar -xzf pbmc_1k_v3_raw_feature_bc_matrix.tar.gz        # -> raw_feature_bc_matrix/
  [ "$FULL" = "--full" ] && { get $B/pbmc_1k_v3_fastqs.tar; tar -xf pbmc_1k_v3_fastqs.tar; }
  ls -R filtered_feature_bc_matrix ;;
scatac)
  B=https://cf.10xgenomics.com/samples/cell-atac/2.1.0/10k_pbmc_ATACv2_nextgem_Chromium_Controller
  P=10k_pbmc_ATACv2_nextgem_Chromium_Controller
  get $B/${P}_filtered_peak_bc_matrix.h5
  get $B/${P}_singlecell.csv
  if [ "$FULL" = "--full" ]; then
    get $B/${P}_fragments.tsv.gz; get $B/${P}_fragments.tsv.gz.tbi
  else
    ## tabix reads just one chromosome from the remote, indexed file
    [ -s fragments_chr22.tsv.gz ] || { tabix $B/${P}_fragments.tsv.gz chr22 | bgzip > fragments_chr22.tsv.gz && tabix -p bed fragments_chr22.tsv.gz; }
    rm -f ${P}_fragments.tsv.gz.tbi   # index copy tabix leaves behind
  fi
  ls -lh ;;
*) echo "unknown module: $MOD (scrna or scatac)"; exit 1;;
esac
