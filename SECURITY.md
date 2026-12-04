# Security policy

## Supported versions

Only the `main` branch receives security fixes. Older commits and branches are not maintained.

| Version | Supported |
|---------|-----------|
| `main`  | Yes       |
| Anything else | No  |

## Reporting a vulnerability

Please do not open a public issue for a security problem.

Report it privately in one of these ways:

1. **GitHub private reporting (preferred).** Open the repository's **Security** tab and choose **Report a vulnerability**. Only the maintainer can see the report.
2. **Email.** If you cannot use GitHub, contact the maintainer through the email address on the GitHub profile of the repository owner.

Please include:

- what the problem is and where it is (file, URL, or feature),
- the steps to reproduce it, or a proof of concept if you have one,
- the effect you expect it to have (for example, access to customer phone numbers or staff accounts).

Do not test against the live site or other people's data. Use a local copy with `DEBUG` on, or ask first.

## What to expect

- An acknowledgement within 7 days.
- A first assessment within 14 days, including whether the problem is accepted.
- A fix on `main` as soon as practical, and a note in `CHANGELOG.md` once it is merged.
- Credit in the changelog if you want it.

This is a small project maintained by one person, so timelines can slip. If you have not heard back after 14 days, please send a reminder.

## Scope

In scope:

- the Django application under `apps/`, `config/` and `templates/`,
- the forms, upload handling and admin pages,
- the Telegram notification code,
- dependencies listed in `requirements/`.

Out of scope:

- problems in third-party services (Telegram, GitHub, the hosting provider), unless our code makes them worse,
- social engineering of staff,
- denial-of-service by flooding the site,
- missing security headers on a local development server.

## Sensitive data

Customer phone numbers, staff accounts and the Telegram bot token are the things most worth protecting. If you find a way to read them, or a way to send messages as the store's bot, treat it as high priority.
