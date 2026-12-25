# Buchla 237 Keyboard

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-237-keyboard/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 17 sheets: open `buchla-237.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `237_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: Buchla drawings B2370-1, B2370-2a, B2370-3a and B2370-4 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: part numbers above 100 (each board starts at 1), the inverters IC40 and IC41, R105, PC801 to -15 V, pins 6 and 7 of the MC7490P, the supply pins of IC2, the behaviour of the MC4035P and MC4012P. The older voltage board B2370-3 on page 3 of the scan is not redrawn
No footprints are assigned. Not measured on a real module.
