#!/usr/bin/env python3
"""Enable GitHub Pages on faba6m.github.io (Deploy from branch: main, /)."""
import json
import sys
import urllib.request
import urllib.error

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

HOST = "api.github.com"
CONNECTION = "custom.github"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(method, path, body=None):
    url = f"https://{HOST}{path}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, CONNECTION, allowed_hosts=[HOST])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=60) as resp:
            return resp.status, read_json_response(resp)
    except urllib.error.HTTPError as e:
        try:
            detail = e.read().decode()
        except Exception:
            detail = ""
        print(f"HTTP {e.code} on {method} {path}: {detail}", file=sys.stderr)
        raise


# First check if a Pages site already exists
try:
    status, data = call("GET", "/repos/faba6m/faba6m.github.io/pages")
    print("Pages site already exists:", json.dumps(data, indent=2)[:600])
except urllib.error.HTTPError as e:
    if e.code == 404:
        print("No Pages site yet, creating it...")
        status, data = call("POST", "/repos/faba6m/faba6m.github.io/pages",
                            {"source": {"branch": "main", "path": "/"}})
        print("Created:", status, json.dumps(data, indent=2)[:600])
    else:
        raise
