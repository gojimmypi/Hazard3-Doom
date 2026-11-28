#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Resolve ECP5 sweep clocks from Yosys connectivity, then read routed timing.

Clock roles come from PLL configuration/output ports and the oscillator.
Wire names are aliases of Yosys bit IDs, not clock identifiers. All ECP5
profiles use the same PLL discovery, independent of FPGA part and flattened
cell names. LiteDRAM adds its own clock domains when required by the design.
"""

import argparse
from decimal import Decimal
import json
import re
import sys
from pathlib import Path


DEFAULT_SYSTEM_MHZ = {
    'ulx3s-12f': 40,
    'ulx3s-45f': 40,
    'ulx3s-85f': 25,
    'ulx4m-ld-85f': 40,
}
BOARDS = tuple(DEFAULT_SYSTEM_MHZ)
LITEDRAM_MIN_FMAX_MHZ = Decimal('60.01')
FMAX = re.compile(
    r"^(?:Info|Warning):\s+Max frequency for clock\s+'([^']+)':\s+"
    r"([0-9]+(?:\.[0-9]+)?) MHz\s+\((PASS|FAIL) at "
    r"([0-9]+(?:\.[0-9]+)?) MHz\)\s*$"
)


def one(values, description):
    if len(values) != 1:
        raise ValueError(f"{description}: expected one, found {len(values)}")
    return values[0]


def bit(bits, description):
    value = one(bits, description)
    if type(value) is not int:
        raise ValueError(f"{description}: not a connected signal")
    return value


# Known PLL configurations from pll_25_40.v, pll_25_50.v,
# pll_25_25_125.v, pll_25_50_250.v and the generated LiteDRAM cores.
# Fields: CLKI_DIV, CLKFB_DIV, CLKOP_DIV, FEEDBK_PATH.
# These describe RTL clock generators, not particular boards or FPGA parts.
SYSTEM_PLLS = {
    40: (5, 8, 12, 'CLKOP'),
    50: (1, 2, 12, 'CLKOP'),
}
VIDEO_PLLS = {
    25: (1, 5, 4, 'CLKOP'),
    50: (1, 10, 2, 'CLKOP'),
}
LITEDRAM_PLL = (1, 24, 5, 'INT_OS2')


def pll_signature(name, cell):
    try:
        params = cell['parameters']
        return (
            int(params['CLKI_DIV'], 2),
            int(params['CLKFB_DIV'], 2),
            int(params['CLKOP_DIV'], 2),
            params['FEEDBK_PATH'],
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError(f'{name}: invalid EHXPLLL divider/feedback parameters: {error}') from error


def cell_port(cells, name, port):
    return bit(cells[name]['connections'][port], f'{name}.{port}')


def select_pll(signatures, description, expected):
    matches = [name for name, signature in signatures.items() if signature == expected]
    return one(matches, f'{description} {expected}')


def require_pll_reference(cells, name, oscillator):
    if cell_port(cells, name, 'CLKI') != oscillator:
        raise ValueError(f'{name}: PLL input is not connected to the oscillator')
    if cells[name]['parameters']['FEEDBK_PATH'] == 'CLKOP':
        if cell_port(cells, name, 'CLKFB') != cell_port(cells, name, 'CLKOP'):
            raise ValueError(f'{name}: PLL feedback is not connected to CLKOP')


def require_pll_divider(cells, name, parameter, expected):
    actual = int(cells[name]['parameters'][parameter], 2)
    if actual != expected:
        raise ValueError(f'{name}: {parameter}={actual}, expected {expected}')


def clock_buffer_output(cells, cell_type, input_port, output_port, source):
    """Follow a known clock primitive using connected bit IDs, not names."""
    matches = [name for name, cell in cells.items()
               if cell['type'] == cell_type
               and cell['connections'].get(input_port) == [source]]
    name = one(matches, f'{cell_type} connected to clock bit {source}')
    return cell_port(cells, name, output_port)


def discover_litedram_clocks(cells, signatures, oscillator):
    """Follow the generated LiteDRAM clock tree used by SERV and VexRiscv."""
    pll = select_pll(signatures, 'LiteDRAM PLL', LITEDRAM_PLL)
    require_pll_reference(cells, pll, oscillator)
    require_pll_divider(cells, pll, 'CLKOS_DIV', 24)
    require_pll_divider(cells, pll, 'CLKOS2_DIV', 1)

    # The PLL's 120 MHz CLKOP goes through the edge-clock bridge and
    # synchronizer before the divide-by-two user clock. CLKOS is 25 MHz.
    source = cell_port(cells, pll, 'CLKOP')
    bridge = clock_buffer_output(cells, 'ECLKBRIDGECS', 'CLK0', 'ECSOUT', source)
    synchronized = clock_buffer_output(cells, 'ECLKSYNCB', 'ECLKI', 'ECLKO', bridge)
    dividers = [name for name, cell in cells.items() if cell['type'] == 'CLKDIVF']
    divider = one(dividers, 'LiteDRAM CLKDIVF')
    if cells[divider]['parameters']['DIV'] != '2.0':
        raise ValueError(f'{divider}: expected CLKDIVF DIV=2.0')
    if cell_port(cells, divider, 'CLKI') != synchronized:
        raise ValueError(f'{divider}: not connected to LiteDRAM edge clock')
    print(f'  LiteDRAM clock divider: {divider}', file=sys.stderr)
    return cell_port(cells, divider, 'CDIVX'), cell_port(cells, pll, 'CLKOS')


def discover(netlist, board, sys_mhz):
    expected = physical_constraints(board, sys_mhz)
    top = one([
        module for module in netlist['modules'].values()
        if int(module.get('attributes', {}).get('top', '0'), 2)
    ], 'top module')
    nets = top['netnames']
    cells = top['cells']
    oscillator = bit(top['ports']['clk_osc']['bits'], 'oscillator input')
    signatures = {name: pll_signature(name, cell) for name, cell in cells.items()
                  if cell['type'] == 'EHXPLLL'}
    for name, signature in signatures.items():
        print(f'  ECP5 PLL {name}: {signature}', file=sys.stderr)

    # The selected RTL profile determines which domains must exist. The
    # same generator can be used on any supported ECP5 family or speed grade.
    has_litedram = 'litedram_user' in expected
    expected_pll_count = 1  # Video PLL.
    if sys_mhz != 25:
        expected_pll_count += 1
    if has_litedram:
        expected_pll_count += 1
    if len(signatures) != expected_pll_count:
        raise ValueError(f'{board} {sys_mhz} MHz profile: expected '
                         f'{expected_pll_count} PLLs, found {len(signatures)}')

    if sys_mhz == 25:
        system = oscillator
    else:
        system_pll = select_pll(signatures, 'System PLL', SYSTEM_PLLS[sys_mhz])
        require_pll_reference(cells, system_pll, oscillator)
        system = cell_port(cells, system_pll, 'CLKOP')

    video_pll = select_pll(signatures, 'Video PLL', VIDEO_PLLS[expected['video']])
    require_pll_reference(cells, video_pll, oscillator)
    # TMDS is five times the pixel clock, using two outputs of one PLL.
    video_divider = VIDEO_PLLS[expected['video']][2] * 5
    require_pll_divider(cells, video_pll, 'CLKOS_DIV', video_divider)

    # Preserve the established report/CSV column order for the shell callers.
    roles = {'sys': system}
    if has_litedram:
        dram_user, dram_init = discover_litedram_clocks(cells, signatures, oscillator)
        roles['litedram_user'] = dram_user
    roles['video'] = cell_port(cells, video_pll, 'CLKOS')
    roles['tmds'] = cell_port(cells, video_pll, 'CLKOP')
    if has_litedram:
        roles['init'] = dram_init
    if len(set(roles.values())) != len(roles):
        raise ValueError(f'required clock roles share a bit: {roles}')

    aliases = {}
    for role, signal in roles.items():
        names = sorted(name for name, net in nets.items()
                       if net['bits'] == [signal])
        if not names:
            raise ValueError(f'{role}: no scalar aliases for bit {signal}')
        aliases[role] = names
    return aliases


def physical_constraints(board, sys_mhz):
    """Nominal physical clocks, independent of Fmax qualification overrides."""
    if board not in BOARDS:
        raise ValueError(f'unsupported board: {board}')
    allowed = (DEFAULT_SYSTEM_MHZ[board],) if board in ('ulx3s-12f', 'ulx3s-45f') else (25, 40, 50)
    if sys_mhz not in allowed:
        raise ValueError(f'{board}: unsupported system clock {sys_mhz} MHz')
    pixel = 25 if board == 'ulx3s-85f' else 50
    targets = {'sys': sys_mhz, 'video': pixel, 'tmds': pixel * 5}
    if board == 'ulx4m-ld-85f':
        targets.update(litedram_user=60, init=25)
    return targets


def minimum_fmax(board, sys_mhz):
    """Board qualification floors, distinct from physical constraints."""
    targets = physical_constraints(board, sys_mhz)
    if board == 'ulx4m-ld-85f':
        targets['litedram_user'] = LITEDRAM_MIN_FMAX_MHZ
    return targets


def routed_report(log, aliases, expected):
    if set(aliases) != set(expected):
        raise ValueError('clock mapping and physical constraints disagree')
    # Do not accidentally use the placement Fmax when the routed report is
    # absent. Both router implementations must emit the routing completion
    # marker; an unsupported log format must fail closed.
    marker = 'Info: Routing complete.'
    if marker not in log:
        raise ValueError('missing routing completion marker')
    final = log.rsplit(marker, 1)[1]
    if 'Info: Program finished normally.' not in final:
        raise ValueError('missing normal completion marker after routing')
    final = final.split('Info: Program finished normally.', 1)[0]
    reports = {}
    for line in final.splitlines():
        if 'Max frequency for clock' not in line:
            continue
        match = FMAX.fullmatch(line)
        if not match:
            raise ValueError(f'unrecognized Fmax line: {line}')
        name, mhz, status, target = match.groups()
        if name in reports:
            raise ValueError(f'duplicate routed Fmax for {name}')
        reports[name] = (mhz, status, target)

    results = {}
    used = set()
    for role, names in aliases.items():
        # nextpnr may insert a global buffer and/or input IO buffer.
        # Match complete names literally, never by substring or regex.
        candidates = {prefix + name + suffix for name in names
                      for prefix in ('', '$glbnet$')
                      for suffix in ('', '$TRELLIS_IO_IN')}
        matches = sorted(candidates.intersection(reports))
        if len(matches) != 1:
            raise ValueError(f'{role}: expected one routed clock, found {matches}; '
                             f'netlist aliases={names}; reported={sorted(reports)}')
        name = matches[0]
        if name in used:
            raise ValueError(f'{role}: clock {name} already mapped to another role')
        used.add(name)
        mhz, status, target = reports[name]
        # nextpnr rounds period-derived frequencies to two decimal places;
        # 60.01 MHz is the existing LiteDRAM qualification threshold, not
        # a separate physical PLL setting. Allow one displayed centi-MHz.
        if abs(Decimal(target) - Decimal(str(expected[role]))) > Decimal('0.01'):
            raise ValueError(f'{role}: unexpected clock constraint {target} MHz; '
                             f'expected {expected[role]} MHz (±0.01 MHz)')
        results[role] = (name, mhz, status, target)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    profile = sub.add_parser('profile', help='print nominal and minimum Fmax MHz for each clock')
    profile.add_argument('board', choices=BOARDS)
    profile.add_argument('sys_mhz', type=int, nargs='?')
    mapping = sub.add_parser('discover')
    mapping.add_argument('netlist', type=Path)
    mapping.add_argument('board', choices=BOARDS)
    mapping.add_argument('sys_mhz', type=int, choices=(25, 40, 50))
    report = sub.add_parser('read')
    report.add_argument('mapping', help='JSON returned by discover')
    report.add_argument('log', type=Path)
    report.add_argument('board', choices=BOARDS)
    report.add_argument('sys_mhz', type=int, choices=(25, 40, 50))
    args = parser.parse_args()
    try:
        if args.command == 'profile':
            sys_mhz = args.sys_mhz if args.sys_mhz is not None else DEFAULT_SYSTEM_MHZ[args.board]
            physical = physical_constraints(args.board, sys_mhz)
            floors = minimum_fmax(args.board, sys_mhz)
            # Stable whitespace-separated rows: role, physical MHz, minimum Fmax MHz.
            for role, nominal in physical.items():
                print(f'{role} {nominal} {floors[role]:.2f}')
        elif args.command == 'discover':
            aliases = discover(json.loads(args.netlist.read_text()), args.board, args.sys_mhz)
            print('Discovered Yosys clock aliases:', file=sys.stderr)
            for role, names in aliases.items():
                print(f'  {role}:', file=sys.stderr)
                for name in names:
                    print(f'    {name}', file=sys.stderr)
            print(json.dumps(aliases, separators=(',', ':')))
        else:
            results = routed_report(args.log.read_text(errors='replace'), json.loads(args.mapping),
                                    physical_constraints(args.board, args.sys_mhz))
            print('Matched nextpnr clocks:', file=sys.stderr)
            for role, (name, mhz, status, target) in results.items():
                print(f'  {role:14}: {name}', file=sys.stderr)
                print(f'                  Fmax={mhz} MHz, constraint={target} MHz, {status}',
                      file=sys.stderr)
            # Fixed order is the role insertion order produced by discover.
            print(' '.join(mhz for _, mhz, _, _ in results.values()),
                  ' '.join(status for _, _, status, _ in results.values()))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f'ERROR: ECP5 clock discovery/report: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
