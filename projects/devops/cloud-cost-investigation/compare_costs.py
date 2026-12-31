"""Compare two periods of sample USD cost records using daily averages."""
import argparse
import csv
import datetime
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


def compare(rows, start, split, end):
    start, split, end = map(datetime.date.fromisoformat, (start, split, end))
    if not start < split < end:
        raise ValueError('Require start < split < end; end dates are exclusive.')
    if not isinstance(rows, list) or not rows:
        raise ValueError('Supply a nonempty list of daily USD cost records.')
    days = ((split - start).days, (end - split).days)
    totals = {}
    for row in rows:
        date = datetime.date.fromisoformat(row['date'])
        key = (row['service'], row['owner'])
        if not all(isinstance(value, str) and value.strip() for value in key):
            raise ValueError('Each record needs a service and owner.')
        amount = Decimal(str(row['usd']))
        if not amount.is_finite():
            raise ValueError('Cost amounts must be finite.')
        if not start <= date < end:
            continue
        totals.setdefault(key, [Decimal(0), Decimal(0)])[int(date >= split)] += amount
    if not totals:
        raise ValueError('No records fall inside the requested periods.')
    result = []
    for (service, owner), (before, after) in totals.items():
        baseline, recent = before / days[0], after / days[1]
        increase = recent - baseline
        percent = increase / baseline * 100 if baseline > 0 else None
        result.append(dict(service=service, owner=owner, baseline_per_day=baseline,
                           recent_per_day=recent, increase_per_day=increase, percent=percent,
                           flag=increase >= Decimal('1') and (percent is None or percent >= 50)))
    return sorted(result, key=lambda row: (-row['increase_per_day'], row['service'], row['owner']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('records', type=Path)
    parser.add_argument('--start', required=True)
    parser.add_argument('--split', required=True)
    parser.add_argument('--end', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        rows = json.loads(args.records.read_text())
        report = compare(rows, args.start, args.split, args.end)
        args.output.mkdir(parents=True, exist_ok=False)
        fields = list(report[0])
        with (args.output / 'ranking.csv').open('w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            for row in report:
                writer.writerow({key: ("'" + value if isinstance(value, str) and value[:1] in '=+-@' else value) for key, value in row.items()})
        before = sum((row['baseline_per_day'] for row in report), Decimal(0))
        after = sum((row['recent_per_day'] for row in report), Decimal(0))
        lines = ['# Cost investigation',
                 f'\nPeriods: [{args.start}, {args.split}) and [{args.split}, {args.end}).',
                 f'\nDaily total: USD {before:.2f} to USD {after:.2f}.',
                 '\nMissing records contribute zero. Confirm export coverage before interpreting a report.',
                 '\nReview flags use an illustrative increase of at least USD 1 per day and at least 50 percent, or a nonpositive baseline.',
                 '\nA ranking identifies where to investigate. It does not establish a cause or authorize a resource change.',
                 '\n## Ranked contributors']
        for row in report:
            name = (row['service'] + ' / ' + row['owner']).replace('\n', ' ').replace('<', '&lt;').replace('>', '&gt;')
            lines.append(f"- {name}: USD {row['baseline_per_day']:.2f}/day to USD {row['recent_per_day']:.2f}/day; increase USD {row['increase_per_day']:.2f}/day; review flag: {row['flag']}.")
        lines += ['\n## Investigation notes', '\nRecord observations, missing evidence, ownership and the next question to answer.']
        (args.output / 'report.md').write_text('\n'.join(lines) + '\n')
    except (OSError, ValueError, KeyError, TypeError, InvalidOperation) as error:
        parser.exit(1, f'Cannot create report: {error}\n')
    print(args.output / 'report.md')


if __name__ == '__main__':
    main()
