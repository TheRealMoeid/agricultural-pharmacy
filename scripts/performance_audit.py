"""Collect repeatable synthetic mobile performance measurements with Playwright.

This is a browser/network-emulation audit, not a Lighthouse score and not a
real-device or production-network measurement. See docs/development/PERFORMANCE_AUDIT.md.
"""

import argparse
import json
import os
import statistics
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright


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
AUDIT_INIT_SCRIPT = r"""
(() => {
  const state = { lcp: null, cls: 0, longTaskTotal: 0 };
  window.__performanceAudit = state;

  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) state.lcp = entry.startTime;
    }).observe({ type: "largest-contentful-paint", buffered: true });
  } catch (_) {}

  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (!entry.hadRecentInput) state.cls += entry.value;
      }
    }).observe({ type: "layout-shift", buffered: true });
  } catch (_) {}

  try {
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.duration > 50) state.longTaskTotal += entry.duration;
      }
    }).observe({ type: "longtask", buffered: true });
  } catch (_) {}
})();
"""


def _median(samples, key):
    values = [sample[key] for sample in samples if sample.get(key) is not None]
    return round(statistics.median(values), 2) if values else None


def _format_ms(value):
    return "n/a" if value is None else f"{value:.0f}"


def _format_kib(value):
    return "n/a" if value is None else f"{value / 1024:.1f}"


def _format_cls(value):
    return "n/a" if value is None else f"{value:.3f}"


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
            ttfbMs: navigation ? Math.max(0, navigation.responseStart - navigation.requestStart) : null,
            fcpMs: fcp ? fcp.startTime : null,
            lcpMs: Number.isFinite(audit.lcp) ? audit.lcp : null,
            cls: Number.isFinite(audit.cls) ? audit.cls : null,
            longTaskTotalMs: Number.isFinite(audit.longTaskTotal) ? audit.longTaskTotal : null,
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
            if card_count < 200:
                raise RuntimeError(f"Product-list fixture contains only {card_count} products.")
        elif page_name == "product-search":
            result_count = page.locator("li[data-product]").count()
            if result_count < 100:
                raise RuntimeError(f"Search fixture returned only {result_count} products.")

        page.evaluate(
            "() => document.fonts ? document.fonts.ready.then(() => true) : Promise.resolve(true)"
        )
        page.wait_for_timeout(900)
        metrics = _collect_metrics(page, response, len(failed_requests), len(http_errors))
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
    for page_name, path in PAGES:
        for profile in NETWORK_PROFILES:
            matching = [
                sample for sample in samples
                if sample["page"] == page_name and sample["profile"] == profile["name"]
            ]
            summary.append(
                {
                    "page": page_name,
                    "path": path,
                    "profile": profile["name"],
                    "runs": len(matching),
                    "ttfb_ms_median": _median(matching, "ttfbMs"),
                    "fcp_ms_median": _median(matching, "fcpMs"),
                    "lcp_ms_median": _median(matching, "lcpMs"),
                    "cls_median": _median(matching, "cls"),
                    "long_task_total_ms_median": _median(matching, "longTaskTotalMs"),
                    "transfer_bytes_median": _median(matching, "transferBytes"),
                    "encoded_bytes_median": _median(matching, "encodedBytes"),
                    "request_count_median": _median(matching, "requestCount"),
                    "failed_requests_median": _median(matching, "failedRequestCount"),
                    "http_errors_median": _median(matching, "httpErrorCount"),
                }
            )
    return summary


def _markdown_report(metadata, summary):
    lines = [
        "# Automated mobile performance audit",
        "",
        f"- Generated: {metadata['generated_at_utc']}",
        f"- Commit: {metadata.get('commit_sha') or 'not supplied'}",
        f"- Browser: Chromium (Playwright), mobile viewport 390 × 844, DPR 1",
        f"- CPU throttling: {CPU_THROTTLE_RATE}×",
        f"- Repetitions per page/profile: {metadata['runs_per_case']}",
        "- Cache: disabled; every repetition uses a fresh browser context",
        "- Product dataset: at least 200 synthetic products; 12 generated image-bearing products",
        "",
        "| Page | Network profile | TTFB ms | FCP ms | LCP ms | CLS | Long-task total ms | Requests | Transfer KiB |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary:
        lines.append(
            f"| {row['page']} | {row['profile']} | "
            f"{_format_ms(row['ttfb_ms_median'])} | "
            f"{_format_ms(row['fcp_ms_median'])} | "
            f"{_format_ms(row['lcp_ms_median'])} | "
            f"{_format_cls(row['cls_median'])} | "
            f"{_format_ms(row['long_task_total_ms_median'])} | "
            f"{_format_ms(row['request_count_median'])} | "
            f"{_format_kib(row['transfer_bytes_median'])} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation limits",
            "",
            "- These are Chromium measurements with CDP network and CPU emulation, not Lighthouse scores or field data.",
            "- TTFB includes the configured CDP network latency (150 ms or 400 ms); it is not an estimate of Django application processing time.",
        "- The server is Django development runserver on a GitHub-hosted Linux runner. TTFB is not production/Nginx TTFB.",
            "- Long-task total is the sum of observed tasks longer than 50 ms during the measured navigation/settling window; it is not Total Blocking Time (TBT).",
            "- Transfer bytes are Resource Timing transfer sizes for this same-origin test run; they are not a compressed production-CDN measurement.",
            "- Use a real Android phone and a deployed staging server before treating these values as user experience or final acceptance budgets.",
            "",
        ]
    )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True, help="Base URL of the isolated E2E Django server.")
    parser.add_argument("--output-dir", default="performance-artifacts", help="Directory for JSON and Markdown reports.")
    parser.add_argument("--runs", type=int, default=3, help="Fresh-context repetitions per page/profile (1–10).")
    args = parser.parse_args()

    if not 1 <= args.runs <= 10:
        parser.error("--runs must be between 1 and 10")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    samples = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            for profile in NETWORK_PROFILES:
                for page_name, path in PAGES:
                    for run_number in range(1, args.runs + 1):
                        sample = _run_one(browser, args.base_url, page_name, path, profile)
                        sample["run"] = run_number
                        samples.append(sample)
                        print(
                            f"{profile['name']} {page_name} run {run_number}/{args.runs}: "
                            f"LCP={_format_ms(sample['lcpMs'])} ms, "
                            f"transfer={_format_kib(sample['transferBytes'])} KiB"
                        )
        finally:
            browser.close()

    metadata = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "commit_sha": os.environ.get("PERFORMANCE_AUDIT_COMMIT_SHA") or os.environ.get("GITHUB_SHA"),
        "browser": "Chromium",
        "viewport": VIEWPORT,
        "cpu_throttle_rate": CPU_THROTTLE_RATE,
        "runs_per_case": args.runs,
        "network_profiles": NETWORK_PROFILES,
        "pages": [{"name": name, "path": path} for name, path in PAGES],
        "limitations": [
            "CDP network and CPU emulation, not a Lighthouse score or field data",
            "Django development runserver on GitHub-hosted Linux runner",
            "Long-task total is not Total Blocking Time",
            "No real Android device or production reverse proxy was measured",
        ],
    }
    summary = _summarize(samples)
    report = _markdown_report(metadata, summary)
    (output_dir / "performance-results.json").write_text(
        json.dumps({"metadata": metadata, "summary": summary, "samples": samples}, indent=2),
        encoding="utf-8",
    )
    (output_dir / "performance-report.md").write_text(report, encoding="utf-8")
    print("\n" + report)


if __name__ == "__main__":
    main()
