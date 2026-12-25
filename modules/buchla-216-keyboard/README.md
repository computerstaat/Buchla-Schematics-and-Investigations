# Buchla 216 Keyboard

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-216-keyboard/

> **Safety.** The player touches this circuit. Use a supply that is safely isolated from the mains.

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 6 sheets: open `buchla-216.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `216_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing C2160, 3-19-70 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: R130, R153 and R176 are hard to read (22k used); the direction of the 1M knobs and the 15 V supply of the op amps are assumed
No footprints are assigned. Not measured on a real module.
