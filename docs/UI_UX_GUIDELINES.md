# UI/UX Guidelines — qy-learning

## 1. Experience Architecture
- **Authentication Experience (Milestone 1):** Asymmetric split-screen layout—left/start column presents an editorial Atelier statement, typographic ornament, and language/theme toggle; right/end column houses a calm, focused form with zero clutter.
- **Learning Workspace (Milestone 1 Baseline):** Feels like a personal study desk—personalized greeting, quick-resume placeholder for upcoming courses, account readiness status, and clean profile management.
- **Public Catalog (Future):** Magazine-style discovery with strong typographic hierarchy, clear instructor attribution, and calm filtering.
- **Instructor Studio & Admin Console (Future):** Structured editorial workspaces reusing the same token system and hairline-divided tables.

## 2. Accessibility Standards
- Minimum **WCAG 2.1 AA** contrast (`4.5:1` for body text, `3:1` for large text and UI controls).
- Every form control must have an explicit `<label>`, `aria-invalid`, and `aria-describedby` linked to validation messages.
- Full keyboard navigation with visible focus rings (`--brand-accent` or `--brand-primary`).

## 3. Responsive Breakpoints
- Mobile: `360px–639px` (single-column stacked editorial flow; auth split-panel collapses brand showcase into a compact header).
- Tablet: `640px–1023px` (2-column grids, collapsible workspace drawer).
- Desktop: `1024px+` (12-column editorial grid, persistent sidebar in workspace).

## 4. Motion Discipline
- Meaningful, restrained animations only (`150ms–250ms` cubic-bezier transitions for page reveals, tab switches, and button feedback).
- Respect `prefers-reduced-motion: reduce`.