# Security Architecture — qy-learning

## 1. Authentication & Session Model
- **Zero `localStorage` Tokens:** Access and refresh JWTs are stored exclusively in `HttpOnly` cookies (`qy_access`, `qy_refresh`).
- **Token Lifetimes:** Access token = 15 minutes; Refresh token = 7 days.
- **Rotation & Revocation:** `ROTATE_REFRESH_TOKENS=True` and `BLACKLIST_AFTER_ROTATION=True` backed by `rest_framework_simplejwt.token_blacklist`. Logout blacklists the refresh token and clears cookies.
- **Inactive User Enforcement:** Login and token refresh both verify `user.is_active is True`.

## 2. CSRF & CORS Protection
- Custom `CookieJWTAuthentication` enforces Django's CSRF check on all unsafe HTTP methods (`POST`, `PUT`, `PATCH`, `DELETE`).
- `GET /api/v1/auth/csrf/` issues the `csrftoken` cookie for the Next.js frontend to send via `X-CSRFToken`.
- `CORS_ALLOW_CREDENTIALS=True` with explicit `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS` from environment variables.

## 3. Password & Account Hardening
- Passwords hashed using Django's PBKDF2-SHA256 (or Argon2id when `argon2-cffi` is enabled) with Django's built-in password validators enforced on registration and reset.
- `POST /api/v1/auth/password-reset/` always returns a generic `200 OK` response regardless of whether the email exists, preventing account enumeration.
- Reset tokens use Django's single-use, time-bounded `PasswordResetTokenGenerator`.

## 4. Rate Limiting (Redis-Backed)
DRF scoped throttles protect sensitive endpoints:
- `auth_register`: `5/hour` per IP
- `auth_login`: `10/minute` per IP
- `auth_password_reset`: `5/hour` per IP
- `auth_token_refresh`: `30/minute` per IP

## 5. Upload & Secret Hygiene
- Profile avatars validated for file size (max 2 MB), allowed extensions (`jpg`, `jpeg`, `png`, `webp`), and Pillow image verification.
- Zero credentials in Git; all secrets injected via `.env` / host environment variables.

## 6. Future Payment Security Rules
- All payment verifications happen server-side against official provider APIs.
- Webhook endpoints must verify cryptographic signatures and enforce idempotency keys to process duplicate webhooks safely.