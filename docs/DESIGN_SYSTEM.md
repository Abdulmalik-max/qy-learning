# Design System — The Learning Atelier

Implementation stack: **Tailwind CSS v4** + customized **shadcn/ui** components driven by semantic CSS variables.

## 1. Color Tokens

### Light Mode (Default — Warm Canvas)
| Token | Hex | Role |
| :--- | :--- | :--- |
| `--bg-canvas` | `#F4F0E8` | Primary page background |
| `--bg-surface` | `#EDE8DC` | Cards, panels, editorial callouts |
| `--bg-elevated` | `#FAF8F3` | Inputs, modals, popovers |
| `--ink-primary` | `#172B36` | Headings & primary body copy (WCAG AAA) |
| `--ink-muted` | `#4B5E68` | Secondary labels, captions, metadata |
| `--brand-primary` | `#176B65` | Deep Teal — primary buttons, active states |
| `--brand-primary-hover` | `#125651` | Primary button hover |
| `--brand-accent` | `#D18A67` | Terracotta Clay — editorial accents, focus rings |
| `--brand-sage` | `#A8B8A5` | Sage — progress indicators, calm success states |
| `--border-hairline` | `rgba(23, 43, 54, 0.14)` | Structural 1px dividers |
| `--status-error` | `#B43E32` | Form & system errors |

### Dark Mode (Deep Ink)
| Token | Hex | Role |
| :--- | :--- | :--- |
| `--bg-canvas` | `#0F1D24` | Primary dark background |
| `--bg-surface` | `#172B36` | Elevated panels & cards |
| `--bg-elevated` | `#1E3542` | Inputs & modals |
| `--ink-primary` | `#EDE8DC` | Primary text |
| `--ink-muted` | `#A3B4BC` | Secondary text |
| `--brand-primary` | `#238E86` | Teal adjusted for dark contrast |
| `--border-hairline` | `rgba(237, 232, 220, 0.14)` | Structural dividers |

## 2. Typography
- **English Display / Headings:** `Fraunces` (editorial variable serif)
- **English Body / UI:** `Plus Jakarta Sans`
- **Arabic Display / Headings:** `Amiri` (editorial serif) or `IBM Plex Sans Arabic` (SemiBold/Bold)
- **Arabic Body / UI:** `IBM Plex Sans Arabic` (line-height `1.7` for comfortable reading)

## 3. Spacing, Radius & Grid
- **Spacing Scale:** 4px base (`4, 8, 12, 16, 24, 32, 48, 64, 96`).
- **Grid:** 12-column responsive editorial grid, max container width `1280px`, `24px`–`32px` gutters.
- **Border Radius:** Crisp editorial corners (`6px` inputs/buttons, `10px` cards, `14px` modals)—never overly pill-bubbly SaaS cards.

## 4. Customized `shadcn/ui` Component Standards
- **Buttons:** Solid Deep Teal (`primary`), hairline-bordered Deep Ink (`outline`), subtle surface tint (`ghost`). Subtle `150ms` ease-out transitions.
- **Inputs & Forms:** Elevated warm background (`--bg-elevated`), `1px` hairline border, Terracotta/Teal focus ring, clear inline error text below fields.
- **Cards:** Flat `--bg-surface` with `1px solid var(--border-hairline)`, zero heavy drop shadows.
- **States:** Dedicated skeletons (`--bg-surface` shimmer), editorial empty states with clear next actions, and non-alarmist inline error banners.