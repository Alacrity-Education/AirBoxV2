#!/usr/bin/env python3
"""Crosstalk / supply-noise case on the whole routed board: I2C, the 74HC164 LED shift register (data, clock, outputs,
supply), the switching regulators (switch nodes + outputs) and the MCU GPIO traces that run near them.

    python3 case_xtalk.py [name=xtalk20]        (KiCad python; reads ../../airbox.kicad_pcb)
    python3 build_board.py xtalk20 20 4 --netsfile=xtalk20_nets.txt    then  tools/g2e.sh xtalk20 -g

Writes <name>_nets.txt (nets refined to the 20 um mesh) and <name>_case.json, read by sim_pi.py --case=<file>:
  ports     lumped port at a pad, from the pad's copper layer to the nearest ground plane (F.Cu pad -> GND1, B.Cu pad
            -> GND2); role 'aggressor' (gets its own excitation run) or 'victim' (terminated 50 ohm, observed)
  elements  the board's passives in the FDTD model across their two pads: resistors as R, inductors as L, LEDs as R
            (on, ~10 ohm dynamic), capacitors as their mounting ESL (a short above ~10 MHz; a lumped C would put
            microsecond RC time constants into a femtosecond time step)
  dumps     which aggressor runs get the curl-H (return current) planes and at which frequencies
"""
import json, math, os, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__)); WT = os.path.dirname(os.path.dirname(HERE))
NAME = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('name=')), 'xtalk20')
B = pcbnew.LoadBoard(f'{WT}/airbox.kicad_pcb')
FP = {f.GetReference(): f for f in B.Footprints()}
def pads_of(net): return sorted(f'{f.GetReference()}.{p.GetNumber()}' for f in B.Footprints() for p in f.Pads() if p.GetNetname() == net)
def net_of(pad):
    r, n = pad.split('.'); return next(p.GetNetname() for p in FP[r].Pads() if p.GetNumber() == n)

# ---- aggressors (each one excitation run) ----
AGG = [
    # group, name, pad
    ('i2c', 'SCL@U1', 'U1.50'), ('i2c', 'SDA@U1', 'U1.49'),
    ('sr', 'LED_CLK@U1', 'U1.58'), ('sr', 'LED_MOSI@U1', 'U1.59'),
    ('sr', 'Q0@U6', 'U6.3'), ('sr', 'Q1@U6', 'U6.4'), ('sr', 'Q2@U6', 'U6.5'),
    ('sr', 'Q3@U6', 'U6.6'), ('sr', 'Q4@U6', 'U6.10'), ('sr', 'Q5@U6', 'U6.11'),
    ('sr_supply', 'VCC@U6', 'U6.14'),
    ('reg', 'U3_SW1', 'L1.1'), ('reg', 'U3_SW2', 'L1.2'), ('reg', 'U3_SYS', 'L7.1'),
    ('reg', 'U10_L1', None), ('reg', 'U10_L2', None), ('reg', 'U10_VOUT', None),
    ('reg', 'U2_SW', 'L2.1'), ('reg', 'U2_VOUT', 'C32.2'),
]
# regulator pads by net (inductor pads sit on the switch node; outputs at the first output capacitor)
def first_pad(net, prefer=('L', 'C')):
    ps = pads_of(net)
    for pre in prefer:
        for p in ps:
            if p.startswith(pre) and p.split('.')[0][1:].isdigit(): return p
    return ps[0]
fix = {'U3_SW1': first_pad('Net-(U3-SW1)', ('L',)), 'U3_SW2': first_pad('Net-(U3-SW2)', ('L',)),
       'U3_SYS': first_pad('Net-(U3-SYS)', ('L',)), 'U10_L1': first_pad('Net-(U10-L1)', ('L',)),
       'U10_L2': first_pad('Net-(U10-L2)', ('L',)), 'U10_VOUT': 'C42.1' if net_of('C42.1') == '+3V3' else 'C42.2',
       'U2_SW': first_pad('Net-(U2-SW)', ('L',)), 'U2_VOUT': 'C32.2' if net_of('C32.2') == 'Net-(J8-Pin_2)' else 'C32.1'}
AGG = [(g, n, fix.get(n, p)) for g, n, p in AGG]

# ---- victims: receiver ends of the aggressor lines + MCU GPIO nets near the regulators (both ends) ----
VIC = [('i2c', 'SCL@IC1', 'IC1.3'), ('i2c', 'SCL@J9', 'J9.4'), ('i2c', 'SCL@U3', 'U3.14'),
       ('i2c', 'SDA@IC1', 'IC1.2'), ('i2c', 'SDA@J9', 'J9.3'), ('i2c', 'SDA@U3', 'U3.15'),
       ('sr', 'LED_CLK@U6', 'U6.8'), ('sr', 'LED_MOSI@U6', 'U6.1')]
GPIO_NEAR = ['BTN1', 'BTN2', 'BTNCASE', 'FLASH_SCK', 'FLASH_MOSI', 'FLASH_MISO', 'FLASH_CS', 'BRIDGE_SLPZ',
             'Net-(J5-SWCLK{slash}TCK)', 'Net-(J5-SWDIO{slash}TMS)', 'Net-(J5-~{RESET})', 'SENSOR-POWER', 'BQ_INT']
for net in GPIO_NEAR:
    ps = [p for p in pads_of(net) if not p.startswith(('R', 'C'))]
    if not ps: continue
    u1 = [p for p in ps if p.startswith('U1.')]
    far = [p for p in ps if not p.startswith('U1.')]
    short = net.replace('Net-(', '').replace(')', '').replace('{slash}', '/').replace('~{RESET}', 'RESET')
    for p in (u1[:1] + far[:1]): VIC.append(('gpio', f'{short}@{p.split(".")[0]}', p))

# ---- passives in the model ----
ELEM = []
for r, f in sorted(FP.items()):
    pd = [p for p in f.Pads() if p.GetNumber() in ('1', '2')]
    if len(pd) != 2 or r.startswith(('J', 'U', 'IC', 'Q', 'ANT', 'TUNE', 'JP')): continue
    v = f.GetValue().strip()
    kind = r.rstrip('0123456789')
    if v.upper() in ('DNI', 'DNP') or kind not in ('R', 'C', 'L', 'D'): continue
    def num(s):   # '2.4pF', '4.7u', '6.04k', '0R', '0.3', '200K', '1k', '22' -> float (SI)
        import re
        m = re.fullmatch(r'\s*([0-9]*\.?[0-9]+)\s*([pnuµmkKMR]?)\s*([0-9]*)\s*(?:F|H|Ω|ohm)?\s*', s)
        if not m: raise ValueError(s)
        mul = {'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'µ': 1e-6, 'm': 1e-3, 'k': 1e3, 'K': 1e3, 'M': 1e6, 'R': 1, '': 1}[m.group(2)]
        x = m.group(1) + ('.' + m.group(3) if m.group(3) else '')     # 4k7 style
        return float(x) * mul
    try: val = num(v)
    except ValueError: val = None
    size = '0603' if '1608' in f.GetFPIDAsString() else '0402' if '1005' in f.GetFPIDAsString() else '0603'
    if kind == 'R': ELEM.append(dict(ref=r, kind='R', value=max(val or 0.05, 0.05), note=v))
    elif kind == 'L': ELEM.append(dict(ref=r, kind='L', value=val, note=v))
    elif kind == 'D': ELEM.append(dict(ref=r, kind='R', value=10.0, note='LED, on: ~10 ohm dynamic'))
    elif kind == 'C':
        if val is not None and val < 1e-9: ELEM.append(dict(ref=r, kind='C', value=val, note=v))   # small caps stay C (short RC)
        else: ELEM.append(dict(ref=r, kind='L', value=0.6e-9 if size == '0603' else 0.4e-9, note=f'{v}: mounting ESL only'))

ports = [dict(name=n, pad=p, net=net_of(p), role='aggressor', group=g) for g, n, p in AGG] + \
        [dict(name=n, pad=p, net=net_of(p), role='victim', group=g) for g, n, p in VIC]
DUMP_F = [1e6, 3e6, 10e6, 30e6, 100e6, 300e6, 1e9]
case = dict(name=NAME, board='airbox.kicad_pcb', ports=ports, elements=ELEM,
            excite=[p['name'] for p in ports if p['role'] == 'aggressor'],
            dumps=dict(runs=[p['name'] for p in ports if p['role'] == 'aggressor' and p['group'] in ('i2c', 'sr', 'sr_supply')],
                       freqs=DUMP_F),
            band=[1e6, 1e9])
nets = sorted({p['net'] for p in ports} | {'SCL', 'SDA', 'LED_CLK', 'LED_MOSI', '+3V3', 'VSYS', 'Net-(U3-SYS)',
              'Net-(U3-SW1)', 'Net-(U3-SW2)', 'Net-(U10-L1)', 'Net-(U10-L2)', 'Net-(U2-SW)', 'Net-(J8-Pin_2)'}
             | {net_of(f'R{i}.1') for i in range(34, 40)} | {net_of(f'R{i}.2') for i in range(34, 40)} | set(GPIO_NEAR))
open(f'{HERE}/{NAME}_nets.txt', 'w').write('\n'.join(nets) + '\n')
json.dump(case, open(f'{HERE}/{NAME}_case.json', 'w'), indent=1)
na = sum(p['role'] == 'aggressor' for p in ports)
print(f'{NAME}: {len(ports)} ports ({na} aggressors, {len(ports) - na} victims), {len(ELEM)} passives, {len(nets)} refined nets')
for p in ports: print(f'  {p["role"][:3]} {p["group"]:9s} {p["name"]:22s} {p["pad"]:8s} {p["net"]}')
print('  elements:', ', '.join(f'{e["ref"]}={e["kind"]}' for e in ELEM))
