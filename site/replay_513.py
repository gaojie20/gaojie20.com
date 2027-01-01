"""Reproduce the 22- and 23-length sensitivity analysis from public timings."""
import csv
from decimal import Decimal
from pathlib import Path

files = Path(__file__).resolve().parent / 'public/assets/files'
with (files / 'hw03-threshold.csv').open(encoding='utf-8-sig', newline='') as src:
    rows = list(csv.DictReader(src))
assert len({int(r['n']) for r in rows}) == len(rows) == 26

def latency(row, threshold):
    route = 'F' if int(row['n']) >= threshold else 'W'
    return sum(Decimal(row[f'{route}{i}_first_s']) for i in (1, 2)) / 2

results = []
for cap, count in [(512, 22), (513, 23)]:
    cases = [r for r in rows if int(r['n']) <= cap]
    assert len(cases) == count and max(int(r['n']) for r in cases) == cap
    # cap + 1 also covers the all-Windows case.
    totals = {t: sum(latency(r, t) for r in cases) for t in range(1, cap + 2)}
    best = min(totals.values())
    assert [t for t, v in totals.items() if v == best] == list(range(113, 128))
    for t, total in totals.items():
        delta = (total - best) * 1000 / count
        results.append([count, cap, t, f'{total:.7f}', f'{delta:.6f}'])
    print(count, 'lengths, 128 vs minimum (ms/case)', (totals[128] - best) * 1000 / count)

with (files / 'hw03-replay-513.csv').open('w', newline='', encoding='utf-8') as out:
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['lengths', 'cap_tokens', 'threshold_tokens', 'total_first_s', 'excess_ms_per_case'])
    writer.writerows(results)
