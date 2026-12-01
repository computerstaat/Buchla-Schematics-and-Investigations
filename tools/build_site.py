"""Generates the static pages of buchla-documentation (GitHub Pages, no build step needed after this)."""
import html, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

def page(path, title, body, depth, cur=''):
    up = '../' * depth
    nav = [('Home', up + 'index.html', 'home'), ('246 schematics', up + '246/index.html', '246'),
           ('246 documents', up + '246/docs.html', '246d'), ('296 schematics', up + '296/index.html', '296')]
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
<img alt="" draggable="false"><div class="cap"></div></div></div><script src="../assets/viewer.js"></script>'''

# ---------- home ----------
home = '''<main class="wrap"><h2>Buchla module documentation</h2>
<p class="lede">Clean, complete redraws of original Buchla & Associates schematics, with theory of operation, clone PCB mapping and bench-debug records,
made while building and repairing the modules. Each schematic can be zoomed and panned in the browser or downloaded as PDF.</p>
<div class="cards">
<a class="card" href="246/index.html"><img src="246/schematics/246_pulser_full.svg" alt="246 pulser schematic"><div><b>245/246 Sequential Voltage Source</b>
<p>Pulser (B2460-2A) and sequencer (B2460-1A): full redraws, how-it-works documents, simulation, and the pulser debug record.</p></div></a>
<a class="card" href="296/index.html"><img src="296/sheets/sheet1.svg" alt="296 filter card schematic"><div><b>296 Programmable Spectral Processor</b>
<p>SAModular 296s build: seven-sheet schematic set covering the filter cards, per-band values, control cards, main board and trimmer map.</p></div></a>
</div>
<h3>Conventions</h3>
<p class="lede">Original designators are kept on every redraw. Clone (modern PCB) part numbers are given in the title blocks and documents.
Red flags are named nets: the same name means connected. Sections marked "inferred" or "verify" were not traced pin-by-pin.</p></main>
<footer>Redraws for study, building and repair. Original designs © Buchla & Associates. Source scans: Dave Brown (modularsynthesis.com).</footer>'''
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
page('246/index.html', 'Buchla 245/246 schematics', viewer(g246, dl246), 1, '246')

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
page('246/docs.html', 'Buchla 245/246 documents', docs, 1, '246d')

# ---------- 296 viewer ----------
t296 = [('0', 'Overview', 'signal flow, conventions, status'), ('1', 'Filter card', 'dual band, 8 identical cards'),
        ('2', 'Per-band values', 'all 16 bands + tuning targets'), ('3', 'Card 4', 'program CV generator, comb & atten'),
        ('4', 'Card 7', 'input drivers, LED drivers, programmed outs'), ('5', 'Main board', 'power entry, slot pin map, panel I/O'),
        ('6', 'Trimmer map', 'calibration, as the cards stand')]
g296 = [('Schematic set (Rev 2, final)', [(f'sheet{n}', f'sheets/sheet{n}.svg', f'Sheet {n} · {a}', b, f'296s schematic set, sheet {n}: {a} ({b}).') for n, a, b in t296])]
page('296/index.html', 'Buchla 296 schematics', viewer(g296, [('Schematic set PDF (7 sheets)', '296s_schematic_set.pdf')]), 1, '296')
print('ok')
