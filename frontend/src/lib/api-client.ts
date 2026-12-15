const API_BASE_URL =
    process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ||
    "http://localhost:8000/api/v1";

export class ApiError extends Error {
    status: number;
    fieldErrors: Record<string, string[]>;

    constructor(
        message: string,
        status: number,
        fieldErrors: Record<string, string[]> = {},
    ) {
        super(message);
        this.name = "ApiError";
        this.status = status;
        this.fieldErrors = fieldErrors;
    }
}

function readCookie(name: string): string | null {
    if (typeof document === "undefined") return null;
    const match = document.cookie
        .split("; ")
        .find((row) => row.startsWith(`${name}=`));
    return match ? decodeURIComponent(match.split("=")[1]) : null;
}

async function ensureCsrfToken(): Promise<string | null> {
    const existing = readCookie("csrftoken");
    if (existing) return existing;

    await fetch(`${API_BASE_URL}/auth/csrf/`, {
        method: "GET",
        credentials: "include",
    });
    return readCookie("csrftoken");
}

function extractApiError(status: number, data: unknown): ApiError {
    if (data && typeof data === "object") {
        const record = data as Record<string, unknown>;
        if (typeof record.detail === "string") {
            return new ApiError(record.detail, status);
        }

        const fieldErrors: Record<string, string[]> = {};
        let firstMessage = "Request failed.";

        for (const [key, value] of Object.entries(record)) {
            if (Array.isArray(value) && value.length > 0) {
                fieldErrors[key] = value.map(String);
                if (firstMessage === "Request failed.") {
                    firstMessage = String(value[0]);
                }
            } else if (typeof value === "string") {
                fieldErrors[key] = [value];
                if (firstMessage === "Request failed.") {
                    firstMessage = value;
                }
            }
        }

        return new ApiError(firstMessage, status, fieldErrors);
    }

    return new ApiError("Request failed.", status);
}

interface RequestOptions extends RequestInit {
    skipRefresh?: boolean;
    locale?: string;
}

let refreshPromise: Promise<boolean> | null = null;

async function attemptTokenRefresh(): Promise<boolean> {
    if (!refreshPromise) {
        refreshPromise = (async () => {
            try {
                const csrfToken = await ensureCsrfToken();
                const headers: Record<string, string> = {};
                if (csrfToken) headers["X-CSRFToken"] = csrfToken;

                const res = await fetch(`${API_BASE_URL}/auth/token/refresh/`, {
                    method: "POST",
                    credentials: "include",
                    headers,
                });
                return res.ok;
            } catch {
                return false;
            } finally {
                refreshPromise = null;
            }
        })();
    }
    return refreshPromise;
}

export async function apiFetch<T>(
    path: string,
    options: RequestOptions = {},
): Promise<T> {
    const {
        skipRefresh = false,
        locale,
        headers: customHeaders,
        ...rest
    } = options;
    const method = (rest.method || "GET").toUpperCase();
    const isUnsafe = !["GET", "HEAD", "OPTIONS"].includes(method);

    const headers = new Headers(customHeaders);
    if (!(rest.body instanceof FormData) && !headers.has("Content-Type")) {
        headers.set("Content-Type", "application/json");
    }
    if (locale) {
        headers.set("Accept-Language", locale);
    }

    if (isUnsafe) {
        const csrfToken = await ensureCsrfToken();
        if (csrfToken) {
            headers.set("X-CSRFToken", csrfToken);
        }
    }

    const response = await fetch(`${API_BASE_URL}${path}`, {
        ...rest,
        method,
        headers,
        credentials: "include",
    });

    if (response.status === 401 && !skipRefresh) {
        const refreshed = await attemptTokenRefresh();
        if (refreshed) {
            return apiFetch<T>(path, { ...options, skipRefresh: true });
        }
    }

    const text = await response.text();
    const data = text ? JSON.parse(text) : null;

    if (!response.ok) {
        throw extractApiError(response.status, data);
    }

    return data as T;
}
