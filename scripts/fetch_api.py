#!/usr/bin/env python3
"""Fetch all 1,627 closed PowerShell issues + FULL comments via the REST API.

Auth: reads a GitHub PAT from stdin (first line) at startup. The token is
kept only in memory for this run and is NEVER written to disk, logs, or
any output file. If the process stops, re-run it the same way (it resumes
from data/issues_raw_api.json) and supply the token again.

Usage:
    python3 scripts/fetch_api.py < token.txt   # or pipe the token on stdin
    python3 scripts/fetch_api.py --index data/issues_index_earlier.json \
        --out data/issues_raw_api_earlier.json < token.txt
"""
import argparse
import json
import os
import sys
import time
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'data', 'issues_index.json')
OUT = os.path.join(ROOT, 'data', 'issues_raw_api.json')
CKPT = os.path.join(ROOT, 'data', 'checkpoint_api.json')
REPO = 'PowerShell/PowerShell'


def api_get(url, token, tries=8):
    """GET with retries. A single stubborn issue must never kill a whole
    run: after `tries` attempts the caller decides (skip + log, see main)."""
    for attempt in range(1, tries + 1):
        req = urllib.request.Request(url, headers={
            'Accept': 'application/vnd.github+json',
            'Authorization': f'Bearer {token}',
            'User-Agent': 'ps-kb-fetch/1.0',
        })
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.load(resp), resp.headers
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                reset = e.headers.get('X-RateLimit-Reset')
                remaining = e.headers.get('X-RateLimit-Remaining')
                if remaining == '0' and reset:
                    wait = max(0, int(reset) - int(time.time()) + 5)
                    print(f'[rate-limit] sleeping {wait}s', flush=True)
                    time.sleep(wait)
                    continue
                if e.code == 403:
                    print('[auth] 403: token invalid or insufficient scope, aborting',
                          flush=True)
                    sys.exit(3)
            if attempt == tries:
                raise
            print(f'[retry {attempt}] {url} -> HTTP {e.code}', flush=True)
            time.sleep(5 * attempt)
        except Exception as e:  # network hiccup / read timeout
            if attempt == tries:
                raise
            print(f'[retry {attempt}] {url} -> {e}', flush=True)
            time.sleep(5 * attempt)
    raise RuntimeError('unreachable')


def get_all_pages(base_url, token):
    items, url = [], base_url
    while url:
        data, headers = api_get(url, token)
        items.extend(data)
        link = headers.get('Link', '')
        nxt = None
        for part in link.split(','):
            if 'rel="next"' in part:
                nxt = part.split(';')[0].strip().strip('<>')
        url = nxt
    return items


def main():
    ap = argparse.ArgumentParser(description='Fetch closed issues + full '
                                 'comments via the GitHub REST API.')
    ap.add_argument('--index', default=INDEX,
                    help='issue index JSON (default: data/issues_index.json)')
    ap.add_argument('--out', default=OUT,
                    help='output raw JSON (default: data/issues_raw_api.json)')
    args = ap.parse_args()
    index_path, out_path = args.index, args.out
    ckpt_path = os.path.join(os.path.dirname(out_path),
                             'checkpoint_api.json')
    token = sys.stdin.readline().strip()
    if not token:
        print('no token on stdin, aborting', flush=True)
        sys.exit(2)
    index = json.load(open(index_path))
    numbers = sorted(i['number'] for i in index)
    done, items = set(), []
    if os.path.exists(out_path):
        items = json.load(open(out_path))
        done = {it['number'] for it in items}
    print(f'[api] targets: {len(numbers)} issues, already have {len(done)}',
          flush=True)
    skipped_path = os.path.join(os.path.dirname(out_path),
                                'fetch_skipped.json')
    skipped = []
    if os.path.exists(skipped_path):
        skipped = json.load(open(skipped_path))
    skipped_nums = {s['number'] for s in skipped}
    for pos, n in enumerate(numbers, 1):
        if n in done:
            continue
        try:
            issue, _ = api_get(
                f'https://api.github.com/repos/{REPO}/issues/{n}', token)
            comments = get_all_pages(
                f'https://api.github.com/repos/{REPO}/issues/{n}/comments'
                f'?per_page=100', token)
        except Exception as e:
            # Never let one stubborn issue kill the run: record it and
            # continue with the rest; retry the skipped ones later.
            print(f'[skip] #{n} after retries: {e}', flush=True)
            if n not in skipped_nums:
                skipped.append({'number': n, 'error': str(e)})
                skipped_nums.add(n)
                json.dump(skipped, open(skipped_path, 'w'),
                          ensure_ascii=False)
            continue
        items.append({
            'number': issue['number'],
            'title': issue.get('title'),
            'body': issue.get('body') or '',
            'labels': [lb['name'] for lb in issue.get('labels', [])],
            'state': issue.get('state'),
            'state_reason': issue.get('state_reason'),
            'author': (issue.get('user') or {}).get('login'),
            'author_association': issue.get('author_association'),
            'created_at': issue.get('created_at'),
            'updated_at': issue.get('updated_at'),
            'closed_at': issue.get('closed_at'),
            'url': issue.get('html_url'),
            'total_comments': issue.get('comments', len(comments)),
            'comments_extracted': len(comments),
            'timeline_fully_covered': True,
            'comments': [{
                'author': (c.get('user') or {}).get('login'),
                'author_association': c.get('author_association'),
                'is_maintainer': c.get('author_association') in (
                    'OWNER', 'MEMBER', 'COLLABORATOR'),
                'created_at': c.get('created_at'),
                'url': c.get('html_url'),
                'body': c.get('body') or '',
            } for c in comments],
        })
        done.add(n)
        time.sleep(0.1)
        if pos % 25 == 0 or n == numbers[-1]:
            json.dump(items, open(out_path, 'w'), ensure_ascii=False)
            json.dump({'done_numbers': sorted(done)},
                      open(ckpt_path, 'w'), ensure_ascii=False)
            print(f'[api] {pos}/{len(numbers)} #{n} ok: '
                  f'{len(comments)} comments', flush=True)
    print(f'[api] DONE: {len(items)} issues, '
          f'{sum(len(i["comments"]) for i in items)} comments; '
          f'skipped {len(skipped)} (see data/fetch_skipped.json)', flush=True)


if __name__ == '__main__':
    main()
