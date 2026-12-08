#!/usr/bin/env python3
"""8085 code disassembled in Z80 syntax (z80dasm), to 8085 mnemonics for
asl.

    python3 py/z80to8085.py IN.asm OUT.asm [IN2.asm OUT2.asm ...]

Only the code part of each line changes; labels, `equ`, `org` and
comments stay. Instructions are those the 8080 has (z80dasm decodes
them like any Z80 code); an instruction only the Z80 has (`jr`, `djnz`,
`exx`, IX, `ex af,af'`...) stops the translation: in 8085 code it means
bytes z80dasm took for code that are data, or the 8085's own opcodes
(SIM 30H, RIM 20H, and the undocumented 08H, 10H, 18H, 28H, 38H, CBH,
D9H, DDH, EDH, FDH), to declare as data in its blocks file.

`defb 030h` and `defb 020h` whose comment says SIM or RIM become `sim`
and `rim`; `defb`, `defw`, `defm`, `defs` become `db`, `dw`, `db` and
`db N dup (0)`. Operands are kept as written (character literals,
symbols, numbers). An instruction is indented, or follows its label on
the same line. Check the result with
roundtrip.py: a translation slip shows as a differing byte.
"""
import re
import sys

R8 = {'a': 'a', 'b': 'b', 'c': 'c', 'd': 'd', 'e': 'e', 'h': 'h', 'l': 'l',
      '(hl)': 'm'}
RP = {'bc': 'b', 'de': 'd', 'hl': 'h', 'sp': 'sp'}
PP = {'bc': 'b', 'de': 'd', 'hl': 'h', 'af': 'psw'}
CC = {'nz': 'nz', 'z': 'z', 'nc': 'nc', 'c': 'c', 'po': 'po', 'pe': 'pe',
      'p': 'p', 'm': 'm'}
ALU = {'add': ('add', 'adi'), 'adc': ('adc', 'aci'), 'sub': ('sub', 'sui'),
       'sbc': ('sbb', 'sbi'), 'and': ('ana', 'ani'), 'xor': ('xra', 'xri'),
       'or': ('ora', 'ori'), 'cp': ('cmp', 'cpi')}
SIMPLE = {'rlca': 'rlc', 'rrca': 'rrc', 'rla': 'ral', 'rra': 'rar',
          'scf': 'stc', 'ccf': 'cmc', 'cpl': 'cma', 'ei': 'ei', 'di': 'di',
          'ret': 'ret', 'halt': 'hlt', 'nop': 'nop', 'daa': 'daa'}


def mem(x):
    m = re.fullmatch(r'\((.+)\)', x)
    return m.group(1) if m else None


def tr(op, args):
    a = [x.strip() for x in args.split(',')] if args.strip() else []
    if op in SIMPLE and not a:
        return SIMPLE[op], ''
    if op == 'ld':
        d, s = a
        if d in R8 and s in R8:
            return 'mov', '%s,%s' % (R8[d], R8[s])
        if d in R8 and mem(s) is None:
            return 'mvi', '%s,%s' % (R8[d], s)
        if d in RP and mem(s) is None and s not in RP:
            return 'lxi', '%s,%s' % (RP[d], s)
        if d == 'sp' and s == 'hl':
            return 'sphl', ''
        if d == 'a' and s in ('(bc)', '(de)'):
            return 'ldax', RP[mem(s)]
        if s == 'a' and d in ('(bc)', '(de)'):
            return 'stax', RP[mem(d)]
        if d == 'a' and mem(s):
            return 'lda', mem(s)
        if s == 'a' and mem(d):
            return 'sta', mem(d)
        if d == 'hl' and mem(s):
            return 'lhld', mem(s)
        if s == 'hl' and mem(d):
            return 'shld', mem(d)
    if op in ('jp', 'call'):
        base = 'jmp' if op == 'jp' else 'call'
        if len(a) == 1:
            if op == 'jp' and a[0] == '(hl)':
                return 'pchl', ''
            return base, a[0]
        return ('j' if op == 'jp' else 'c') + CC[a[0]], a[1]
    if op == 'ret' and len(a) == 1:
        return 'r' + CC[a[0]], ''
    if op in ('inc', 'dec'):
        x = a[0]
        if x in R8:
            return ('inr' if op == 'inc' else 'dcr'), R8[x]
        if x in RP:
            return ('inx' if op == 'inc' else 'dcx'), RP[x]
    if op in ('push', 'pop'):
        return op, PP[a[0]]
    if op in ALU:
        if op in ('add', 'adc', 'sbc') and len(a) == 2 and a[0] == 'a':
            a = a[1:]
        if op == 'add' and len(a) == 2 and a[0] == 'hl':
            return 'dad', RP[a[1]]
        x = a[-1]
        reg, imm = ALU[op]
        return (reg, R8[x]) if x in R8 else (imm, x)
    if op == 'out' and a[1] == 'a':
        return 'out', mem(a[0])
    if op == 'in' and a[0] == 'a':
        return 'in', mem(a[1])
    if op == 'ex':
        if a == ['de', 'hl']:
            return 'xchg', ''
        if a == ['(sp)', 'hl']:
            return 'xthl', ''
    if op == 'rst':
        return 'rst', str(int(a[0].rstrip('h'), 16) // 8)
    raise SystemExit('cannot translate: %s %s' % (op, args))


def line(s):
    code, sep, comment = s.partition(';')
    m = re.match(r'^(\s+|[A-Za-z_.][\w.]*:\s+)([a-z]+)\b(.*)$', code)
    if not m or m.group(2) in ('org', 'equ'):
        return s
    ind, op, rest = m.groups()
    args = rest.strip()
    if op == 'defb':
        if args.lower() in ('030h', '30h') and 'SIM' in comment:
            new = 'sim'
        elif args.lower() in ('020h', '20h') and 'RIM' in comment:
            new = 'rim'
        else:
            new = 'db\t' + args
    elif op == 'defw':
        new = 'dw\t' + args
    elif op == 'defm':
        new = 'db\t' + args
    elif op == 'defs':
        new = 'db\t%s dup (0)' % args
    else:
        o, x = tr(op, args)
        new = o + ('\t' + x if x else '')
    width = len(code.rstrip('\n')) if sep else 0
    out = ind + new
    if sep:
        pad = max(width - len(out.expandtabs(8)), 1)
        out = out + ' ' * pad + ';' + comment
    return out if out.endswith('\n') else out + ('\n' if s.endswith('\n') else '')


def translate(text):
    """A whole source, translated."""
    return ''.join(line(s) for s in text.splitlines(True))


if __name__ == '__main__':
    if len(sys.argv) < 3 or len(sys.argv) % 2 == 0:
        sys.exit(__doc__.split('\n\n')[1])
    for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
        with open(src) as f:
            text = f.read()
        with open(dst, 'w') as g:
            g.write(translate(text))
