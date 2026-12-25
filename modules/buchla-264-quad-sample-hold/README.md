# Buchla 264 Quad Sample and Hold / Polyphonic Adaptor

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-264-quad-sample-hold/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 9 sheets: open `buchla-264.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `264_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2640-1 and B2640-2, 12-3-70, revised 4/71 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: 0 V at R1 and R2, IC supply pins, FET pin numbers, the wiring at STOP 3 and STOP 4, the values of adaptor voices 3 and 4
No footprints are assigned. Not measured on a real module.
