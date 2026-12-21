"""Collect repeatable synthetic mobile performance measurements with Playwright.

This is a browser/network-emulation audit, not a Lighthouse score and not a
real-device or production-network measurement. See docs/development/PERFORMANCE_AUDIT.md.
"""

import argparse
import json
import os
import statistics
import platform
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin


PAGES = [
    ("home", "/"),
    ("product-list", "/products/"),
    ("product-search", "/products/?q=Browser%20Performance"),
    ("product-detail-gallery", "/products/browser-e2e-gallery/"),
    ("consultation-form", "/consultation/"),
]

NETWORK_PROFILES = [
    {
        "name": "mobile-fast",
        "download_bytes_per_second": 200_000,
        "upload_bytes_per_second": 93_750,
        "latency_ms": 150,
    },
    {
        "name": "mobile-constrained",
        "download_bytes_per_second": 62_500,
        "upload_bytes_per_second": 6_250,
        "latency_ms": 400,
    },
]

CPU_THROTTLE_RATE = 4
VIEWPORT = {"width": 390, "height": 844}
LONG_TASK_SANITY_DURATION_MS = 120
LONG_TASK_THRESHOLD_MS = 50
CLS_SESSION_GAP_MS = 1_000
CLS_SESSION_MAX_DURATION_MS = 5_000

AUDIT_INIT_SCRIPT = r"""
(() => {
  const state = {
    lcp: null,
    layoutShiftEntries: [],
    longTaskTotal: 0,
    longTaskObserverSupported: false
  };
  window.__performanceAudit = state;

  const rectData = (rect) => rect ? {
    x: Number(rect.x.toFixed(1)),
    y: Number(rect.y.toFixed(1)),
    width: Number(rect.width.toFixed(1)),
    height: Number(rect.height.toFixed(1))
  } : null;

  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) state.lcp = entry.startTime;
    }).observe({ type: "largest-contentful-paint", buffered: true });
  } catch (_) {}

  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.hadRecentInput) continue;
        const sources = Array.from(entry.sources || []).slice(0, 5).map((source) => {
          const node = source.node;
          const className = node && typeof node.className === "string"
            ? node.className
            : null;
          const text = node
            ? String(node.innerText || node.textContent || "")
                .replace(/\s+/g, " ").trim().slice(0, 100)
            : null;
          return {
            nodeTag: node ? node.tagName : null,
            nodeId: node ? (node.id || null) : null,
            nodeClass: className,
            nodeText: text || null,
            previousRect: rectData(source.previousRect),
            currentRect: rectData(source.currentRect)
          };
        });
        state.layoutShiftEntries.push({
          startTime: entry.startTime,
          value: entry.value,
          sources
        });
      }
    }).observe({ type: "layout-shift", buffered: true });
  } catch (_) {}

  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.duration > 50) state.longTaskTotal += entry.duration;
      }
    }).observe({ type: "longtask", buffered: true });
    state.longTaskObserverSupported = true;
  } catch (_) {
    state.longTaskObserverSupported = false;
  }
})();
"""


def _values(samples, key):
    return [
        sample[key]
        for sample in samples
        if not sample.get("error") and sample.get(key) is not None
    ]


def _stats(samples, key):
    values = _values(samples, key)
    if not values:
        return {"median": None, "min": None, "max": None}
    return {
        "median": round(statistics.median(values), 2),
        "min": round(min(values), 2),
        "max": round(max(values), 2),
    }


def _maximum(samples, key):
    values = _values(samples, key)
    return max(values) if values else None


def _format_number(value, decimals=0):
    if value is None:
        return "n/a"
    return f"{value:.{decimals}f}"


def _format_kib(value):
    return "n/a" if value is None else f"{value / 1024:.1f}"


def _format_spread(row, metric, formatter):
    median = row[f"{metric}_median"]
    minimum = row[f"{metric}_min"]
    maximum = row[f"{metric}_max"]
    if median is None:
        return "n/a"
    return f"{formatter(median)} ({formatter(minimum)}–{formatter(maximum)})"


def _verify_long_task_observer(browser, base_url):
    """Prove the Long Tasks observer sees a deliberate task longer than 50 ms."""
    page = browser.new_page(viewport=VIEWPORT)
    try:
        response = page.goto(base_url, wait_until="load", timeout=30_000)
        if response is None or response.status != 200:
            status = response.status if response else "no response"
            raise RuntimeError(
                f"Long Tasks observer probe page returned {status}: {base_url}"
            )
        page.evaluate(AUDIT_INIT_SCRIPT)
        page.evaluate(
            """(durationMs) => new Promise((resolve) => {
              window.setTimeout(() => {
                const end = performance.now() + durationMs;
                while (performance.now() < end) {
                  // Deliberate one-off observer sanity check.
                }
                resolve();
              }, 0);
            })""",
            LONG_TASK_SANITY_DURATION_MS,
        )

        page.wait_for_function(
            """(threshold) =>
                window.__performanceAudit.longTaskTotal >= threshold
            """,
            arg=LONG_TASK_THRESHOLD_MS,
            timeout=2_000,
        )
        observed_long_task_ms = page.evaluate(
            "() => window.__performanceAudit.longTaskTotal"
        )
        return {
            "status": "passed",
            "observer_supported": True,
            "busy_loop_target_ms": LONG_TASK_SANITY_DURATION_MS,
            "observed_long_task_ms": observed_long_task_ms,
        }
    except Exception as exc:
        observer_supported = False
        observed_long_task_ms = None

        try:
            result = page.evaluate(
                """() => ({
                    supported: Boolean(
                        window.__performanceAudit?.longTaskObserverSupported
                    ),
                    totalMs: window.__performanceAudit?.longTaskTotal ?? null
                })"""
            )
            observer_supported = bool(result["supported"])
            if result["totalMs"] is not None:
                observed_long_task_ms = round(float(result["totalMs"]), 2)
        except Exception:
            pass

        return {
            "status": "failed",
            "observer_supported": observer_supported,
            "busy_loop_target_ms": LONG_TASK_SANITY_DURATION_MS,
            "observed_long_task_ms": observed_long_task_ms,
            "error": f"{type(exc).__name__}: {exc}",
        }

def _session_window_cls(entries):
    """Return the maximum session-window CLS from layout-shift entries.

    A session continues while each shift starts less than 1 s after the
    previous shift and less than 5 s after the session's first shift.
    """
    max_value = 0.0
    current_value = 0.0
    session_start = None
    previous_start = None
    for entry in sorted(entries, key=lambda item: item["startTime"]):
        start_time = entry["startTime"]
        value = entry["value"]
        if (
            session_start is not None
            and start_time - previous_start < CLS_SESSION_GAP_MS
            and start_time - session_start < CLS_SESSION_MAX_DURATION_MS
        ):
            current_value += value
        else:
            current_value = value
            session_start = start_time
        previous_start = start_time
        max_value = max(max_value, current_value)
    return max_value


def _top_cls_sources(entries, limit=5):
    ordered = sorted(entries, key=lambda item: item["value"], reverse=True)
    return [
        {
            "value": entry["value"],
            "startTime": entry.get("startTime"),
            "sources": entry.get("sources", []),
        }
        for entry in ordered[:limit]
    ]


def _collect_metrics(page, response, failed_requests, http_errors):
    return page.evaluate(
        """({documentStatus, failedRequests, httpErrors}) => {
          const navigation = performance.getEntriesByType("navigation")[0];
          const resources = performance.getEntriesByType("resource");
          const audit = window.__performanceAudit || {};
          const paints = performance.getEntriesByType("paint");
          const fcp = paints.find((entry) => entry.name === "first-contentful-paint");
          const resourceRows = resources.map((entry) => ({
            path: new URL(entry.name).pathname,
            type: entry.initiatorType,
            transferBytes: entry.transferSize || 0,
            encodedBytes: entry.encodedBodySize || 0
          }));
          resourceRows.sort((a, b) => b.transferBytes - a.transferBytes);

          return {
            documentStatus,
            ttfbMs: navigation
              ? Math.max(0, navigation.responseStart - navigation.requestStart)
              : null,
            fcpMs: fcp ? fcp.startTime : null,
            lcpMs: Number.isFinite(audit.lcp) ? audit.lcp : null,
            layoutShiftEntries: Array.isArray(audit.layoutShiftEntries)
              ? audit.layoutShiftEntries
              : [],
            longTaskTotalMs: Number.isFinite(audit.longTaskTotal)
              ? audit.longTaskTotal
              : null,
            longTaskObserverSupported: Boolean(audit.longTaskObserverSupported),
            transferBytes: (navigation ? navigation.transferSize || 0 : 0) +
              resources.reduce((sum, entry) => sum + (entry.transferSize || 0), 0),
            encodedBytes: (navigation ? navigation.encodedBodySize || 0 : 0) +
              resources.reduce((sum, entry) => sum + (entry.encodedBodySize || 0), 0),
            requestCount: resources.length + 1,
            loadedImages: Array.from(document.images).filter((image) =>
              image.complete && image.naturalWidth > 0
            ).length,
            failedRequestCount: failedRequests,
            httpErrorCount: httpErrors,
            resources: resourceRows.slice(0, 12)
          };
        }""",
        {
            "documentStatus": response.status if response else None,
            "failedRequests": failed_requests,
            "httpErrors": http_errors,
        },
    )


def _run_one(browser, base_url, page_name, path, profile):
    context = browser.new_context(
        viewport=VIEWPORT,
        device_scale_factor=1,
        is_mobile=True,
        has_touch=True,
    )
    page = context.new_page()
    page.add_init_script(AUDIT_INIT_SCRIPT)
    failed_requests = []
    http_errors = []
    page.on("requestfailed", lambda request: failed_requests.append(request.url))
    page.on(
        "response",
        lambda response: http_errors.append(
            {"url": response.url, "status": response.status}
        ) if response.status >= 400 else None,
    )

    cdp = context.new_cdp_session(page)
    cdp.send("Network.enable")
    cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
    cdp.send(
        "Network.emulateNetworkConditions",
        {
            "offline": False,
            "latency": profile["latency_ms"],
            "downloadThroughput": profile["download_bytes_per_second"],
            "uploadThroughput": profile["upload_bytes_per_second"],
        },
    )
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": CPU_THROTTLE_RATE})

    url = urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))
    try:
        response = page.goto(url, wait_until="load", timeout=90_000)
        if response is None or response.status != 200:
            status = response.status if response else "no response"
            raise RuntimeError(f"{page_name} returned {status}: {url}")

        if page_name == "product-list":
            card_count = page.locator("li[data-product]").count()
            image_urls = page.locator("li[data-product] img[src]").evaluate_all(
                "images => images.map(image => (image.getAttribute('src') || '').trim()).filter(Boolean)"
            )
            image_count = len(image_urls)
            unique_image_count = len(set(image_urls))
            if card_count < 200:
                raise RuntimeError(
                    f"Product-list fixture contains only {card_count} products."
                )
            if image_count != card_count:
                raise RuntimeError(
                    f"Only {image_count} of {card_count} product cards have non-empty image URLs."
                )
            if unique_image_count != image_count:
                raise RuntimeError(
                    f"Only {unique_image_count} of {image_count} product image URLs are unique."
                )
        elif page_name == "product-search":
            result_count = page.locator("li[data-product]").count()
            if result_count < 100:
                raise RuntimeError(
                    f"Search fixture returned only {result_count} products."
                )

        page.evaluate(
            "() => document.fonts ? document.fonts.ready.then(() => true) : Promise.resolve(true)"
        )
        page.wait_for_timeout(900)
        metrics = _collect_metrics(
            page,
            response,
            len(failed_requests),
            len(http_errors),
        )
        cls_entries = metrics.pop("layoutShiftEntries", [])
        metrics["cls"] = _session_window_cls(cls_entries)
        metrics["clsSources"] = _top_cls_sources(cls_entries)
        return {
            "page": page_name,
            "path": path,
            "profile": profile["name"],
            **metrics,
        }
    finally:
        context.close()


def _summarize(samples):
    summary = []
    metric_sources = {
        "ttfb_ms": "ttfbMs",
        "fcp_ms": "fcpMs",
        "lcp_ms": "lcpMs",
        "cls": "cls",
        "long_task_total_ms": "longTaskTotalMs",
        "transfer_bytes": "transferBytes",
        "encoded_bytes": "encodedBytes",
        "request_count": "requestCount",
        "loaded_images": "loadedImages",
    }

    for page_name, path in PAGES:
        for profile in NETWORK_PROFILES:
            matching = [
                sample
                for sample in samples
                if sample["page"] == page_name
                and sample["profile"] == profile["name"]
            ]
            successful = [sample for sample in matching if not sample.get("error")]
            row = {
                "page": page_name,
                "path": path,
                "profile": profile["name"],
                "runs": len(matching),
                "sample_failures": sum(bool(sample.get("error")) for sample in matching),
                "failed_requests_max": _maximum(successful, "failedRequestCount"),
                "http_errors_max": _maximum(successful, "httpErrorCount"),
                "errors": [
                    {
                        "run": sample.get("run"),
                        "error": sample["error"],
                    }
                    for sample in matching
                    if sample.get("error")
                ],
            }
            for output_key, sample_key in metric_sources.items():
                values = _stats(successful, sample_key)
                row[f"{output_key}_median"] = values["median"]
                row[f"{output_key}_min"] = values["min"]
                row[f"{output_key}_max"] = values["max"]
            summary.append(row)
    return summary


def _execution_environment():
    if os.environ.get("GITHUB_ACTIONS") == "true":
        runner = os.environ.get("RUNNER_OS") or platform.system()
        return f"GitHub Actions runner ({runner})"

    return f"Local environment ({platform.system()})"


def _markdown_report(metadata, summary):
    sanity = metadata["long_task_observer_check"]
    server_ttfb = metadata.get("unthrottled_django_server_ttfb_ms_median")
    lines = [
        "# Automated mobile performance audit",
        "",
        f"- Generated: {metadata['generated_at_utc']}",
        f"- Commit: {metadata.get('commit_sha') or 'not supplied'}",
        f"- Execution environment: {metadata['execution_environment']}",
        "- Server: Django development runserver; measurements are not production/Nginx TTFB.",
        "- Browser: Chromium (Playwright), mobile viewport 390 × 844, DPR 1",
        f"- CPU throttling: {CPU_THROTTLE_RATE}×",
        f"- Repetitions per page/profile: {metadata['runs_per_case']}",
        "- Cache: disabled; every repetition uses a fresh browser context",
        "- Dataset: synthetic products with a processed image for each product",
        (
            "- Long Tasks observer sanity check: "
            f"{sanity['status']} "
            f"({_format_number(sanity['observed_long_task_ms'], 1)} ms observed "
            f"for a {sanity['busy_loop_target_ms']} ms busy loop)"
        ),
        (
            "- Unthrottled Django /products/ TTFB (five curl probes, median): "
            f"{_format_number(server_ttfb, 1)} ms"
        ),
        "",
        "| Page | Profile | TTFB ms median (min–max) | FCP ms median (min–max) | LCP ms median (min–max) | CLS median (min–max) | Long-task ms median (min–max) | Requests median (min–max) | Images median (min–max) | Transfer KiB median (min–max) | Failed requests max | HTTP errors max | Sample errors |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for row in summary:
        lines.append(
            f"| {row['page']} | {row['profile']} | "
            f"{_format_spread(row, 'ttfb_ms', _format_number)} | "
            f"{_format_spread(row, 'fcp_ms', _format_number)} | "
            f"{_format_spread(row, 'lcp_ms', _format_number)} | "
            f"{_format_spread(row, 'cls', lambda value: _format_number(value, 3))} | "
            f"{_format_spread(row, 'long_task_total_ms', _format_number)} | "
            f"{_format_spread(row, 'request_count', _format_number)} | "
            f"{_format_spread(row, 'loaded_images', _format_number)} | "
            f"{_format_spread(row, 'transfer_bytes', _format_kib)} | "
            f"{_format_number(row['failed_requests_max'])} | "
            f"{_format_number(row['http_errors_max'])} | "
            f"{row['sample_failures']} |"
        )

    lines.extend(
        [
            "",
            "## Interpretation limits",
            "",
            "- These are Chromium measurements with CDP network and CPU emulation, not Lighthouse scores or field data.",
            "- Navigation TTFB includes the configured CDP network latency; use the separate unthrottled curl result as the local Django response-time probe.",
            "- Long-task total is the sum of observed tasks longer than 50 ms during the measured navigation/settling window; it is not Total Blocking Time (TBT).",
            "- Transfer bytes are Resource Timing transfer sizes for this same-origin test run; they are not a compressed production-CDN measurement.",
            "- CLS source nodes and their previous/current rectangles are preserved in the raw JSON for investigation.",
            "- Use a real Android phone and a deployed staging server before treating these values as user experience or final acceptance budgets.",
            "",
        ]
    )

    failures = metadata["sample_failures"]
    if failures:
        lines.extend(["## Failed samples", ""])
        for failure in failures:
            lines.append(
                f"- {failure['page']} / {failure['profile']} / run {failure['run']}: "
                f"{failure['error']}"
            )
        lines.append("")

    if sanity["status"] != "passed":
        lines.append("The Long Tasks observer sanity check failed; this audit must not be accepted.")
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base-url",
        required=True,
        help="Base URL of the isolated E2E Django server.",
    )
    parser.add_argument(
        "--output-dir",
        default="performance-artifacts",
        help="Directory for JSON and Markdown reports.",
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=3,
        help="Fresh-context repetitions per page/profile (1–10).",
    )
    args = parser.parse_args()

    if not 1 <= args.runs <= 10:
        parser.error("--runs must be between 1 and 10")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    samples = []

    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            long_task_observer_check = _verify_long_task_observer(browser, args.base_url)
            for profile in NETWORK_PROFILES:
                for page_name, path in PAGES:
                    for run_number in range(1, args.runs + 1):
                        try:
                            sample = _run_one(
                                browser,
                                args.base_url,
                                page_name,
                                path,
                                profile,
                            )
                        except Exception as exc:
                            sample = {
                                "page": page_name,
                                "path": path,
                                "profile": profile["name"],
                                "error": f"{type(exc).__name__}: {exc}",
                            }
                        sample["run"] = run_number
                        samples.append(sample)
                        if sample.get("error"):
                            print(
                                f"{profile['name']} {page_name} run "
                                f"{run_number}/{args.runs}: FAILED: {sample['error']}"
                            )
                        else:
                            print(
                                f"{profile['name']} {page_name} run "
                                f"{run_number}/{args.runs}: "
                                f"LCP={_format_number(sample.get('lcpMs'))} ms, "
                                f"transfer={_format_kib(sample.get('transferBytes'))} KiB"
                            )
        finally:
            browser.close()

    sample_failures = [
        {
            "page": sample["page"],
            "profile": sample["profile"],
            "run": sample["run"],
            "error": sample["error"],
        }
        for sample in samples
        if sample.get("error")
    ]
    server_ttfb_seconds = os.environ.get(
        "PERFORMANCE_AUDIT_SERVER_TTFB_SECONDS", ""
    ).strip()
    try:
        server_ttfb_ms = (
            round(float(server_ttfb_seconds) * 1000, 2)
            if server_ttfb_seconds
            else None
        )
    except ValueError:
        server_ttfb_ms = None

    metadata = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "execution_environment": _execution_environment(),
        "commit_sha": (
            os.environ.get("PERFORMANCE_AUDIT_COMMIT_SHA")
            or os.environ.get("GITHUB_SHA")
        ),
        "browser": "Chromium",
        "viewport": VIEWPORT,
        "cpu_throttle_rate": CPU_THROTTLE_RATE,
        "runs_per_case": args.runs,
        "network_profiles": NETWORK_PROFILES,
        "pages": [{"name": name, "path": path} for name, path in PAGES],
        "long_task_observer_check": long_task_observer_check,
        "unthrottled_django_server_ttfb_ms_median": server_ttfb_ms,
        "sample_failures": sample_failures,
        "limitations": [
            "CDP network and CPU emulation, not a Lighthouse score or field data",
            "Uses Django development runserver, not a production reverse proxy",
            "Long-task total is not Total Blocking Time",
            "No real Android device or production reverse proxy was measured",
        ],
    }
    summary = _summarize(samples)
    report = _markdown_report(metadata, summary)
    (output_dir / "performance-results.json").write_text(
        json.dumps(
            {
                "metadata": metadata,
                "summary": summary,
                "samples": samples,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    (output_dir / "performance-report.md").write_text(report, encoding="utf-8")
    print("\n" + report)

    if sample_failures or long_task_observer_check["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
