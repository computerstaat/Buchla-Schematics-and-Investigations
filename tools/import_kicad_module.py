"""Copy KiCad module folders into modules/: python3 tools/import_kicad_module.py <folder> [<folder> ...]
Gives the SVG sheets plain names in sheet order (Windows cannot check out names with a colon) and adds
the page link and any safety warning to the README. Run tools/build_site.py afterwards."""
import glob, json, os, re, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://computerstaat.github.io/Buchla-Schematics-and-Investigations/modules/'
MAINS = '**Danger, mains voltage.** The mains switch, fuse and transformer primaries carry voltage that can kill. Do not open or build this part unless you are qualified to.'
TOUCH = '**Safety.** The player touches this circuit. Use a supply that is safely isolated from the mains.'
SAFETY = {'215A': MAINS, '215E': MAINS, '216': TOUCH, '217': TOUCH, '218': TOUCH,
          '276': '**Safety.** This module is not isolated from the mains supply. Never connect electrodes on a person to it directly. '
                 'Brain waves must come from an amplifier that is battery powered or medically isolated.'}

for src in map(os.path.abspath, sys.argv[1:]):
    name = os.path.basename(src)
    num = name.split('-')[1]
    dst = os.path.join(ROOT, 'modules', name)
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', '*-backups', '*.kicad_prl'))

    sch = os.path.join(dst, 'schematics')
    left = {f for f in os.listdir(sch) if f.endswith('.svg')}
    sheets = json.load(open(glob.glob(dst + '/kicad/*.kicad_pro')[0]))['sheets']
    for i, (_, title) in enumerate(sheets):
        base = f'buchla-{num}' + (f'-{title}' if title else '')
        old = base + '.svg'
        if old not in left:
            old, = [f for f in left if title and f.startswith(base)]
        left.remove(old)
        slug = re.sub(r'[^a-z0-9]+', '_', (title or 'overview').lower()).strip('_')
        os.rename(os.path.join(sch, old), os.path.join(sch, f'{num}_{i:02d}_{slug}.svg'))
    assert not left, (name, left)

    path = os.path.join(dst, 'README.md')
    head, body = open(path).read().split('\n', 1)
    head = head.replace(f'{num} Buchla {num}', num).replace(f'{num} {num}', num)
    note = SAFETY.get(num)
    body = f'\n**Browse:** {SITE}{name}/\n' + (f'\n> {note}\n' if note else '') + body
    open(path, 'w').write(head + '\n' + body)
    print(name)
