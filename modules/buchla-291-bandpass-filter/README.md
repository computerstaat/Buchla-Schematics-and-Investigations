# Buchla 291 Dual Bandpass Filter

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-291-bandpass-filter/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 6 sheets: open `buchla-291.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `291_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2910, 12-15-70, revised 1971 and 12-75 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: IC pin numbers, 0 V at R12, R and C numbers of the second filter
No footprints are assigned. Not measured on a real module.
