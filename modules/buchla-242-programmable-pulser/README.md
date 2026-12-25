# Buchla 242 Programmable Pulser

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-242-programmable-pulser/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 6 sheets: open `buchla-242.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `242_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2420-1 and -2, 5-15-70 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: IC pin numbers of IC1 and IC2, +15 V at R1, +24 V at R48, 100 pF for C3 and C4, added part numbers.
No footprints are assigned. Not measured on a real module.
