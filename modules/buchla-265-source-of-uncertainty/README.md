# Buchla 265 Source of Uncertainty

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-265-source-of-uncertainty/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 6 sheets: open `buchla-265.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `265_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2650A, 12-2-70, revised 4/71 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: Pins 2 and 3 of IC10 and IC18 are swapped against the scan, which was altered by hand there. R1 (factory select) and the vactrol data are assumed. C24 and D3 could not be found on the drawing.
No footprints are assigned. Not measured on a real module.
