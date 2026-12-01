# Buchla 296 Programmable Spectral Processor (SAModular 296s build)

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-296-spectral-processor/

| Folder | Contents |
|---|---|
| `schematics/` | `296s_schematic_set.pdf` (Rev 2, final, 7 sheets) and `sheet0.svg` … `sheet6.svg` |
| `docs/` | `296_How_It_Works.pdf`: theory of operation, calculations, calibration, test values, bench record |
| `analysis/` | `analysis_296.py` (filter-band and program-window calculations from sheet 2), output plots and `band_table.json` |

Sheets: 0 overview · 1 filter card · 2 per-band values · 3 card 4 (program CV, comb/atten) · 4 card 7 (drivers, LEDs, prog outs) · 5 main board · 6 trimmer map.

**Open question flagged by the analysis:** as drawn on sheet 3, PROG CV1 + CV2 is constant (≈8.7 V), which would never open a band.
A connection on card 4, the comparator sense or D4 needs verifying on the board (see section 6 of the PDF).
