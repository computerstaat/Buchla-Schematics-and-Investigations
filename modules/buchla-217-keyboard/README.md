# Buchla 217 Keyboard

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-217-keyboard/

> **Safety.** The player touches this circuit. Use a supply that is safely isolated from the mains.

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 15 sheets: open `buchla-217.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `217_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2170-1a, 1/15/70, B2170-2a, 2/3/71, and B2170-3a, 2/3/70 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: pin numbers of IC2 and IC8 and the supplies of IC1, IC7 and IC18 are assumed; R42, R107 and R141 are hard to read (33k used)
No footprints are assigned. Not measured on a real module.
