# Buchla 227 System Interface

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-227-system-interface/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 20 sheets: open `buchla-227.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `227_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: B2270-1, -2 and -4 to -8 (1973 and 1974) (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: sheet 3 is missing on the site; one of four mono channels drawn; some panel values and the vactrol types are guesses, marked on the sheets
No footprints are assigned. Not measured on a real module.
