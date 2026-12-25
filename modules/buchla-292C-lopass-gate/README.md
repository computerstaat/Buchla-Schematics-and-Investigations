# Buchla 292C Quad Lopass Gate

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-292C-lopass-gate/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 6 sheets: open `buchla-292C.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `292C_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2920C, 9/25/77 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: supply wiring, IC halves of sections 2 to 4, numbers for parts without one
No footprints are assigned. Not measured on a real module.
