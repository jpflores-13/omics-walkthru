#!/bin/bash
## References for the ChIP / CUT&Tag, ATAC and Hi-C modules (human GRCh38 / hg38).
##
## Usage:  bash practice-data/get_dna_references.sh [outdir] [--bwa]
##   Always downloads (~4.5 GB):
##     bowtie2/GRCh38_noalt_as/   prebuilt Bowtie2 index (NCBI GRCh38 no-alt analysis set; chr1, chr2, ... names)
##     hg38.chrom.sizes           chromosome lengths (main chromosomes only)
##     hg38-blacklist.v2.bed.gz   ENCODE blacklist (Amemiya et al. 2019)
##     gencode.v49.gtf.gz         gene annotation, and tss.bed (one TSS per protein-coding gene)
##   --bwa also downloads hg38.fa.gz and builds a BWA index (needed for Hi-C / Juicer,
##         and what bagPipes uses for ChIP/ATAC): ~5 GB RAM and 1-2 hours.
## Needs curl, unzip, gzip (and bwa for --bwa).

set -euo pipefail
OUT=${1:-references_dna}
BWA=${2:-}
mkdir -p "$OUT" && cd "$OUT"

get() { [ -s "$2" ] || { echo "downloading $2"; curl -L --retry 3 -C - -o "$2" "$1"; }; }

## 1. Bowtie2 index
get https://genome-idx.s3.amazonaws.com/bt/GRCh38_noalt_as.zip GRCh38_noalt_as.zip
[ -d bowtie2/GRCh38_noalt_as ] || { mkdir -p bowtie2 && unzip -q GRCh38_noalt_as.zip -d bowtie2 && rm GRCh38_noalt_as.zip; }

## 2. Chromosome sizes: keep chr1-22, X, Y, M (drop alt / random / unplaced contigs)
get https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.chrom.sizes hg38.chrom.sizes.all
grep -E $'^chr([0-9]+|X|Y|M)\t' hg38.chrom.sizes.all | sort -k1,1V > hg38.chrom.sizes

## 3. ENCODE blacklist
get https://github.com/Boyle-Lab/Blacklist/raw/master/lists/hg38-blacklist.v2.bed.gz hg38-blacklist.v2.bed.gz

## 4. Genes and transcription start sites
get https://ftp.ebi.ac.uk/pub/databases/gencode/Gencode_human/release_49/gencode.v49.primary_assembly.annotation.gtf.gz gencode.v49.gtf.gz
gzip -dc gencode.v49.gtf.gz | awk 'BEGIN{OFS="\t"} $3=="gene" && $0 ~ /gene_type "protein_coding"/ {
    match($0, /gene_name "[^"]*"/); g = substr($0, RSTART+11, RLENGTH-12)
    tss = ($7 == "+") ? $4 - 1 : $5 - 1
    print $1, tss, tss + 1, g, ".", $7 }' | sort -k1,1 -k2,2n > tss.bed

## 5. Optional BWA index (Hi-C, bagPipes)
if [ "$BWA" = "--bwa" ]; then
  get https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.fa.gz hg38.fa.gz
  mkdir -p bwa
  [ -s bwa/hg38.fa.bwt ] || { gzip -dc hg38.fa.gz > bwa/hg38.fa && bwa index bwa/hg38.fa; }
fi

cat <<MSG

Done. Paths:
  BOWTIE2_INDEX=$PWD/bowtie2/GRCh38_noalt_as/GRCh38_noalt_as
  CHROM_SIZES=$PWD/hg38.chrom.sizes
  BLACKLIST=$PWD/hg38-blacklist.v2.bed.gz
  TSS=$PWD/tss.bed
MSG
[ "$BWA" = "--bwa" ] && echo "  BWA_INDEX=$PWD/bwa/hg38.fa"
true
