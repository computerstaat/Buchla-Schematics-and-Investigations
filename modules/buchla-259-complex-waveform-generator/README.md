# Buchla 259 Programmable Complex Waveform Generator

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-259-complex-waveform-generator/

| Folder | Contents |
|---|---|
| `schematics/` | Complete redraws of the four sheets B2590-1A (modulation oscillator), 2A (principal oscillator), 3A (symmetry + timbre), 4A (order + modulator), rev 11/78, as SVGs plus `259_Full_Schematic.pdf` |
| `docs/` | `259_How_It_Works.pdf`: both oscillators, programmable (ENA) switching, linear FM / index vactrol, symmetry servo, timbre wavefolder, order and modulator, power, calibration, test points |
| `scans/` | The original drawings, rotated upright |
| `simulation/` | `fold259.py` (behavioural model of the IC36–IC40 wavefolder → `fold_transfer.png`, `fold_waves.png`), `expo259.py` (principal expo scale factors) |

Simulated folder: five breakpoints, evenly spaced about 1.15 V apart (0.58, 1.74, 2.89, 3.94, 5.28 V), alternating in sign, so the transfer curve is triangle-shaped.
Some logic-line routing (f.m./t.m./a.m. on) and a few labels are inferred from the scan; these are marked on the redraws and in the PDF.
