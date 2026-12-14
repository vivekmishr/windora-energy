# Vehicle services site (placeholder name: VahanDesk)

A separate static website for RC checks, challan checks and full vehicle reports,
built the same way as `fasttagservice/` and linking to it for FASTag work.

## Change the domain, brand, phone or prices

Everything lives at the top of `_build.py`, in `SITE` and `PRICES`. Edit those, then rebuild:

```bash
python3 vehicle-services/_build.py
```

This rewrites every page, canonical URL, the sitemap and robots.txt. Do not edit the
generated `index.html` files by hand: the next build overwrites them.

## Preview locally

```bash
python3 -m http.server 5188 --bind 127.0.0.1 --directory vehicle-services
```

## Deploy

Live (pre-launch, noindex): https://vahandesk.pages.dev, Cloudflare Pages project `vahandesk`.
When the real domain is connected, set `SITE["launched"] = True` and rebuild so search engines can index it.

Any static host works. For Cloudflare Pages, make a **new** Pages project, not the
`fasttagservice` one:

```bash
wrangler pages deploy <copy of vehicle-services without _build.py and README.md> --project-name=vahandesk --branch=main
```

`_headers` sets the security headers and keeps `/admin/` out of search engines.

## What is live and what is not

- **Live:** every page, the vehicle-number check form (with validation and a consent
  checkbox), the sample report and the policy pages.
- **Check flow:** until the backend exists, "Check now" opens WhatsApp with the vehicle number
  and service filled in, the same way the FASTag site works. Nothing is posted to the website.
- **Admin (`/admin/`):** a layout prototype with placeholder rows. It is not connected to
  any data and has no login. Do not link to it publicly.
- **Legal pages:** drafts. Get a lawyer to review them before launch (DPDP Act 2023 / DPDP Rules 2025).

## Next: backend (not built yet)

Order, payment (Razorpay webhook verified server-side), a provider gateway with
adapters for API Sathi, Eko and VerifyAll, encrypted report storage with 90-day expiry,
and the real admin. Before integrating, get each provider's written proof of authorised
data access and permission to resell, under MoRTH's data-sharing policy.
