# Buchla 206 Dual Mixer

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-206-dual-mixer/

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 1 sheet: open `buchla-206.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `206_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2060, 7-2-70 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: the IC type (741) and its supply pins.
No footprints are assigned. Not measured on a real module.
