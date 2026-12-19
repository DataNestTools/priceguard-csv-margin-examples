"""DataNest Tools | PriceGuard example. Offline unless --live is supplied."""
import argparse
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ENDPOINT = 'https://api.apify.com/v2/actors/GXG53Yebh7BX4UI6T/run-sync-get-dataset-items'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=Path, help='Previous sku,price,currency CSV')
    parser.add_argument('--after', type=Path, help='Current CSV with optional retail column')
    parser.add_argument('--control', action='store_true', help='Use $40 retail in the demo')
    parser.add_argument('--live', action='store_true', help='Send CSVs to the paid Apify Actor')
    args = parser.parse_args()
    if bool(args.before) != bool(args.after) or (args.before and args.control):
        parser.error('Supply both CSV files together, or use the demo without files.')
    retail = 40 if args.control else 36
    payload = dict(before='sku,price,currency\n005,25,USD',
                   after=f'sku,price,currency,retail\n005,26,USD,{retail}',
                   threshold=10, marginFloor=30)
    if args.before:
        for key in ('before', 'after'):
            text = getattr(args, key).read_text(encoding='utf-8-sig').strip()
            if not text or len(text) > 1000000:
                parser.error('Each file must contain 1 to 1,000,000 characters.')
            payload[key] = text
    if not args.live:
        if args.before:
            print('Offline preview. No upload. Characters per file:',
                  {key: len(payload[key]) for key in ('before', 'after')})
        else:
            print(json.dumps(payload, indent=2))
            print('Expected output (illustration only):', '[]' if args.control else
                  'SKU 005, LOW_MARGIN, 27.7778%, minimum retail 37.15 USD')
        return
    token = os.environ.get('APIFY_TOKEN')
    if not token:
        parser.error('Set APIFY_TOKEN privately. Never commit credentials.')
    req = Request(ENDPOINT, data=json.dumps(payload).encode(), headers={
        'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
    try:
        with urlopen(req, timeout=310) as response:
            rows = json.load(response)
    except HTTPError as exc:
        raise SystemExit(f'HTTP {exc.code}. Check Apify runs before retrying.') from None
    except (URLError, TimeoutError, ValueError):
        raise SystemExit('No confirmed result. Check Apify runs before retrying.') from None
    print(json.dumps(rows, indent=2))


if __name__ == '__main__':
    main()
