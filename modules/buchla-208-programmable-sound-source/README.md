# Buchla 208 Programmable Sound Source

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-208-programmable-sound-source/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 35 sheets: open `buchla-208.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `208_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2080-1A to -12A, -13 and -14, 1973 to 1975 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: R906 to 0 V instead of -15 V, R745 as a wire, open ends of R1101, R1110 and R1113 to 0 V, set and reset pins of IC106 and IC107, vactrol types. Every uncertain part is marked on the sheets.
No footprints are assigned. Not measured on a real module.
