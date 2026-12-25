# Buchla 205 Matrix Mixer

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-205-matrix-mixer/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 3 sheets: open `buchla-205.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `205_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2050, 7-3-70 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: 741 supply pins; one common 0 V net. R53 and R54 correct a numbering slip on the original.
No footprints are assigned. Not measured on a real module.
