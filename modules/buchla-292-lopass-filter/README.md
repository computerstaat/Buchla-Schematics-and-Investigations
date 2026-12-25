# Buchla 292 Lopass Filter (1970)

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-292-lopass-filter/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 6 sheets: open `buchla-292.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `292_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2920, 7-1-70 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: IC pin numbers, R22 and R23 once per channel; J and S pole numbers are added
No footprints are assigned. Not measured on a real module.
