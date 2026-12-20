#!/usr/bin/env python3
"""llm-quota — check balance/quota across LLM API providers. Zero dependencies."""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

VERSION = "0.1.0"


def fetch_json(url: str, key: str, timeout: float) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {key}",
        "Accept": "application/json",
        "User-Agent": f"llm-quota/{VERSION}",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()
    except (urllib.error.URLError, OSError) as exc:
        raise SystemExit(f"error: request failed: {exc}")


def deepseek(body: dict) -> str:
    info = (body.get("balance_infos") or [{}])[0]
    return f"¥{info.get('total_balance', '?')} (granted ¥{info.get('granted_balance', '?')})"


def moonshot(body: dict) -> str:
    data = body.get("data") or {}
    return f"¥{data.get('available_balance', '?')} / total ¥{data.get('total_balance', '?')}"


def minimax(body: dict) -> str:
    parts = [f"{p.get('name', '?')}: {p.get('remains', '?')}" for p in body.get("remains", [])]
    return " | ".join(parts) or "?"


def zhipu(body: dict) -> str:
    parts = [f"{m.get('model', '?')}: {m.get('remain', '?')}/{m.get('limit', '?')}"
             for m in body.get("model_quota", [])]
    return " | ".join(parts) or "?"


def siliconflow(body: dict) -> str:
    data = body.get("data") or body
    return f"¥{data.get('balance', '?')}"


def openrouter(body: dict) -> str:
    usage = float(body.get("usage") or 0)
    limit = body.get("limit")
    if limit is None:
        return f"unlimited, ${usage:.2f} used"
    return f"${usage:.2f} / ${float(limit):.2f}"


PROVIDERS = {
    "deepseek": ("https://api.deepseek.com/user/balance", "DEEPSEEK_API_KEY", deepseek),
    "moonshot": ("https://api.moonshot.cn/v1/users/me/balance", "MOONSHOT_API_KEY", moonshot),
    "minimax": ("https://api.minimaxi.com/v1/token_plan/remains", "MINIMAX_API_KEY", minimax),
    "zhipu": ("https://open.bigmodel.cn/api/monitor/usage/quota/limit?type=overview",
              "ZHIPU_API_KEY", zhipu),
    "siliconflow": ("https://api.siliconflow.cn/v1/user/info", "SILICONFLOW_API_KEY", siliconflow),
    "openrouter": ("https://openrouter.ai/api/v1/auth/key", "OPENROUTER_API_KEY", openrouter),
}


def check(provider: str, key: str, timeout: float) -> dict:
    url, _env, parse = PROVIDERS[provider]
    status, raw = fetch_json(url, key, timeout)
    if status != 200:
        return {"provider": provider, "status": status, "value": f"HTTP {status}"}
    try:
        body = json.loads(raw)
    except ValueError:
        return {"provider": provider, "status": status, "value": "invalid JSON"}
    if isinstance(body, dict) and "error" in body:
        return {"provider": provider, "status": status, "value": str(body["error"])[:120]}
    try:
        value = parse(body)
    except Exception as exc:
        value = f"parse error: {exc}"
    return {"provider": provider, "status": status, "value": value}


def parse_field(body: dict, field: str) -> str:
    current = body
    for part in field.split("."):
        if not isinstance(current, dict) or current.get(part) is None:
            raise KeyError(field)
        current = current[part]
    return str(current)


def check_custom(name: str, url: str, key: str, field: str, timeout: float) -> dict:
    status, raw = fetch_json(url, key, timeout)
    if status != 200:
        return {"provider": name, "status": status, "value": f"HTTP {status}"}
    try:
        body = json.loads(raw)
    except ValueError:
        return {"provider": name, "status": status, "value": "invalid JSON"}
    try:
        value = parse_field(body, field)
    except KeyError:
        return {"provider": name, "status": status,
                "value": f"field not found: {field}"}
    return {"provider": name, "status": status, "value": value}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="llm-quota", description="Check LLM provider balances.")
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--json", action="store_true", help="print raw JSON")
    parser.add_argument("--custom", metavar="NAME", help="check a custom endpoint")
    parser.add_argument("--url", help="custom endpoint URL (with --custom)")
    parser.add_argument("--field", default="balance",
                        help="dot-path of the value field (with --custom)")
    parser.add_argument("--key", help="override the API key")
    parser.add_argument("providers", nargs="*", help="provider names, or 'all'")
    args = parser.parse_args(argv)

    if args.custom:
        if not args.url:
            parser.error("--url is required with --custom")
        key = args.key or os.environ.get("CUSTOM_API_KEY", "")
        if not key:
            parser.error("no key: pass --key or set CUSTOM_API_KEY")
        results = [check_custom(args.custom, args.url, key, args.field, args.timeout)]
    else:
        selected = list(dict.fromkeys(args.providers or ["all"]))
        names = list(PROVIDERS) if "all" in selected else selected
        results = []
        for name in names:
            if name not in PROVIDERS:
                print(f"unknown provider: {name}", file=sys.stderr)
                return 1
            key = args.key or os.environ.get(PROVIDERS[name][1], "")
            if not key:
                print(f"skip {name}: set ${PROVIDERS[name][1]}", file=sys.stderr)
                continue
            results.append(check(name, key, args.timeout))

    if not results:
        print("nothing to check", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0
    print(f"{'provider':<14} {'status':<7} value")
    for item in results:
        print(f"{item['provider']:<14} {item['status']:<7} {item['value']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
