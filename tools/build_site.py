"""Generates the static pages of buchla-documentation (GitHub Pages, no build step needed after this)."""
import glob, html, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

def page(path, title, body, depth, cur=''):
    up = '../' * depth
    nav = [('Home', up + 'index.html', 'home'), ('246 schematics', up + 'modules/buchla-246-sequential-voltage-source/index.html', '246'),
           ('246 documents', up + 'modules/buchla-246-sequential-voltage-source/docs.html', '246d'), ('296 schematics', up + 'modules/buchla-296-spectral-processor/index.html', '296'),
           ('296 documents', up + 'modules/buchla-296-spectral-processor/docs.html', '296d'), ('258 oscillator', up + 'modules/buchla-258-dual-oscillator/index.html', '258'), ('259 complex wave', up + 'modules/buchla-259-complex-waveform-generator/index.html', '259')]
    navh = ''.join(f'<a href="{h}"{" aria-current=page" if k == cur else ""}>{E(n)}</a>' for n, h, k in nav)
    doc = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@700&family=IBM+Plex+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/site.css"></head><body>
<header class="top"><span class="mark">BUCHLA&nbsp;DOCS</span><h1>{E(title)}</h1><nav>{navh}</nav></header>
{body}</body></html>'''
    with open(os.path.join(ROOT, path), 'w') as f: f.write(doc)

def viewer(groups, dl):
    side = ''
    first = None
    for g, items in groups:
        side += f'<h4>{E(g)}</h4>'
        for sid, src, t, sub, cap in items:
            first = first or src
            side += (f'<a class="sheet" href="#{sid}" data-id="{sid}" data-src="{E(src)}" data-title="{E(t)}" data-cap="{E(cap)}">'
                     f'{E(t)}<small>{E(sub)}</small></a>')
    side += '<h4>Downloads</h4><ul>' + ''.join(f'<li><a href="{E(h)}">{E(n)}</a></li>' for n, h in dl) + '</ul>'
    side += '<h4>Viewer</h4><ul><li>Drag to pan, scroll or pinch to zoom</li><li>Keys: + − 0, ↑ ↓ change sheet</li></ul>'
    return f'''<div class="viewer"><aside class="side">{side}</aside>
<div class="stage"><div class="tools"><button id="zout" aria-label="Zoom out">−</button><button id="zin" aria-label="Zoom in">+</button>
<button id="fit">Fit</button><a id="open" href="{E(first)}" target="_blank" rel="noopener">Open</a></div>
<img alt="" draggable="false"><div class="cap"></div></div></div><script src="../../assets/viewer.js"></script>'''

# ---------- 200 series KiCad redraws: every modules/ folder with a kicad/ folder ----------
def kicad_modules():
    for d in sorted(glob.glob(os.path.join(ROOT, 'modules', '*', 'kicad'))):
        d = os.path.dirname(d)
        lines = open(os.path.join(d, 'README.md')).read().split('\n')
        yield d, os.path.basename(d), lines[0][len('# Buchla '):], [l[2:].replace('**', '') for l in lines if l.startswith('> ')]

for d, name, title, warn in kicad_modules():
    num = name.split('-')[1]
    ls = lambda sub, *ext: sorted((f for f in os.listdir(os.path.join(d, sub)) if f.lower().endswith(ext)), key=lambda f: [int(p) if p.isdigit() else p for p in re.split(r'(\d+)', f)])
    pro, = ls('kicad', '.kicad_pro')
    names = [t for _, t in json.load(open(os.path.join(d, 'kicad', pro)))['sheets']]
    cap = ' '.join(warn) or 'Red ? marks: uncertain parts, listed on the same sheet.'
    groups = [('Schematic', [(f's{i}', 'schematics/' + f, t or title, f'Sheet {i + 1} of {len(names)}', cap)
                             for i, (f, t) in enumerate(zip(ls('schematics', '.svg'), names))])]
    scans = ls('scans', '.jpg', '.png', '.gif')
    if scans: groups.append(('Original scans', [(f'o{i}', 'scans/' + f, f'Original {i}', f, 'Original Buchla drawing, via fluxmonkey.com.') for i, f in enumerate(scans, 1)]))
    plots = ls('simulation', '.png')
    if plots: groups.append(('Simulation', [(f'p{i}', 'simulation/' + f, f[:-4].replace('_', ' ').capitalize(), 'ngspice', 'Simulated from the KiCad netlist. Not measured on a real module.') for i, f in enumerate(plots, 1)]))
    dl = [('Schematic PDF', f'schematics/{num}_Full_Schematic.pdf'), ('How it works (PDF)', f'docs/{num}_How_It_Works.pdf'),
          ('KiCad files (GitHub)', f'https://github.com/computerstaat/Buchla-Schematics-and-Investigations/tree/main/modules/{name}/kicad')]
    dl += [(f'Original scan: {f}', 'scans/' + f) for f in ls('scans', '.pdf')]
    page(f'modules/{name}/index.html', f'Buchla {title}', viewer(groups, dl), 2)
kicad_list = ''.join(f'<a href="modules/{n}/index.html"><b>{E(t)}</b><span>{len(glob.glob(d + "/schematics/*.svg"))} sheets</span></a>\n'.replace('>1 sheets<', '>1 sheet<')
                     for d, n, t, _ in kicad_modules())

# ---------- home ----------
home = '''<main class="wrap"><h2>Buchla module documentation</h2>
<p class="lede">Clean, complete redraws of original Buchla & Associates schematics, with theory of operation, clone PCB mapping and bench-debug records,
made while building and repairing the modules. Each schematic can be zoomed and panned in the browser or downloaded as PDF.</p>
<div class="cards">
<a class="card" href="modules/buchla-246-sequential-voltage-source/index.html"><img src="modules/buchla-246-sequential-voltage-source/schematics/246_pulser_full.svg" alt="246 pulser schematic"><div><b>245/246 Sequential Voltage Source</b>
<p>Pulser (B2460-2A) and sequencer (B2460-1A): full redraws, how-it-works documents, simulation, and the pulser debug record.</p></div></a>
<a class="card" href="modules/buchla-296-spectral-processor/index.html"><img src="modules/buchla-296-spectral-processor/schematics/sheet1.svg" alt="296 filter card schematic"><div><b>296 Programmable Spectral Processor</b>
<p>SAModular 296s build: seven-sheet schematic set, how-it-works document with filter and window calculations, calibration and bench record.</p></div></a>
<a class="card" href="modules/buchla-258-dual-oscillator/index.html"><img src="modules/buchla-258-dual-oscillator/schematics/258_oscillator_full.svg" alt="258 oscillator schematic"><div><b>258 Dual Oscillator</b>
<p>B2580C complete redraw, how-it-works with expo and core calculations, core simulation, calibration and EMS 258C mapping.</p></div></a>

<a class="card" href="modules/buchla-259-complex-waveform-generator/index.html"><img src="modules/buchla-259-complex-waveform-generator/schematics/259_sheet3_symmetry_timbre.svg" alt="259 schematic"><div><b>259 Complex Waveform Generator</b>
<p>B2590-1A to 4A complete redraws (4 sheets), how-it-works covering both oscillators, symmetry, the five-stage timbre folder, order and modulator, plus a folder simulation.</p></div></a>
</div>
<h3>200 series KiCad redraws</h3>
<p class="lede">KiCad projects drawn from the original scans, each with an explanation and a simulation. Uncertain parts have a red ? on the sheet.
None of these have been measured on a real module.</p>
<div class="doclist">
''' + kicad_list + '''</div>
<h3>Conventions</h3>
<p class="lede">Original designators are kept on every redraw. Clone (modern PCB) part numbers are given in the title blocks and documents.
Red flags are named nets: the same name means connected. Sections marked "inferred" or "verify" were not traced pin-by-pin.</p></main>
<footer>Redraws for study, building and repair. Original designs © Buchla & Associates. Source scans: Dave Brown (modularsynthesis.com) and fluxmonkey.com.</footer>'''
page('index.html', 'Buchla module documentation', home, 0, 'home')

# ---------- 246 viewer ----------
g246 = [('Full schematics', [
    ('pulser', 'schematics/246_pulser_full.svg', 'Pulser · Part 2', 'B2460-2A complete redraw', 'Pulser (clock): expo period, ×2 ramp buffer, reset one-shot, pulse-length comparator, start/stop logic. Original designators.'),
    ('sequencer', 'schematics/246_sequencer_full.svg', 'Sequencer · Part 1', 'B2460-1A complete redraw', 'Sequencer: stage 1, typical stage, stage 16, address decoder, advance input and row buffers A–D.')]),
    ('Original scans', [
    ('scan-pulser', 'scans/B2460-2A_pulser.jpg', 'Pulser scan', 'B2460-2A, 10-29-70', 'Original Buchla drawing (scan by Dave Brown).'),
    ('scan-sequencer', 'scans/B2460-1A_sequencer.jpg', 'Sequencer scan', 'B2460-1A, 10-27-70', 'Original Buchla drawing (scan by Dave Brown).')]),
    ('Simulation', [('sim', 'simulation/pulser_sim_waveforms.png', 'Pulser waveforms', 'Python transient simulation', 'Simulated pulser, 1970 values with +24 V present. Code in /246/simulation.')])]
dl246 = [('Full schematics PDF (2 sheets, 11×17)', 'schematics/246_Full_Schematic.pdf'),
         ('Pulser: how it works (PDF)', 'docs/246_Pulser_How_It_Works.pdf'),
         ('Sequencer: how it works (PDF)', 'docs/246_Sequencer_How_It_Works.pdf'), ('All documents', 'docs.html')]
page('modules/buchla-246-sequential-voltage-source/index.html', 'Buchla 245/246 schematics', viewer(g246, dl246), 2, '246')

# ---------- 246 docs ----------
docs = f'''<main class="wrap"><h2>245/246 documents</h2>
<p class="lede">Theory of operation, expected voltages, clone PCB mapping and the record of the pulser repair.</p>
<div class="doclist">
<a href="schematics/246_Full_Schematic.pdf"><b>Full schematics, pulser + sequencer</b><span>PDF · 2 sheets 11×17</span></a>
<a href="docs/246_Pulser_How_It_Works.pdf"><b>Pulser: how it works</b><span>PDF · 10 pages</span></a>
<a href="docs/246_Sequencer_How_It_Works.pdf"><b>Sequencer: how it works</b><span>PDF · 6 pages</span></a>
<a href="docs/246_Pulser_Block_Diagrams.pdf"><b>Pulser block diagrams (overview)</b><span>PDF</span></a>
<a href="docs/246_Sequencer_Block_Diagrams.pdf"><b>Sequencer block diagrams (overview)</b><span>PDF</span></a>
<a href="simulation/spice.py"><b>Simulator source (spice.py, pulser.py, simfig.py)</b><span>Python</span></a>
</div>
<h3>Pulser repair summary</h3>
<p class="lede">Symptom: no pulse. Root cause: a solder bridge on PCB1 header PLD1 between pin 1 (expo base) and the pin below it, holding the expo base at ≈9 V so the timing capacitor never drained.
The full debug record is in section 10 of the pulser how-it-works PDF.</p></main>
<footer>Readings are against 0 V at the PCB2 power header.</footer>'''
page('modules/buchla-246-sequential-voltage-source/docs.html', 'Buchla 245/246 documents', docs, 2, '246d')

# ---------- 296 viewer ----------
t296 = [('0', 'Overview', 'signal flow, conventions, status'), ('1', 'Filter card', 'dual band, 8 identical cards'),
        ('2', 'Per-band values', 'all 16 bands + tuning targets'), ('3', 'Card 4', 'program CV generator, comb & atten'),
        ('4', 'Card 7', 'input drivers, LED drivers, programmed outs'), ('5', 'Main board', 'power entry, slot pin map, panel I/O'),
        ('6', 'Trimmer map', 'calibration, as the cards stand')]
g296 = [('Schematic set (Rev 2, final)', [(f'sheet{n}', f'schematics/sheet{n}.svg', f'Sheet {n} · {a}', b, f'296s schematic set, sheet {n}: {a} ({b}).') for n, a, b in t296]),
        ('Analysis', [('bands', 'analysis/band_responses.png', 'Band responses', 'calculated from sheet 2', 'Bands 2–16, three MFB stages each, trims at the tuning-chart targets.'),
                      ('oneband', 'analysis/one_band.png', 'One band, three stages', '1 kHz band', 'How the three stagger-tuned stages add up.'),
                      ('window', 'analysis/window_map.png', 'Program window', 'which bands open', 'Bands opened by PROG CV1 / CV2, from the sheet 2 thresholds.')])]
page('modules/buchla-296-spectral-processor/index.html', 'Buchla 296 schematics', viewer(g296, [('Schematic set PDF (7 sheets)', 'schematics/296s_schematic_set.pdf'), ('How it works (PDF)', 'docs/296_How_It_Works.pdf'), ('All documents', 'docs.html')]), 2, '296')
d296 = '''<main class="wrap"><h2>296 documents</h2>
<p class="lede">SAModular 296s build: schematics, theory of operation with calculations, calibration and the bench record.</p>
<div class="doclist">
<a href="schematics/296s_schematic_set.pdf"><b>Schematic set, Rev 2 (final)</b><span>PDF · 7 sheets</span></a>
<a href="docs/296_How_It_Works.pdf"><b>How it works</b><span>PDF · 14 pages</span></a>
<a href="analysis/analysis_296.py"><b>Filter and program-window calculations</b><span>Python</span></a>
<a href="analysis/band_table.json"><b>Calculated trim settings, Q and gain per stage</b><span>JSON</span></a>
</div>
<h3>Findings from the calculations</h3>
<p class="lede">All 45 filter trimmers land mid-travel (177–666 Ω of 1k) at their tuning-chart frequencies, so the sheet 2 values and the tuning chart agree.
The card 4 program CV generator does not add up as drawn (PROG CV1 + CV2 would be constant at about 8.7 V, so no band would open): one connection on sheet 3,
the comparator sense or D4 needs verifying on the board. This matches the open fault "Frequency and Width have no effect". Details in section 6 of the PDF.</p></main>
<footer>Calculations use ideal op-amps and nominal values.</footer>'''
page('modules/buchla-296-spectral-processor/docs.html', 'Buchla 296 documents', d296, 2, '296d')
print('ok')

g258 = [('Schematic', [('osc', 'schematics/258_oscillator_full.svg', '258 oscillator', 'B2580C complete redraw', 'One oscillator channel (the 258 has two). Original designators; 258C mapping in the title block.'),
                       ('scan', 'scans/B2580C_258_oscillator_9-3-73.jpg', 'Original scan', 'B2580C, 9-3-73', 'Buchla drawing, rotated upright (courtesy Magnus Danielson).')]),
        ('Simulation', [('core', 'simulation/core_waveforms.png', 'Core waveforms', 'triangle, threshold, square', 'Simulated triangle core at 100 µA expo current.'),
                        ('fi', 'simulation/f_vs_I.png', 'Frequency vs current', '18 Hz per µA', 'The core is linear; the expo converter provides the exponential law.')])]
page('modules/buchla-258-dual-oscillator/index.html', 'Buchla 258 schematic', viewer(g258, [('Schematic PDF (11×17)', 'schematics/258_Full_Schematic.pdf'), ('How it works (PDF)', 'docs/258_How_It_Works.pdf'), ('Simulation code', 'simulation/core258.py')]), 2, '258')

g259 = [('Schematics', [('s1', 'schematics/259_sheet1_modulation_oscillator.svg', 'Sheet 1 · Modulation oscillator', 'B2590-1A redraw', 'Expo Q1, core, waveform select, auto-tune logic.'),
                        ('s2', 'schematics/259_sheet2_principal_oscillator.svg', 'Sheet 2 · Principal oscillator', 'B2590-2A redraw', 'Expo Q5, core, linear FM / index vactrol, sine shaper.'),
                        ('s3', 'schematics/259_sheet3_symmetry_timbre.svg', 'Sheet 3 · Symmetry + timbre', 'B2590-3A redraw', 'Symmetry servo, timbre vactrols, IC36–40 wavefolder, ±6 V.'),
                        ('s4', 'schematics/259_sheet4_order_modulator.svg', 'Sheet 4 · Order + modulator', 'B2590-4A redraw', 'Order crossfade (vactrols E/F), a.m. and index (G/H), final out.')]),
        ('Original scans', [('o%d' % i, 'scans/' + f, 'Original sheet %d' % i, 'Buchla B2590-%dA, rev 11/78' % i, 'Scan rotated upright.') for i, f in enumerate(['B2590-1A_modulation_oscillator.png', 'B2590-2A_principal_oscillator.png', 'B2590-3A_symmetry_timbre.png', 'B2590-4A_order_modulator.png'], 1)]),
        ('Simulation', [('ft', 'simulation/fold_transfer.png', 'Folder transfer curve', 'fold259.py', 'Five alternating breakpoints at 0.58, 1.74, 2.89, 3.94, 5.28 V.'),
                        ('fw', 'simulation/fold_waves.png', 'Folder waveforms', 'fold259.py', 'Sine at 1, 3 and 6 V peak on the fold bus.')])]
page('modules/buchla-259-complex-waveform-generator/index.html', 'Buchla 259 schematics', viewer(g259, [('Schematic PDF (4 sheets)', 'schematics/259_Full_Schematic.pdf'), ('How it works (PDF)', 'docs/259_How_It_Works.pdf'), ('Folder simulation', 'simulation/fold259.py')]), 2, '259')
