# Buchla 270A Quad Preamp

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-270-quad-preamp/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 4 sheets: open `buchla-270.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `270_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2700A, 9-12-73 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: IC pin numbers, IC3 as an LM741 (written LM 341 on the drawing), transformer taps 2 and 4 as 250 ohm. The ground coil L1 has no value on the drawing.
No footprints are assigned. Not measured on a real module.
