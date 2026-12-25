# Buchla 276 EEG Signal Conditioner

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-276-eeg-signal-conditioner/

> **Safety.** This module is not isolated from the mains supply. Never connect electrodes on a person to it directly. Brain waves must come from an amplifier that is battery powered or medically isolated.

| Folder | Contents |
|---|---|
| `kicad/` | KiCad 7 project, 6 sheets: open `buchla-276.kicad_pro` |
| `schematics/` | The same as PDF and SVG |
| `docs/` | `276_How_It_Works.pdf`: theory, calculations, simulation, test points, fault table |
| `scans/` | Original: drawings B2760 and B2760-2, 4-20-79 and 4-21-79 (via fluxmonkey.com) |
| `simulation/` | ngspice simulation run from the KiCad netlist, with results and plots |
| `tools/` | Python that generates the KiCad files, and the hand-read net list they were checked against |

Inferred, not on the original: input polarity of IC1A (corrected), level pot values, dividers of bands 2 and 3, pulse switch positions
No footprints are assigned. Not measured on a real module.
