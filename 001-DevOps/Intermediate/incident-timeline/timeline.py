"""Normalize logs, Kubernetes events, OTLP traces and deployment records to evidence."""
import argparse, datetime, html, json, pathlib

def timestamp(value):
    if isinstance(value, bool):
        raise ValueError('invalid timestamp')
    if isinstance(value, int) or (isinstance(value, str) and value.isdigit()):
        return datetime.datetime.fromtimestamp(int(value) / 1000000000.0, datetime.timezone.utc)
    t = datetime.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    if t.tzinfo is None:
        raise ValueError('timestamp lacks timezone')
    return t.astimezone(datetime.timezone.utc)

def normalize(data, source, reference):
    output = []

    def add(time, service, event, trace_id=''):
        output.append({'timestamp': timestamp(time).isoformat(), 'source': source, 'service': str(service), 'event': str(event), 'trace_id': trace_id or '', 'evidence': reference})
    if source == 'traces':
        for resource in data.get('resourceSpans', []):
            attrs = {a['key']: a['value'].get('stringValue', '') for a in resource.get('resource', {}).get('attributes', [])}
            for scope in resource.get('scopeSpans', []):
                for span in scope.get('spans', []):
                    duration = (int(span['endTimeUnixNano']) - int(span['startTimeUnixNano'])) / 1000000000.0
                    if duration < 0:
                        raise ValueError('span ends before it starts')
                    add(span['startTimeUnixNano'], attrs.get('service.name', 'unknown'), f"{span['name']} duration={duration:.6f}s attributes={json.dumps(span.get('attributes', []), sort_keys=True)}", span.get('traceId', ''))
    elif source == 'events' and data.get('kind') in ('EventList', 'List'):
        for event in data.get('items', []):
            time = event.get('eventTime') or event.get('lastTimestamp') or event['metadata']['creationTimestamp']
            involved = event.get('involvedObject') or event.get('regarding', {})
            add(time, involved.get('name', 'unknown'), event.get('reason', '') + ': ' + event.get('message', event.get('note', '')))
    elif source == 'deployments' and data.get('kind') == 'DeploymentList':
        for deployment in data['items']:
            meta = deployment['metadata']
            for condition in deployment.get('status', {}).get('conditions', []):
                if condition.get('lastUpdateTime'):
                    add(condition['lastUpdateTime'], meta['name'], f"deployment condition {condition['type']}={condition['status']}; current generation={meta.get('generation')}; images=" + ','.join((c['image'] for c in deployment['spec']['template']['spec']['containers'])))
    elif 'timestamp' in data:
        add(data['timestamp'], data.get('service', 'unknown'), data.get('event', '') + ' ' + json.dumps({k: v for (k, v) in data.items() if k not in ('timestamp', 'service', 'event')}, sort_keys=True), data.get('trace_id', ''))
    else:
        raise ValueError('unsupported record shape')
    return output

def records(path):
    text = path.read_text()
    try:
        return [(1, json.loads(text))]
    except json.JSONDecodeError:
        result = []
        for (line_number, line) in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            if not line.lstrip().startswith('{') and ' {' in line:
                line = line[line.index(' {') + 1:]
            result.append((line_number, json.loads(line)))
        return result

def build(inputs, out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=False)
    timeline = []
    gaps = []
    for (source, directory) in inputs.items():
        files = sorted((p for p in pathlib.Path(directory).rglob('*') if p.is_file() and p.suffix in ('.json', '.jsonl', '.log')))
        if not files:
            gaps.append(f'{source}: no input files')
        for file in files:
            try:
                for (line, data) in records(file):
                    try:
                        timeline.extend(normalize(data, source, str(file) + f':{line}'))
                    except (ValueError, KeyError, TypeError, AttributeError, OverflowError) as exc:
                        gaps.append(f'{file}:{line}: {exc}')
            except (ValueError, OSError, TypeError, AttributeError, OverflowError) as exc:
                gaps.append(f'{file}: {exc}')
    timeline.sort(key=lambda r: (r['timestamp'], r['source'], r['evidence']))
    (out / 'timeline.json').write_text(json.dumps(timeline, indent=2))

    def clean(value):
        text = html.escape(str(value).replace('|', '/').replace('\n', ' '), quote=False)
        for char in ('\\', '`', '[', ']', '*', '_'):
            text = text.replace(char, '\\' + char)
        return text
    lines = ['# VERIQTA incident timeline', '\nAll times UTC. Ordering shows correlation; causal claims require controlled reproduction and independent evidence.', '\n| UTC | Source | Service | Observation | Evidence |', '|---|---|---|---|---|']
    for r in timeline:
        lines.append('| ' + ' | '.join((clean(r[k]) for k in ('timestamp', 'source', 'service', 'event', 'evidence'))) + ' |')
    lines += ['\n## Evidence gaps', *['- ' + clean(g) for g in gaps]]
    (out / 'timeline.md').write_text('\n'.join(lines) + '\n')
    rows = ''.join(('<tr>' + ''.join(('<td>' + html.escape(str(r[k])) + '</td>' for k in ('timestamp', 'source', 'service', 'event', 'evidence'))) + '</tr>' for r in timeline))
    (out / 'timeline.html').write_text('''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>VERIQTA incident timeline</title><style>body{font:16px/1.6 system-ui,sans-serif;color:#172337;background:#f6f5f0;max-width:1200px;margin:auto;padding:2rem}h1{line-height:1.15}table{border-collapse:collapse;background:white;min-width:750px}th,td{padding:1rem;text-align:left;vertical-align:top;border:1px solid #bbc4ce}th{background:#172337;color:white}.table-scroll{overflow:auto}pre{white-space:pre-wrap;overflow-wrap:anywhere}</style></head><body><h1>Incident timeline</h1><p>Correlation is not proof of causation. All times UTC.</p><div class="table-scroll"><table><thead><tr><th scope="col">UTC</th><th scope="col">Source</th><th scope="col">Service</th><th scope="col">Observation</th><th scope="col">Evidence</th></tr></thead><tbody>''' + rows + '</tbody></table></div><h2>Evidence gaps</h2><pre>' + html.escape('\n'.join(gaps)) + '</pre></body></html>')
    (out / 'postmortem.md').write_text('# VERIQTA incident review\n\n## Summary\n\n## User impact and duration\n\n## Timeline\nSee [timeline](timeline.md).\n\n## Leading hypothesis and evidence\n\n## Controlled reproduction and recovery comparison\n\n## Root cause confidence and alternative explanations\n\n## Contributing factors\n\n## What went well\n\n## What did not go well\n\n## Actions\n| Action | Owner | Due date | Verification |\n|---|---|---|---|\n\n## Unresolved questions\n')
    return (timeline, gaps)
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for source in ('logs', 'events', 'traces', 'deployments'):
        p.add_argument('--' + source, required=True)
    p.add_argument('--output', required=True)
    a = p.parse_args()
    (timeline, gaps) = build({k: getattr(a, k) for k in ('logs', 'events', 'traces', 'deployments')}, a.output)
    print(json.dumps({'records': len(timeline), 'gaps': len(gaps)}))
    if not timeline:
        raise SystemExit(2)
