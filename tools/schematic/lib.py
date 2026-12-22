# Shared by the build_*.py scripts: thin wrappers round the pcbcraft schematic commands.
import os, subprocess, json, shlex, sys
import parts
HW = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hw'))
S = HW + '/hubcraft.kicad_sch'
def run(args, quiet=False):
    r = subprocess.run(['pcbcraft', 'schematic'] + args, capture_output=True, text=True, cwd=HW)
    out = (r.stdout + r.stderr).strip().splitlines()
    keep = [l for l in out if not l.startswith('wrote ') and not (quiet and l.startswith('check'))]
    return r.returncode, keep
def add(sym, ref, at, value=None, fp=None, rot=None, mirror=None, fields=(), f=S):
    a = ['add', f, sym, '--ref', ref, '--at', at]
    if value: a += ['--value', value]
    if fp: a += ['--footprint', fp]
    if rot: a += ['--rot', str(rot)]
    if mirror: a += ['--mirror', mirror]
    fields, dnp = parts.buy(value, fp, fields)
    for k in fields: a += ['--field', k]
    if dnp: a += ['--dnp']
    rc, out = run(a, quiet=True)
    print(ref, rc, ' | '.join(l for l in out if not l.startswith('check'))[:200])
def pins(ref, f=S):
    r = subprocess.run(['pcbcraft', 'schematic', 'pins', f, ref, '--json'], capture_output=True, text=True, cwd=HW)
    return json.loads(r.stdout)
def showpins(*refs, f=S):
    for ref in refs:
        print(ref + ': ' + ' '.join(f"{p['number']}:{p['name']}@{p['x']},{p['y']}{p['out'][0]}" for p in pins(ref, f)))
def connect(*pinlist, net=None, how=None, via=(), f=S):
    a = ['connect', f] + list(pinlist)
    if net: a += ['--net', net]
    if how: a += ['--as', how]
    for v in via: a += ['--via', v]
    rc, out = run(a, quiet=True)
    print('connect', ' '.join(pinlist), net or '', rc, ' | '.join(l for l in out if not l.startswith('check'))[:260])
R = 'Resistor_SMD:R_0402_1005Metric'; C = 'Capacitor_SMD:C_0402_1005Metric'
