# omics-walkthru

A plain-language curriculum on processing sequencing data after library
submission, written for wet-lab scientists with little or no bioinformatics
background. Everything runs on a laptop (macOS, Linux, or Windows with WSL), a
workstation, or a computing cluster, using a small public practice dataset. Built with [Quarto](https://quarto.org) as a book and published to
GitHub Pages: <https://jpflores-13.github.io/omics-walkthru>.

## Modules

| Module | Folder | Pipeline it follows |
|---|---|---|
| RNA-seq (+ TT-seq differences) | `rna-seq/` | [bagPipes](https://github.com/PhanstielLab/bagPipes) `RNApipe` |
| ChIP-seq / CUT&RUN / CUT&Tag | `chip-seq/` | bagPipes `ChIPpipe` |
| ATAC-seq | `atac-seq/` | bagPipes `ATACpipe` |
| Hi-C / Micro-C / HiChIP | `hi-c/` | [dietJuicer](https://github.com/PhanstielLab/dietJuicer), MicroCPipe (pairtools/cooler), cooltools |
| Single-cell RNA-seq | `scrna-seq/` | Cell Ranger + Seurat |
| Single-cell ATAC-seq | `scatac-seq/` | Cell Ranger ATAC + Signac |

## Layout

```
_quarto.yml          book configuration (chapters, theme)
index.qmd            welcome page
teaching-guide.qmd   session plan for instructors
rna-seq/             Foundations + RNA-seq module chapters
chip-seq/ atac-seq/ hi-c/ scrna-seq/ scatac-seq/   the other modules
slides/              reveal.js decks (one sub-project, built into _book/slides)
img/subway/          slitherFlow specs for the subway maps (rendered to img/*_subway.svg)
appendix/            glossary, cheat sheet, troubleshooting, references
envs/                conda environments for the hands-on parts
practice-data/       scripts that download the practice reads and build references
img/                 figures
custom.scss          theme tweaks
```

## Slides

Five session decks (reveal.js) live in `slides/`, a small Quarto project the
book builds into `_book/slides/` after rendering (`post-render` in
`_quarto.yml`). Each chapter gets a **Slides** button from
`_filters/slides-button.lua`; which slide it opens is set under `slide-map:` in
`_quarto.yml`.

## Hands-on setup (for learners)

```bash
conda env create -f envs/rnaseq-tools.yml && conda activate rnaseq-tools
bash practice-data/get_practice_data.sh ~/omics-walkthru-practice/practice_data
bash practice-data/get_references.sh ~/omics-walkthru-practice/references chr22   # or: full
## other modules
bash practice-data/get_module_data.sh chip|atac|hic <outdir>
bash practice-data/get_dna_references.sh <outdir> [--bwa]
bash practice-data/get_singlecell_data.sh scrna|scatac <outdir>
```

Full instructions: the *Your practice setup* chapter.

## Build the book locally

```bash
quarto preview      # live preview
quarto render       # writes _book/
```

Pushing to `main` renders the book and deploys it with
`.github/workflows/quarto-publish.yml`. In the repository settings, set
**Pages → Source** to **GitHub Actions** once.

## Adding a module

Make a folder (`atac-seq/`), add its chapters, and add a `part:` for it in
`_quarto.yml`. The Foundations chapters in `rna-seq/` cover the shell and file
formats; ATAC/ChIP-specific formats (narrowPeak, BEDPE, ...) belong in the new module.
