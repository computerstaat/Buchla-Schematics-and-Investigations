# Buchla 266 Source of Uncertainty

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-266-source-of-uncertainty/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 10 sheets: open `buchla-266.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `266_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2660-1 to -4, 12-3-76 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: renumbered parts of board B, pins 8 and 9 of IC3 swapped against the drawing, +10 V at IC8 pin 13, +12 V for two lamps, grounded unused flip-flop inputs, vactrol data.
No footprints are assigned. Not measured on a real module.
