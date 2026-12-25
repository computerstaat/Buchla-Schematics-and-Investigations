# Buchla 218 Keyboard

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-218-keyboard/

> **Safety.** The player touches this circuit. Use a supply that is safely isolated from the mains.

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 11 sheets: open `buchla-218.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `218_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2180-1, 2-3-73, B2180-2, 3-1-73, and layout D2181A (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: values of the 32 key circuits, the inputs of IC32 (swapped), 10k for two unmarked resistors. The sheets mark every uncertain part with a red ?
No footprints are assigned. Not measured on a real module.
