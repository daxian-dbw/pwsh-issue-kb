#!/usr/bin/env python3
"""Test whether GitHub GraphQL ClosedEvent.closer returns the PR that closed an issue.
Token is read from stdin only; never stored. Tests #26277 (expect closer PR #26291),
#27969 (expect closer PR #28141) and #14054 (expect closer PR #25497)."""
import json
import sys
import urllib.request

TOKEN = sys.stdin.read().strip()
if not TOKEN:
    print("no token on stdin")
    sys.exit(1)

QUERY = """
query {
  repository(owner: "PowerShell", name: "PowerShell") {
    i26277: issue(number: 26277) {
      number state
      timelineItems(first: 100) {
        nodes {
          __typename
          ... on ClosedEvent {
            actor { login }
            createdAt
            closer {
              __typename
              ... on PullRequest { number title state mergedAt }
              ... on Commit { oid messageHeadline }
            }
          }
        }
      }
    }
    i27969: issue(number: 27969) {
      number state
      timelineItems(first: 100) {
        nodes {
          __typename
          ... on ClosedEvent {
            actor { login }
            createdAt
            closer {
              __typename
              ... on PullRequest { number title state mergedAt }
              ... on Commit { oid messageHeadline }
            }
          }
        }
      }
    }
    i14054: issue(number: 14054) {
      number state
      timelineItems(first: 100) {
        nodes {
          __typename
          ... on ClosedEvent {
            actor { login }
            createdAt
            closer {
              __typename
              ... on PullRequest { number title state mergedAt }
              ... on Commit { oid messageHeadline }
            }
          }
        }
      }
    }
  }
}
"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY}).encode(),
    headers={"Authorization": f"Bearer {TOKEN}",
             "Content-Type": "application/json"},
    method="POST",
)
with urllib.request.urlopen(req, timeout=60) as resp:
    payload = json.load(resp)

if payload.get("errors"):
    print("GRAPHQL ERRORS:", json.dumps(payload["errors"], ensure_ascii=False))
    sys.exit(1)

repo = payload["data"]["repository"]
for key in ("i26277", "i27969", "i14054"):
    iss = repo[key]
    print(f"=== issue #{iss['number']} state={iss['state']} ===")
    nodes = iss["timelineItems"]["nodes"]
    closed = [n for n in nodes if n.get("__typename") == "ClosedEvent"]
    print(f"timeline nodes: {len(nodes)}, ClosedEvent nodes: {len(closed)}")
    for c in closed:
        print("  closed by:", (c.get("actor") or {}).get("login"),
              "at", c.get("createdAt"),
              "| closer:", json.dumps(c.get("closer"), ensure_ascii=False))
