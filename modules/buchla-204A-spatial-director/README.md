# Buchla 204A Quad Spatial Director

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-204A-spatial-director/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 11 sheets: open `buchla-204A.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `204A_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2040A, 2/12/71, revised 5/71 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: Stages 2 to 4 follow the number ranges on the drawing; +15 V and -15 V for the MC1456 are assumed.
No footprints are assigned. Not measured on a real module.
