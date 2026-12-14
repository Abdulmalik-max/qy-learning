# RTL & Localization Guidelines — qy-learning

## 1. Routing & Directionality
- Powered by `next-intl` with explicit locale segments: `/ar/...` (default) and `/en/...`.
- `frontend/src/app/[locale]/layout.tsx` sets `<html lang={locale} dir={locale === "ar" ? "rtl" : "ltr"}>` on the server so there is zero layout flash on hydration.

## 2. Mandatory CSS Logical Properties
Never use physical horizontal classes in Tailwind CSS:

| Avoid (Physical) | Use Instead (Logical) |
| :--- | :--- |
| `ml-*` / `mr-*` | `ms-*` / `me-*` |
| `pl-*` / `pr-*` | `ps-*` / `pe-*` |
| `left-*` / `right-*` | `start-*` / `end-*` |
| `text-left` / `text-right` | `text-start` / `text-end` |
| `border-l` / `border-r` | `border-s` / `border-e` |
| `rounded-l-*` / `rounded-r-*` | `rounded-s-*` / `rounded-e-*` |

## 3. Directional Iconography
- Mirror directional icons (arrows, chevrons, back/next indicators, sidebar collapse icons) in RTL using `rtl:rotate-180`.
- Do **not** mirror non-directional icons (checkmarks, clocks, search magnifying glasses, play buttons).

## 4. Typography & Formatting
- Load `IBM Plex Sans Arabic` and `Amiri` via `next/font/google` and bind them to `[dir="rtl"]` CSS font variables.
- Use `Intl.DateTimeFormat` and `Intl.NumberFormat` bound to the active locale.
- Sync user `preferred_language` (`ar` | `en`) with the backend profile (`PATCH /api/v1/auth/me/`) and send `Accept-Language` headers on API requests so backend validation messages can localize cleanly.