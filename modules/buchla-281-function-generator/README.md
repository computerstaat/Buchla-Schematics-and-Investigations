# Buchla 281 Quad Function Generator (281A)

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-281-function-generator/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 11 sheets: open `buchla-281.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `281_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2810A, revised 1978 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: supply pins of the TL064, CA3080 and 741 and numbers of panel parts are added; functions 3 and 4 are numbered +200
No footprints are assigned. Not measured on a real module.
