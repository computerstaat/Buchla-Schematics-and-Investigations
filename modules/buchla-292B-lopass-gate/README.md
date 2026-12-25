# Buchla 292B Quad Lopass Gate

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-292B-lopass-gate/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 6 sheets: open `buchla-292B.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `292B_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2920B, 10/12/70, revised 5/71 and 7-76 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: IC supply and output pin numbers; numbers for parts without one
No footprints are assigned. Not measured on a real module.
