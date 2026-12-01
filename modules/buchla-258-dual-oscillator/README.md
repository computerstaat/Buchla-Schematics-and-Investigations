# Buchla 258 Dual Oscillator

**Browse:** https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/buchla-258-dual-oscillator/

| Folder | Contents |
|---|---|
| `schematics/` | Complete redraw of B2580C (9-3-73), one oscillator channel: `258_oscillator_full.svg`, `258_Full_Schematic.pdf` (11×17) |
| `docs/` | `258_How_It_Works.pdf`: control summing, expo converter, triangle core, sine shaper, saw/square waveshaping, calibration, test points, EMS 258C mapping |
| `scans/` | The original drawing, rotated upright (schematic courtesy Magnus Danielson, via fluxmonkey.com) |
| `simulation/` | `core258.py` (triangle core netlist) + `spice.py`; `run258.py` → `core_results.json`; `fig258.py` → plots |

Simulated core: linear, ≈18 Hz per µA of expo current; triangle ±2 V at every pitch.
258C clone mapping is by value from the EMS BOM rev 3.0: verify against the EMS schematic.
