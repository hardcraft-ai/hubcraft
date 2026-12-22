# Helpers for building a block sheet with pcbcraft, one command at a time.
import os, json, uuid, shutil, subprocess
import lib, parts
from lib import run
R = lib.R; C = lib.C
B = lib.HW + '/blocks'
class Sheet:
    def __init__(self, name, title, paper='A3'):
        d = B + '/' + name
        os.makedirs(d, exist_ok=True)
        self.f = d + '/' + name + '.kicad_sch'
        for ext in ('.kicad_sch', '.kicad_pro', '.kicad_prl'):
            p = d + '/' + name + ext
            if os.path.exists(p): os.remove(p)
        shutil.copy(lib.HW + '/schematic-style.json', d + '/schematic-style.json')
        open(d + '/sym-lib-table', 'w').write('(sym_lib_table\n  (version 7)\n  (lib (name "hubcraft")(type "KiCad")(uri "${KIPRJMOD}/../../hubcraft.kicad_sym")(options "")(descr "HubCraft\'s own symbols, drawn by tools/library.py"))\n)\n')
        open(d + '/fp-lib-table', 'w').write('(fp_lib_table\n  (version 7)\n  (lib (name "hubcraft")(type "KiCad")(uri "${KIPRJMOD}/../../hubcraft.pretty")(options "")(descr "HubCraft\'s own footprints, drawn by tools/library.py"))\n)\n')
        print(run(['new', self.f, '--title', title, '--paper', paper])[1][:1])
        self.q = []; self.pc = {}; self.bad = 0
    def add(self, sym, ref, x, y, value=None, fp=None, rot=None, mirror=None, fields=()):
        a = ['add', self.f, sym, '--ref', ref, '--at', f'{round(x,2)},{round(y,2)}']
        if value: a += ['--value', value]
        if fp: a += ['--footprint', fp]
        if rot: a += ['--rot', str(rot)]
        if mirror: a += ['--mirror', mirror]
        fields, dnp = parts.buy(value, fp, fields)
        for k in fields: a += ['--field', k]
        if dnp: a += ['--dnp']
        rc, out = run(a, quiet=True)
        if rc: self.bad += 1; print('ADD', ref, rc, out[:2])
        self.pc.pop(ref, None)
    def pins(self, ref):
        if ref not in self.pc:
            r = subprocess.run(['pcbcraft', 'schematic', 'pins', self.f, ref, '--json'], capture_output=True, text=True)
            self.pc[ref] = json.loads(r.stdout)
        return self.pc[ref]
    def pin(self, ref, num):
        for p in self.pins(ref):
            if str(p['number']) == str(num): return p
        raise KeyError(ref + '.' + str(num))
    def hier(self, name, shape, x, y, ang):
        self.q.append((name, shape, round(x, 2), round(y, 2), ang))
    def pin_port(self, ref, num, name, shape='passive', stub=5.08):
        p = self.pin(ref, num); d = p['out'][0]
        dx, dy, ang = {'l': (-stub, 0, 180), 'r': (stub, 0, 0), 'u': (0, -stub, 90), 'd': (0, stub, 270)}[d]
        self.hier(name, shape, p['x'] + dx, p['y'] + dy, ang)
        return (f'{ref}.{num}', name)
    def flush(self):
        s = open(self.f).read(); txt = ''
        for name, shape, x, y, ang in self.q:
            just = 'right' if ang in (180, 270) else 'left'
            txt += f'\t(hierarchical_label "{name}"\n\t\t(shape {shape})\n\t\t(at {x} {y} {ang})\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify {just})\n\t\t)\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
        i = s.rfind('(sheet_instances')
        if i < 0: i = s.rfind(')')
        i = s.rfind('\n', 0, i) + 1
        open(self.f, 'w').write(s[:i] + txt + s[i:]); self.q = []
    def K(self, *pins, net=None, how=None, via=(), show=False):
        a = ['connect', self.f] + list(pins)
        if net: a += ['--net', net]
        if how: a += ['--as', how]
        for x, y in via: a += ['--via', f'{round(x,2)},{round(y,2)}']
        rc, out = run(a, quiet=True)
        o = ' | '.join(l for l in out if not l.startswith('check'))
        if rc or show or 'note' in o or 'cross' in o:
            if rc: self.bad += 1
            print('K', ' '.join(pins), net or '', rc, o[:300])
    def cmd(self, *a, show=True):
        rc, out = run([a[0], self.f] + list(a[1:]), quiet=True)
        if rc: self.bad += 1
        if show or rc: print(a[0], rc, ' | '.join(out)[:500])
    def nc(self, *pins): self.cmd('noconnect', *pins, show=False)
    def hang(self, refs): self.cmd('move', *[r + '+0,2.54' for r in refs], show=False); [self.pc.pop(r, None) for r in refs]
    def finish(self):
        self.cmd('tidy', show=False)
        rc, out = run(['check', self.f])
        print('\n'.join(l for l in out if 'Hierarchical' not in l and 'not driven' not in l and 'Label connected to only one' not in l)[:6000])
        print('failed commands:', self.bad)
