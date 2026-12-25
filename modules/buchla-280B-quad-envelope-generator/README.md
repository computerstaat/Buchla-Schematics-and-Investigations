# Buchla 280B Quad Envelope Generator (B2800B)

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-280B-quad-envelope-generator/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 5 sheets: open `buchla-280B.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `280B_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2800B, 6/21/71 (second page; the first page is B2800A) (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: IC pin numbers, the switch positions of S1; R11 (10K) and D102 (5240) are hard to read
No footprints are assigned. Not measured on a real module.
