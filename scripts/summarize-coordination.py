#!/usr/bin/env python3
"""Aggregate a private Pi session without exporting content, paths, or arguments."""
import argparse
from collections import Counter
from datetime import datetime
import json

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('session')
parser.add_argument('--start', default='2026-12-13T14:21:58.620Z')
parser.add_argument('--end', default='2026-12-13T14:37:35.563Z')
args = parser.parse_args()
parse_time = lambda value: datetime.fromisoformat(value.replace('Z', '+00:00'))
start, end = parse_time(args.start), parse_time(args.end)
with open(args.session) as source:
    rows = [json.loads(line) for line in source if line.strip()]
rows = [row for row in rows if row.get('timestamp') and
        start <= parse_time(row['timestamp']) <= end]
messages = [row['message'] for row in rows if row.get('type') == 'message']
assistants = [m for m in messages if m.get('role') == 'assistant']
compactions = [r for r in rows if r.get('type') == 'compaction']
keys = ('input', 'output', 'cacheRead', 'cacheWrite', 'totalTokens')
def usage(records):
    return {key: sum(r.get('usage', {}).get(key, 0) for r in records) for key in keys}
print(json.dumps({
    'start_utc': args.start, 'end_utc': args.end,
    'elapsed_seconds': (end - start).total_seconds(),
    'assistant_records': len(assistants),
    'tool_attempts': dict(Counter(c['name'] for m in assistants
                                  for c in m.get('content', [])
                                  if c.get('type') == 'toolCall')),
    'tool_result_errors': sum(m.get('isError', False) for m in messages
                              if m.get('role') == 'toolResult'),
    'stop_reasons': dict(Counter(m.get('stopReason') for m in assistants)),
    'compaction_entries': len(compactions),
    'assistant_usage': usage(assistants),
    'compaction_usage': usage(compactions),
}, indent=2))
