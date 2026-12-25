# Buchla 215A Power Supply

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-215A-power-supply/

> **Danger, mains voltage.** The mains switch, fuse and transformer primaries carry voltage that can kill. Do not open or build this part unless you are qualified to.

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 3 sheets: open `buchla-215A.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `215A_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2150A, 3/18/70, revised 6/10 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: C1, C2 and C5 values come from Sprague type numbers; the transformers are assumed to be 12.6 V with a centre tap.
No footprints are assigned. Not measured on a real module.
