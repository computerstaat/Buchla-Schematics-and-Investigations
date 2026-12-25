# Buchla 280A Quad Envelope Generator (B2800A)

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-280A-quad-envelope-generator/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 5 sheets: open `buchla-280A.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `280A_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2800A, 3-23-71 (first page; the second page is B2800B) (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: all R and C numbers, which op-amp is which, IC pin numbers, and the timing capacitor C101 (no value on the drawing, 1 uF assumed)
No footprints are assigned. Not measured on a real module.
