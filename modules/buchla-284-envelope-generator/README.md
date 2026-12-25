# Buchla 284 Quad Envelope Generator

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-284-envelope-generator/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 14 sheets: open `buchla-284.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `284_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2840, 10-16-70, revised 9/3/71 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: IC pin numbers, sustain/transient switch positions and the IC supplies (+/-15 V) are inferred; R25/R46 and R26/R47 are hard to read; channels 2 to 4 are numbered +100, +200, +300
No footprints are assigned. Not measured on a real module.
