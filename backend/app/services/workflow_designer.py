from __future__ import annotations
from typing import Any

ALLOWED_TYPES = {'start','approval','condition','parallel_gateway','notification','timer','action','end'}


def validate_graph(graph: dict[str, Any] | None) -> dict[str, Any]:
    graph = graph or {}
    nodes = graph.get('nodes') or []
    edges = graph.get('edges') or []
    errors: list[str] = []
    warnings: list[str] = []
    ids: set[str] = set()
    for node in nodes:
        nid = str(node.get('id','')).strip()
        ntype = node.get('type')
        if not nid: errors.append('Node id is required')
        elif nid in ids: errors.append(f'Duplicate node id: {nid}')
        ids.add(nid)
        if ntype not in ALLOWED_TYPES: errors.append(f'Unsupported node type: {ntype}')
    node_ids = {str(n.get('id')) for n in nodes}
    for edge in edges:
        if str(edge.get('source')) not in node_ids: errors.append('Edge source does not exist')
        if str(edge.get('target')) not in node_ids: errors.append('Edge target does not exist')
    starts = [n for n in nodes if n.get('type') == 'start']
    ends = [n for n in nodes if n.get('type') == 'end']
    if len(starts) != 1: errors.append('Graph must contain exactly one Start node')
    if not ends: errors.append('Graph must contain at least one End node')
    outgoing = {str(e.get('source')) for e in edges}
    incoming = {str(e.get('target')) for e in edges}
    for node in nodes:
        nid = str(node.get('id'))
        if node.get('type') != 'end' and nid not in outgoing: warnings.append(f'Node has no outgoing edge: {nid}')
        if node.get('type') != 'start' and nid not in incoming: warnings.append(f'Node has no incoming edge: {nid}')
    return {'valid': not errors, 'errors': errors, 'warnings': warnings, 'nodes': len(nodes), 'edges': len(edges)}


def normalize_graph(graph: dict[str, Any] | None) -> dict[str, Any]:
    graph = graph or {}
    result = {'nodes': [], 'edges': [], 'viewport': graph.get('viewport', {'x': 0, 'y': 0, 'zoom': 1})}
    for i, node in enumerate(graph.get('nodes') or []):
        item = dict(node)
        item['id'] = str(item.get('id') or f'node-{i+1}')
        item['type'] = item.get('type') if item.get('type') in ALLOWED_TYPES else 'action'
        item['label'] = item.get('label') or item['type'].replace('_',' ').title()
        item['x'] = float(item.get('x', 80 + (i % 4) * 220))
        item['y'] = float(item.get('y', 80 + (i // 4) * 140))
        item['config'] = item.get('config') or {}
        result['nodes'].append(item)
    result['edges'] = [{'id': str(e.get('id') or f"edge-{i+1}"), 'source': str(e.get('source')), 'target': str(e.get('target')), 'label': e.get('label','')} for i,e in enumerate(graph.get('edges') or [])]
    return result
