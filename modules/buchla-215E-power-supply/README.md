# Buchla 215E Power Supply

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-215E-power-supply/

> **Danger, mains voltage.** The mains switch, fuse and transformer primaries carry voltage that can kill. Do not open or build this part unless you are qualified to.

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 4 sheets: open `buchla-215E.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `215E_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawing B2150E, 11-11-75, revised 4/76 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: The second resistor marked R19 is called R18 here; R28 is hard to read and taken as 330 ohm.
No footprints are assigned. Not measured on a real module.
