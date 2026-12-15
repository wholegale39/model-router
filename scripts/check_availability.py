#!/usr/bin/env python3
"""Model availability matrix check — runs weekly, creates Issue with report."""

import asyncio
import os
import sys
from datetime import datetime
from typing import Any

import httpx


BACKENDS = [
    {
        "name": "deepseek",
        "base_url": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"),
        "api_key_env": "DEEPSEEK_API_KEY",
        "models": ["deepseek-chat", "deepseek-reasoner"],
    },
    {
        "name": "openai",
        "base_url": os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        "api_key_env": "OPENAI_API_KEY",
        "models": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
    },
    {
        "name": "openrouter",
        "base_url": "https://openrouter.ai/api/v1",
        "api_key_env": "OPENROUTER_API_KEY",
        "models": [
            "anthropic/claude-3.5-sonnet",
            "anthropic/claude-3-opus",
            "google/gemini-pro-1.5",
            "meta-llama/llama-3.1-405b",
        ],
    },
]


async def check_model(client: httpx.AsyncClient, backend: dict, model: str) -> dict:
    """Check a single model's availability."""
    api_key = os.getenv(backend["api_key_env"])
    if not api_key:
        return {
            "backend": backend["name"],
            "model": model,
            "status": "no_key",
            "latency_ms": None,
            "error": f"Missing {backend['api_key_env']}",
        }

    url = f"{backend['base_url'].rstrip('/')}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "ping"}],
        "max_tokens": 5,
        "temperature": 0,
    }

    start = datetime.now()
    try:
        resp = await client.post(url, headers=headers, json=payload, timeout=30.0)
        latency = (datetime.now() - start).total_seconds() * 1000

        if resp.status_code == 200:
            return {
                "backend": backend["name"],
                "model": model,
                "status": "ok",
                "latency_ms": round(latency, 1),
                "error": None,
            }
        elif resp.status_code == 401:
            return {
                "backend": backend["name"],
                "model": model,
                "status": "auth_error",
                "latency_ms": round(latency, 1),
                "error": "Invalid API key",
            }
        elif resp.status_code == 404:
            return {
                "backend": backend["name"],
                "model": model,
                "status": "not_found",
                "latency_ms": round(latency, 1),
                "error": "Model not found",
            }
        elif resp.status_code == 429:
            return {
                "backend": backend["name"],
                "model": model,
                "status": "rate_limited",
                "latency_ms": round(latency, 1),
                "error": "Rate limited",
            }
        else:
            return {
                "backend": backend["name"],
                "model": model,
                "status": "error",
                "latency_ms": round(latency, 1),
                "error": f"HTTP {resp.status_code}: {resp.text[:200]}",
            }
    except httpx.TimeoutException:
        return {
            "backend": backend["name"],
            "model": model,
            "status": "timeout",
            "latency_ms": None,
            "error": "Request timeout (30s)",
        }
    except httpx.ConnectError as e:
        return {
            "backend": backend["name"],
            "model": model,
            "status": "connect_error",
            "latency_ms": None,
            "error": f"Connection error: {e}",
        }
    except Exception as e:
        return {
            "backend": backend["name"],
            "model": model,
            "status": "error",
            "latency_ms": None,
            "error": str(e)[:200],
        }


async def run_checks() -> list[dict]:
    """Run all model availability checks."""
    results = []
    async with httpx.AsyncClient(timeout=30.0) as client:
        tasks = []
        for backend in BACKENDS:
            for model in backend["models"]:
                tasks.append(check_model(client, backend, model))
        results = await asyncio.gather(*tasks)
    return results


def generate_report(results: list[dict]) -> str:
    """Generate markdown report from results."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    total = len(results)
    ok = sum(1 for r in results if r["status"] == "ok")
    errors = sum(1 for r in results if r["status"] not in ("ok", "no_key"))

    # Group by backend
    by_backend = {}
    for r in results:
        by_backend.setdefault(r["backend"], []).append(r)

    lines = [
        f"# Model Availability Report — {now}",
        "",
        f"**Summary**: {ok}/{total} models healthy | {errors} issues | {total - ok - errors} skipped (no API key)",
        "",
        "## Per-Backend Status",
        "",
    ]

    for backend_name, models in by_backend.items():
        backend_ok = sum(1 for m in models if m["status"] == "ok")
        backend_total = len(models)
        lines.append(f"### {backend_name.upper()} ({backend_ok}/{backend_total} healthy)")
        lines.append("")
        lines.append("| Model | Status | Latency | Error |")
        lines.append("|-------|--------|---------|-------|")

        for m in models:
            status_emoji = {
                "ok": "✅",
                "no_key": "⏭️",
                "auth_error": "🔐",
                "not_found": "🔍",
                "rate_limited": "⏱️",
                "timeout": "⏰",
                "connect_error": "🔌",
                "error": "❌",
            }.get(m["status"], "❓")

            latency = f"{m['latency_ms']}ms" if m["latency_ms"] else "—"
            error = m["error"] or "—"
            lines.append(f"| {m['model']} | {status_emoji} {m['status']} | {latency} | {error} |")

        lines.append("")

    # Overall health
    lines.append("## Health Matrix")
    lines.append("")
    lines.append("| Backend | Models Checked | Healthy | Issues |")
    lines.append("|---------|----------------|---------|--------|")

    for backend_name, models in by_backend.items():
        backend_ok = sum(1 for m in models if m["status"] == "ok")
        backend_issues = sum(1 for m in models if m["status"] not in ("ok", "no_key"))
        lines.append(f"| {backend_name} | {len(models)} | {backend_ok} | {backend_issues} |")

    lines.append("")
    lines.append("---")
    lines.append("*Generated by scheduled workflow `model-availability`*")
    lines.append(f"*Run ID: {os.getenv('GITHUB_RUN_ID', 'local')}*")

    return "\n".join(lines)


def main():
    print("Starting model availability checks...")
    results = asyncio.run(run_checks())
    report = generate_report(results)
    print(report)

    # Write report to file for artifact upload
    Path("availability-report.md").write_text(report, encoding="utf-8")
    print("\nReport written to availability-report.md")

    # Exit with error code if there are issues (for workflow visibility)
    issues = sum(1 for r in results if r["status"] not in ("ok", "no_key"))
    if issues > 0:
        print(f"\n⚠️  {issues} model(s) have issues")
        sys.exit(1)
    else:
        print("\n✅ All configured models healthy")
        sys.exit(0)


if __name__ == "__main__":
    from pathlib import Path
    main()