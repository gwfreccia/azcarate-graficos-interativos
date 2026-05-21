# Complementary interactive figures for Azcárate et al. (2025)

This repository contains two complementary interactive visualizations derived from the supplementary spreadsheet associated with:

Azcárate U, Bays-Moneo AB, Antón MM, Yanci J. *Variation in weekly internal training load in professional soccer players*. Scientific Reports. 2025;15:33992. https://doi.org/10.1038/s41598-025-11773-6

The figures are intended as a constructive, reproducible visual extension of the published work. They do not modify the original dataset and are not presented as a correction to the article.

## Live figures

- Project landing page: https://gwfreccia.github.io/azcarate-graficos-interativos/
- Within-player z-score heatmap: https://gwfreccia.github.io/azcarate-graficos-interativos/authors/heatmap_zscore.html
- Mean total weekly load versus coefficient of variation: https://gwfreccia.github.io/azcarate-graficos-interativos/authors/scatter_media_cv.html
- Author-facing documentation page: https://gwfreccia.github.io/azcarate-graficos-interativos/for_authors.html

## Rationale

The article emphasizes that professional soccer players may perceive and respond to weekly internal load differently across seasonal phases. The two figures in this repository make that individual variability more visually inspectable:

1. The heatmap normalizes total weekly internal load within each player, allowing each week to be interpreted relative to that player's own seasonal distribution.
2. The scatter plot places each player-period combination according to mean total weekly load and coefficient of variation, making heterogeneity in average exposure and variability easier to compare.

## Files

- `index.html`: public landing page.
- `for_authors.html`: concise explanation for the paper authors.
- `authors/heatmap_zscore.html`: English interactive within-player z-score heatmap.
- `authors/scatter_media_cv.html`: English interactive mean load versus CV scatter plot.
- `heatmap_zscore.html` and `scatter_media_cv.html`: Portuguese teaching versions used by the course landing page.
- `hotmart_heatmap.html` and `hotmart_scatter.html`: embed-optimized versions for teaching platforms.
- `generate_interactive_figures.py`: reproducible Python script used to generate the two interactive figures.
- `fallback/`: static PNG versions of the two figures.
- `docs/email_to_authors.md`: suggested email to the corresponding author.
- `docs/pubpeer_comment_draft.md`: optional short PubPeer comment draft.

## Reproducibility

Install the required Python packages:

```bash
python -m pip install -r requirements.txt
```

Generate the figures from the supplementary Excel file:

```bash
python generate_interactive_figures.py \
  --input "Azcarete - Supp material.xlsx" \
  --outdir generated_figures
```

The script expects the worksheet `Datos Matriz` and the columns `Jugador`, `Periodo`, `Smn_Temporada`, `Variables`, and `Suma`. The analysis uses the `TL_Caja` and `TL_Mus` rows to compute total weekly internal load.

## Notes

- The original supplementary spreadsheet is not redistributed in this repository.
- Player identifiers are preserved only in anonymized form as provided in the supplementary material.
- The visualizations are offered as a free scholarly contribution and as an invitation for future collaboration on visual analytics and applied monitoring tools.
