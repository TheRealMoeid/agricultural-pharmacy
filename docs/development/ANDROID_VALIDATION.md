# Physical Android validation

Last reviewed: 2026-12-22

This document defines the safe local procedure for checking the site on a real
Android phone. It supplements [`PERFORMANCE_AUDIT.md`](PERFORMANCE_AUDIT.md):
the Playwright/CDP audit is a repeatable emulated comparison, while this
procedure checks rendering, typography, layout stability, image loading,
navigation and touch behavior on an actual device and browser.

**Current status:** the local procedure, isolated settings profile and fixture
steps are prepared. The physical-device session has **not** been performed or
recorded. Stage 3 (staging) remains deferred until a safe staging environment
exists (D4 is parked). Do not describe the Android stage as completed until a
session record has been added below.

## 1. Scope and safety boundary

This is a temporary private-LAN check of Django's development server. It is not
a production or staging deployment and does not establish final performance
budgets.

- Access is limited to one trusted private Wi-Fi/LAN, one PC IPv4 address and
  one Android IPv4 address.
- Do not bind `0.0.0.0`, enable router port forwarding or UPnP, add a DMZ rule,
  or use an internet tunnel.
- Use the isolated `config.settings.lan` profile. It derives from
  `config.settings.e2e`, requires an explicit RFC1918 IPv4 address, requires a
  local PostgreSQL database whose name ends in `_e2e`, writes uploads to
  `.e2e-media/`, blanks Telegram credentials, generates a throwaway secret key
  and keeps `DEBUG=True` so `runserver` can serve local static and media files.
- Use only the synthetic fixture data. Do not use the normal development
  database, real customer requests, real media or real staff credentials.
- Do not place real calls or send messages. Stop at the dialer or external app
  preview, and never submit real personal information through a form.
- Do not fix the product-detail font-swap issue, change fonts, change
  `font-display`, or adjust product-detail layout under this procedure.

Disable VPNs, private DNS relays and proxies that could change routing on the PC
or phone. A guest Wi-Fi network or a network with client/AP isolation cannot be
used. Do not switch an untrusted or public network profile to Private merely to
make the test work.

## 2. Prerequisites and information to record

You need:

- a Windows PC with the project virtual environment and local PostgreSQL
  running;
- a phone and PC on the same trusted Wi-Fi/LAN;
- an elevated PowerShell window for the temporary firewall rule;
- the phone's **browser name and version**, Android version, phone model,
  portrait viewport/zoom, system text/display scaling and orientation;
- the exact PC and phone IPv4 addresses.

Constrained-network checks are optional and require a reliable remote-debugging
method: Android Chrome plus a USB connection to desktop Chrome/Edge using
`chrome://inspect`. Do not install extra throttling software or claim that
unthrottled Wi-Fi is a constrained mobile profile.

## 3. Confirm the network and addresses

On the PC in PowerShell:

```powershell
Get-NetConnectionProfile |
  Select-Object Name, InterfaceAlias, NetworkCategory, IPv4Connectivity

Get-NetIPConfiguration |
  Where-Object { $_.IPv4DefaultGateway -and $_.NetAdapter.Status -eq 'Up' } |
  Select-Object InterfaceAlias,
    @{ Name = 'IPv4Address'; Expression = { $_.IPv4Address.IPAddress } },
    @{ Name = 'Gateway'; Expression = { $_.IPv4DefaultGateway.NextHop } }
```

Choose the active Wi-Fi/Ethernet adapter with the default gateway. Ignore
loopback, WSL, Docker, Hyper-V, VPN and virtual adapters. The PC address must
be one of `10.x.x.x`, `172.16.x.x`–`172.31.x.x` or `192.168.x.x`, and the
network category must be **Private**.

On the Android phone, open **Settings → Wi-Fi → the connected network → IP
address** and record its IPv4 address. It must be in the same private subnet as
the PC (for example, both `192.168.1.x`). If either address changes later, stop
and repeat this section and the firewall step.

Record the two addresses locally. Do not commit real LAN addresses to the
repository.

## 4. Prepare the isolated fixture and disable the test account

Open a normal PowerShell terminal at the repository root and activate the
virtual environment. Set the session environment variables using the confirmed
addresses:

```powershell
$env:DJANGO_SETTINGS_MODULE = 'config.settings.lan'
$env:DJANGO_LAN_HOST = '192.168.1.23'        # replace with the PC IPv4 address
$env:PHONE_LAN_IP = '192.168.1.45'           # replace with the phone IPv4 address
$env:DATABASE_URL = 'postgres://pharmacy:pharmacy@127.0.0.1:5433/pharmacy_e2e'
$env:DJANGO_ADMIN_URL = ('session-' + [guid]::NewGuid().ToString('N') + '/')
```

`DJANGO_LAN_HOST` must be the exact PC IPv4 address. `config.settings.lan`
rejects wildcard, loopback, public, IPv6 and non-RFC1918 values. The profile
also rejects a missing or non-local database host and relies on the inherited
E2E check requiring a name ending in `_e2e`. The example `DATABASE_URL` uses
port `5433`, matching this repository's `compose.yml` host mapping; adjust the
port if your local compose file publishes a different one.

Ensure PostgreSQL is running. Create the dedicated `pharmacy_e2e` database once
if it does not already exist:

```powershell
docker compose up -d db
docker compose exec db createdb -U pharmacy -O pharmacy pharmacy_e2e
```

If `createdb` reports that the database already exists, continue with it; do not
drop a database that another session or test may be using. Then migrate and
load the isolated, deterministic fixture:

```powershell
python manage.py migrate --noinput
python manage.py prepare_performance_e2e
```

This gives at least 200 synthetic products, an image for every product, a
two-image gallery and the clearly marked Persian sample records (search for
`نمونه`). All generated media goes to `.e2e-media/`; notifications remain
disabled.

`prepare_performance_e2e` calls `prepare_browser_e2e`, which creates or
reactivates the `browser-staff` account with a known password. **After every
fixture preparation, and before starting the server**, run this command to
deactivate it and verify that no active copy remains:

```powershell
python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(username='browser-staff', is_active=True).update(is_active=False); assert not User.objects.filter(username='browser-staff', is_active=True).exists(); print('browser-staff is inactive')"
```

Do not assume the account stayed disabled after rerunning any fixture command.
If the command fails, stop; do not start the LAN server.

## 5. Add the temporary firewall rule

In an **elevated** PowerShell window, set the same two addresses and add an
inbound rule limited to the Private profile, TCP port 8000, that exact PC
address and that exact phone address:

```powershell
$ruleName = 'AgriPharmacy Android validation 8000'
$pcIP = '192.168.1.23'      # same value as DJANGO_LAN_HOST
$phoneIP = '192.168.1.45'   # same value as PHONE_LAN_IP

Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue |
  Remove-NetFirewallRule

New-NetFirewallRule `
  -DisplayName $ruleName `
  -Direction Inbound `
  -Action Allow `
  -Protocol TCP `
  -LocalPort 8000 `
  -LocalAddress $pcIP `
  -RemoteAddress $phoneIP `
  -Profile Private `
  -ErrorAction Stop
```

Confirm the rule's address and port filters before continuing:

```powershell
Get-NetFirewallRule -DisplayName $ruleName | Get-NetFirewallAddressFilter
Get-NetFirewallRule -DisplayName $ruleName | Get-NetFirewallPortFilter
```

The address filter must show the exact PC and phone addresses, not
`LocalSubnet`, `Any` or a public profile. Do not create a LocalSubnet fallback,
disable Windows Firewall, or change router forwarding/DMZ settings. If the
phone's DHCP address changes, remove the rule and repeat the steps with the new
address.

## 6. Start the server on the validated address

In the normal terminal where the session variables are set, start Django using
the same `DJANGO_LAN_HOST` value:

```powershell
python manage.py runserver "${env:DJANGO_LAN_HOST}:8000" --noreload
```

Do not use `0.0.0.0:8000`, `localhost:8000` or a different address from the one
checked by `config.settings.lan`. Leave the server in the foreground.

On the Android phone, open the exact address in the chosen browser:

```text
http://<PC-LAN-IP>:8000/
```

The connection is plain HTTP on the private LAN. Do not enter real personal
information or reuse real credentials. If the page does not load, check the
active adapter/IP, same subnet, Private network category, firewall address
filters and AP/client isolation. Do not widen the rule to diagnose it.

## 7. Physical test workload

### Session setup

Record the date, branch/commit, fixture command, device model, Android version,
browser and version, viewport/zoom, system text/display scaling, orientation,
Wi-Fi band/signal, battery-saver state, cache state and network condition. Use
a fresh tab or clear site data for each cold repetition. Record warm reloads
separately and never mix them into cold-run results.

Disable Data Saver for the baseline. Keep warm and cold observations separate.

### One functional pass

Complete one full pass through the primary routes and interactions:

| Area | Route or action | Check |
|---|---|---|
| Home | `/` | Shared shell, logo/header, cards, call bar, no horizontal overflow |
| Navigation/header | Links from home and inner pages; scroll down and up on an inner page | Menu navigation, sticky header hides on downward scroll and returns on upward scroll, no clipped links |
| Product list | `/products/` | Full catalogue, scrolling, lazy thumbnails, fixed image boxes, no horizontal scroll |
| Persian search | `/products/?q=نمونه` or a visible sample phrase | Search submission, result rendering and image loading |
| Large search | `/products/?q=Browser%20Performance` | Long result set, responses and layout |
| Empty search | `/products/?q=no-such-sample-product` | Empty-state message, recovery links and call action |
| Gallery product | `/products/browser-e2e-gallery/` | Main image, thumbnails, open/next/previous/zoom/close viewer and action links |
| Persian product detail | Choose a `[نمونه]` product with a long Persian title from the results and record its URL | RTL title/text, image, product actions, specifications and shared-header wrapping |
| Consultation | `/consultation/` | Question/farm-visit tab switch, labels, fields, keyboard behavior, one fake-data submission and thank-you page |
| Contact actions | Call/message links on public pages | Redirect to the expected destination and handoff to the dialer or app; cancel without placing a call or sending a message |
| Landscape | Rotate during list, detail and consultation pages | Header/menu wrapping, header call button, dialogs, no clipping or horizontal overflow |
| Text/display scaling | Increase system text or display size, or browser zoom where available | Readability, wrapping, overlap, clipping, scrolling and controls remain usable |

Use only synthetic form values. Make one fake submission so the rate limit is
not hit; it must save only in the disposable E2E database and produce no real
Telegram notification.

### Three cold-load repetitions

For layout-stability comparisons, collect three cold-load repetitions of:

1. **Consultation form — `/consultation/`:** check whether the tab row or form
   fields move after fonts load. Watch the two form-kind tabs, labels, fields
   and helper text. The tab row should not wrap and jump between rows.
2. **Persian product detail:** use one seeded `[نمونه]` product with a long
   title and an image. Record the exact slug. Watch the trade name, generic
   name, type, main image and action block for upward or downward movement
   after the fallback font is replaced by Vazirmatn. Check the shared header's
   store name and menu at the same time.

The product-detail font-swap issue is timing-dependent. A single run without a
shift does not prove it is fixed, and three runs are observations rather than a
statistical guarantee. Report the number of runs and how often a shift was
visible. If measured with remote debugging, retain the trace and the
`LayoutShift` source-node details; otherwise describe the visible movement
qualitatively.

### Constrained network and measurements

Only when a reliable method is available:

1. Enable Android Developer Options and USB debugging for this trusted PC only,
   connect the phone by USB, authorise the PC, and open `chrome://inspect` in
   desktop Chrome/Edge.
2. Inspect the phone's page and use the Performance panel with cache disabled
   and the selected network profile. The existing audit's approximate profiles
   are 1.6 Mbit/s down, 750 Kbit/s up and 150 ms latency (fast), or 500 Kbit/s
   down, 50 Kbit/s up and 400 ms latency (constrained). Record the actual
   DevTools profile available; custom throttling support varies by browser
   version.
3. Use the same one functional pass and the three cold repetitions for the
   consultation and Persian product-detail checks. Export traces for measured
   runs.

If reliable remote debugging is unavailable, record constrained-network
validation as **not performed** and report only unthrottled private-LAN
observations. Do not emulate throttling with unrelated tools or call manual
visual observations numeric CLS, LCP or latency measurements. Revoke USB
debugging authorisations or turn USB debugging off after the session.

## 8. Evidence and defect reporting

Store screenshots, screen recordings and exported traces locally under the
ignored `performance-artifacts/android/` directory. Do not commit LAN IPs,
device serial numbers, personal data or large raw traces. Add only a concise
session summary and reproducible defect details to the repository when the
user supplies them.

Use a session table with one row per run or interaction:

```text
Date:
Commit:
Profile / fixture:
Device / Android / browser:
Viewport, zoom, text scaling:
Network / cache condition:
Orientation:
```

For each run record: route or action, condition (unthrottled/constrained,
cold/warm), repetition, result, observation, whether a defect was reproducible
(e.g. 2 of 3 runs), and local evidence path.

Separate evidence into:

- **Measured:** values exported by DevTools on the actual phone, with trace and
  conditions. Still a lab observation affected by device, synthetic data,
  development server and debugging overhead; not production or field data.
- **Observed:** visible behavior, tap response, wrapping, movement, image
  appearance and external handoff. These are valid usability findings but not
  numeric CLS/LCP values.
- **Defect:** steps to reproduce, expected vs actual, device/browser, network,
  severity, repetition count and whether it is an application issue or a
  test-environment limitation. Do not fix defects in this task without separate
  scope approval.

## 9. Cleanup

Stop `runserver` with `Ctrl+C`. In the elevated PowerShell window remove only
the temporary rule and confirm it is gone:

```powershell
$ruleName = 'AgriPharmacy Android validation 8000'
Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue |
  Remove-NetFirewallRule
Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue
```

The last command should produce no rule output. Do not disable Windows
Firewall or remove unrelated rules. Close the normal terminal or clear its
session variables. If USB debugging was used, turn it off or revoke the PC
authorisation. Follow [`BROWSER_TESTING.md`](BROWSER_TESTING.md#cleanup) if the
dedicated database or `.e2e-media/` is no longer needed; never remove them while
a server is using them.

## 10. Deferred staging validation

D4 (hosting/domain) remains parked and no safe staging environment is confirmed.
The following remain **unverified** after local LAN testing:

- production TLS/HTTPS, redirects, secure cookies, HSTS and CSRF behind HTTPS;
- Nginx static/media serving, gzip/Brotli, caching headers and proxy behavior;
- Gunicorn/server capacity, production TTFB and reverse-proxy timeouts/502/504;
- the production client-IP header and rate limiting behind a proxy;
- carrier-network latency/loss/radio conditions, production-like data and real
  field Core Web Vitals.

Do not deploy, create staging infrastructure or set final user-facing budgets
as part of this procedure. Preview or mock deployments are not a substitute for
staging.

## 11. Product-detail font-swap follow-up

PR #26's post-fix audit exposed a timing-dependent shift on the unchanged
product-detail page: constrained CLS was approximately 0.0366–0.0381 across
three runs, with about 30–34 px of vertical movement after font loading. The
shared header may also be susceptible to fallback-font wrapping. These numeric
figures come from the Chromium/CDP audit, not this Android procedure.

Include the issue in the physical checklist above, but do not change product
detail, shared header, global typography, font-loading, `font-display` or
fallback metrics under 04B. Stabilization remains a separate follow-up requiring
its own approved scope. See
[`PERFORMANCE_AUDIT.md`](PERFORMANCE_AUDIT.md#04a-post-fix-verification-run-pr-26)
for the recorded audit evidence.

## 12. Session record

No physical-device session has been recorded yet. Add the session metadata,
completed workload, measured/observed evidence and any defects here after the
user performs the procedure. Until then, Task 04B local validation remains
pending and final performance budgets remain deferred.
