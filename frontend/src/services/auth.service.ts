import { apiFetch } from "@/lib/api-client";
import type {
    LoginPayload,
    PasswordResetConfirmPayload,
    RegisterPayload,
    UpdateProfilePayload,
    UserProfile,
} from "@/types/auth";

export const authService = {
    register(payload: RegisterPayload, locale?: string) {
        return apiFetch<UserProfile>("/auth/register/", {
            method: "POST",
            body: JSON.stringify(payload),
            skipRefresh: true,
            locale,
        });
    },

    login(payload: LoginPayload, locale?: string) {
        return apiFetch<UserProfile>("/auth/login/", {
            method: "POST",
            body: JSON.stringify(payload),
            skipRefresh: true,
            locale,
        });
    },

    logout() {
        return apiFetch<{ detail: string }>("/auth/logout/", {
            method: "POST",
            skipRefresh: true,
        });
    },

    me(locale?: string) {
        return apiFetch<UserProfile>("/auth/me/", {
            method: "GET",
            locale,
        });
    },

    updateProfile(payload: UpdateProfilePayload, locale?: string) {
        return apiFetch<UserProfile>("/auth/me/", {
            method: "PATCH",
            body: JSON.stringify(payload),
            locale,
        });
    },

    requestPasswordReset(email: string, locale?: string) {
        return apiFetch<{ detail: string }>("/auth/password-reset/", {
            method: "POST",
            body: JSON.stringify({ email }),
            skipRefresh: true,
            locale,
        });
    },

    confirmPasswordReset(payload: PasswordResetConfirmPayload, locale?: string) {
        return apiFetch<{ detail: string }>("/auth/password-reset/confirm/", {
            method: "POST",
            body: JSON.stringify(payload),
            skipRefresh: true,
            locale,
        });
    },
};