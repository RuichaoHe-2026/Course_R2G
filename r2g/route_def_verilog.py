"""Exact Route DEF connectivity -> Verilog, independently checked by Yosys.

No synthesis, remapping, timing estimation or topology contraction is done.
Raw DEF names are retained for SPEF matching. The round-trip check compares
instance masters and electrical endpoint groups (not arbitrary alias names).
"""
from __future__ import annotations

from collections import defaultdict
import importlib.util
from pathlib import Path
import re

from sta_arc_features import named_blocks, attribute
from sta_slew_quality import file_sha256

ROOT = Path(__file__).resolve().parent
REVISION = 'route_def_exact_verilog_roundtrip_v3_def_bus_escaping'


def identifier(name):
    if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_$]*', name):
        return name
    if not name or any(c.isspace() for c in name) or '\\' in name:
        raise ValueError(f'Unsupported Verilog identifier {name!r}')
    return '\\' + name + ' '


def load_base():
    spec = importlib.util.spec_from_file_location('route_def_roundtrip_base', ROOT / '01_build_base_graph.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def library_interfaces(libs):
    cells = {}
    for path in libs:
        text = re.sub(r'/\*.*?\*/|//[^\n]*', '', Path(path).read_text(), flags=re.S)
        types = {}
        for name, body in named_blocks(text, 'type'):
            first, last = attribute(body, 'bit_from'), attribute(body, 'bit_to')
            if first and last:
                a, b = int(first), int(last)
                types[name] = list(range(a, b + (1 if b >= a else -1), 1 if b >= a else -1))
        for name, body in named_blocks(text, 'cell'):
            pins = {p: attribute(content, 'direction').upper() for p, content in named_blocks(body, 'pin')}
            buses = {}
            for bus, content in named_blocks(body, 'bus'):
                indices = types.get(attribute(content, 'bus_type'))
                if not indices:
                    raise ValueError(f'Unknown bus range: {name}/{bus}')
                buses[bus] = indices
                for i in indices:
                    pins[f'{bus}[{i}]'] = attribute(content, 'direction').upper()
                pins.pop(bus, None)
            cells[name.upper()] = dict(pins=pins, buses=buses)
    return cells


def export_route_verilog(route_def: Path, destination: Path, libs: list[Path], top: str) -> dict:
    base = load_base()
    normal = base.canonical_name
    # This parser instance is private: retain raw / separators for STA/SPEF names.
    base.canonical_name = lambda name: str(name or '').replace('\\', '').strip()
    gates, nets, ports = base.parse_def_logical(route_def, [r'^(?:FILL|TAPCELL|DECAP|ENDCAP)'])
    power_ports = set()
    for entry in base.iter_def_entries(route_def, 'PINS'):
        if re.search(r'\+\s*USE\s+(?:POWER|GROUND)\b', entry, re.I):
            power_ports.add(base.canonical_name(entry.split()[1]))
    ports = [port for port in ports if port['iopin_name'] not in power_ports]
    base.canonical_name = normal
    interfaces = library_interfaces(libs)
    pin_nets = defaultdict(dict)
    for net, connections in nets.items():
        for instance, pin in connections:
            if pin in pin_nets[instance] and pin_nets[instance][pin] != net:
                raise ValueError(f'DEF pin connects to two nets: {instance}/{pin}')
            pin_nets[instance][pin] = net
    port_names = {p['iopin_name'] for p in ports}
    if len(port_names) != len(ports):
        raise ValueError('Duplicate DEF ports')
    wires = set(nets) | {p['net_name'] for p in ports if p['net_name']}
    # SPEF distinguishes actual vector bits from escaped scalar names containing
    # brackets. Recreate real Verilog buses, including nonzero declared ranges.
    all_names = wires | port_names
    vector_members = set()
    # DEF explicitly escapes brackets in literal flattened scalar names such as
    # core.reg\[4\]. Those MUST remain escaped Verilog scalars for SPEF lookup.
    for section in ('NETS', 'PINS'):
        for entry in base.iter_def_entries(route_def, section):
            raw_name = entry.split()[1]
            if '\\[' not in raw_name and '\\]' not in raw_name:
                name = raw_name.replace('\\', '')
                if re.fullmatch(r'.+\[-?\d+\]', name):
                    vector_members.add(name)
    vectors = defaultdict(set)
    for name in vector_members:
        match = re.fullmatch(r'(.+)\[(-?\d+)\]', name)
        if match:
            vectors[match[1]].add(int(match[2]))
    if set(vectors) & all_names:
        raise ValueError('Ambiguous scalar/vector base name in Route DEF')

    def ref(name):
        match = re.fullmatch(r'(.+)\[(-?\d+)\]', name)
        return identifier(match[1]) + f'[{match[2]}]' if match and name in vector_members else identifier(name)

    port_groups = defaultdict(list)
    for p in ports:
        match = re.fullmatch(r'(.+)\[(-?\d+)\]', p['iopin_name'])
        port_groups[match[1] if match and p['iopin_name'] in vector_members else p['iopin_name']].append(p)
    lines = ['// Exact Route DEF connectivity; no geometry or delay is embedded.',
             f'module {identifier(top)} (' + ', '.join(identifier(p) for p in port_groups) + ');']
    for name, group in port_groups.items():
        direction = group[0]['direction'].lower()
        if direction not in ('input', 'output', 'inout'):
            raise ValueError(f'Unsupported DEF port direction: {group[0]}')
        if any(p['direction'].lower() != direction for p in group):
            raise ValueError('Mixed direction in one DEF port vector')
        declaration = ''
        if name in vectors:
            indices = {int(re.fullmatch(r'.+\[(-?\d+)\]', p['iopin_name'])[1]) for p in group}
            if indices != set(range(min(indices), max(indices) + 1)):
                raise ValueError('Noncontiguous top-level port bus cannot be guessed')
            declaration = f'[{max(indices)}:{min(indices)}] '
        lines.append(f'  {direction} {declaration}{identifier(name)};')
    dummy_names = set()
    declared_vectors = set(port_groups) & set(vectors)
    for net in sorted(wires - port_names):
        match = re.fullmatch(r'(.+)\[(-?\d+)\]', net)
        if match and net in vector_members:
            name = match[1]
            if name not in declared_vectors:
                indices = vectors[name]
                lines.append(f'  wire [{max(indices)}:{min(indices)}] {identifier(name)};')
                declared_vectors.add(name)
        else:
            lines.append(f'  wire {identifier(net)};')
    for p in ports:
        port, net = p['iopin_name'], p['net_name']
        if net and port != net:
            left, right = (net, port) if p['direction'] == 'INPUT' else (port, net)
            lines.append(f'  assign {ref(left)} = {ref(right)};')
    expected_groups = defaultdict(set)
    for p in ports:
        if p['net_name']:
            expected_groups[p['net_name']].add(('io_pin', normal(p['iopin_name'])))
    connected_endpoints = set()
    for instance, master in sorted(gates.items()):
        interface = interfaces.get(master.upper())
        if interface is None:
            raise ValueError(f'Missing static Liberty for Route master {master}')
        pins, buses = interface['pins'], interface['buses']
        connections = pin_nets.get(instance, {})
        unknown = set(connections) - set(pins)
        if unknown:
            raise ValueError(f'Unknown signal pins: {instance}/{sorted(unknown)}')
        bindings, bus_bits = [], {f'{b}[{i}]' for b, indices in buses.items() for i in indices}
        for bus, indices in buses.items():
            values = []
            for i in indices:
                pin = f'{bus}[{i}]'
                net = connections.get(pin)
                if net is None:
                    net = f'__r2g_unconnected_{len(dummy_names)}'
                    while net in wires or net in port_names:
                        net += '_'
                    dummy_names.add(net)
                values.append(ref(net))
            bindings.append('.' + identifier(bus) + '({' + ', '.join(values) + '})')
        for pin, net in sorted(connections.items()):
            endpoint = ('pin', normal(instance), normal(pin))
            expected_groups[net].add(endpoint)
            connected_endpoints.add(endpoint)
            if pin not in bus_bits:
                bindings.append('.' + identifier(pin) + '(' + ref(net) + ')')
        lines.append(f'  {identifier(master)} {identifier(instance)} (' + ', '.join(bindings) + ');')
    # Declarations may follow instances in a Verilog module.
    lines.extend('  wire ' + identifier(n) + ';' for n in sorted(dummy_names))
    lines.append('endmodule')
    destination.write_text('\n'.join(lines) + '\n')
    actual_gates, actual_nets, actual_ports, stats = base.parse_synth_verilog_with_yosys(
        destination, top, libs, 'yosys', {}, {})
    expected_gates = {normal(k): v for k, v in gates.items()}
    if actual_gates != expected_gates:
        raise ValueError('Route DEF -> Verilog changed instance names/masters')
    actual_groups = defaultdict(set)
    for net, entries in actual_nets.items():
        for inst, pin in entries:
            endpoint = ('pin', inst, pin)
            if endpoint in connected_endpoints:
                actual_groups[net].add(endpoint)
    for port in actual_ports:
        actual_groups[port['net_name']].add(('io_pin', port['iopin_name']))
    if {frozenset(g) for g in expected_groups.values() if g} != {frozenset(g) for g in actual_groups.values() if g}:
        raise ValueError('Route DEF -> Verilog changed electrical endpoint groups')
    return dict(schema=REVISION, exporter_sha256=file_sha256(Path(__file__)), source_def=str(route_def),
                source_sha256=file_sha256(route_def), verilog_sha256=file_sha256(destination),
                instance_count=len(gates), port_count=len(ports), net_count=len(nets),
                connected_signal_pin_count=len(connected_endpoints),
                independent_yosys_connectivity_check='PASS', synthesis_rerun=False,
                route_rc_source='original_same_sample_SPEF', yosys_parser=stats['parser'])
