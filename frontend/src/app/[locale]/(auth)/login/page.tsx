"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/features/auth/auth-context";
import { Link, useRouter } from "@/i18n/navigation";
import { ApiError } from "@/lib/api-client";
import { authService } from "@/services/auth.service";

export default function LoginPage() {
    const t = useTranslations("auth");
    const locale = useLocale();
    const router = useRouter();
    const { setUser } = useAuth();
    const [serverError, setServerError] = useState<string | null>(null);

    const schema = z.object({
        email: z.string().email(t("errors.invalidEmail")),
        password: z.string().min(1, t("errors.required")),
    });

    type FormValues = z.infer<typeof schema>;

    const {
        register,
        handleSubmit,
        formState: { errors, isSubmitting },
    } = useForm<FormValues>({ resolver: zodResolver(schema) });

    const onSubmit = async (values: FormValues) => {
        setServerError(null);
        try {
            const profile = await authService.login(values, locale);
            setUser(profile);
            router.replace("/dashboard");
        } catch (err) {
            setServerError(
                err instanceof ApiError ? err.message : t("errors.generic"),
            );
        }
    };

    return (
        <div className="space-y-6">
            <div className="space-y-2">
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand">
                    {t("login.eyebrow")}
                </p>
                <h1 className="font-editorial text-3xl font-semibold text-ink">
                    {t("login.title")}
                </h1>
                <p className="text-sm text-ink-muted">{t("login.subtitle")}</p>
            </div>

            {serverError && <Alert variant="error">{serverError}</Alert>}

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
                <div className="space-y-1.5">
                    <Label htmlFor="login-email">{t("fields.email")}</Label>
                    <Input
                        id="login-email"
                        type="email"
                        dir="ltr"
                        autoComplete="email"
                        placeholder={t("fields.emailPlaceholder")}
                        aria-invalid={Boolean(errors.email)}
                        aria-describedby={errors.email ? "login-email-err" : undefined}
                        {...register("email")}
                    />
                    {errors.email && (
                        <p id="login-email-err" className="text-xs text-danger">
                            {errors.email.message}
                        </p>
                    )}
                </div>

                <div className="space-y-1.5">
                    <div className="flex items-center justify-between">
                        <Label htmlFor="login-password">{t("fields.password")}</Label>
                        <Link
                            href="/forgot-password"
                            className="text-xs font-medium text-brand hover:underline"
                        >
                            {t("login.forgotLink")}
                        </Link>
                    </div>
                    <Input
                        id="login-password"
                        type="password"
                        autoComplete="current-password"
                        aria-invalid={Boolean(errors.password)}
                        aria-describedby={errors.password ? "login-pw-err" : undefined}
                        {...register("password")}
                    />
                    {errors.password && (
                        <p id="login-pw-err" className="text-xs text-danger">
                            {errors.password.message}
                        </p>
                    )}
                </div>

                <Button type="submit" className="w-full" disabled={isSubmitting}>
                    {isSubmitting ? t("login.submitting") : t("login.submit")}
                </Button>
            </form>

            <p className="border-t border-hairline pt-5 text-sm text-ink-muted">
                {t("login.noAccount")}{" "}
                <Link
                    href="/register"
                    className="font-medium text-brand hover:underline"
                >
                    {t("login.registerLink")}
                </Link>
            </p>
        </div>
    );
}