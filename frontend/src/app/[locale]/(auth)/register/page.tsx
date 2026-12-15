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
import type { PreferredLanguage } from "@/types/auth";

export default function RegisterPage() {
    const t = useTranslations("auth");
    const locale = useLocale() as PreferredLanguage;
    const router = useRouter();
    const { setUser } = useAuth();
    const [serverError, setServerError] = useState<string | null>(null);

    const schema = z
        .object({
            first_name: z.string().trim().min(1, t("errors.required")),
            last_name: z.string().trim().min(1, t("errors.required")),
            email: z.string().email(t("errors.invalidEmail")),
            phone_number: z.string().optional(),
            password: z.string().min(10, t("errors.passwordMin")),
            password_confirm: z.string().min(1, t("errors.required")),
        })
        .refine((data) => data.password === data.password_confirm, {
            message: t("errors.passwordMismatch"),
            path: ["password_confirm"],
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
            const profile = await authService.register(
                { ...values, preferred_language: locale },
                locale,
            );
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
                    {t("register.eyebrow")}
                </p>
                <h1 className="font-editorial text-3xl font-semibold text-ink">
                    {t("register.title")}
                </h1>
                <p className="text-sm text-ink-muted">{t("register.subtitle")}</p>
            </div>

            {serverError && <Alert variant="error">{serverError}</Alert>}

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
                <div className="grid gap-4 sm:grid-cols-2">
                    <div className="space-y-1.5">
                        <Label htmlFor="reg-first">{t("fields.firstName")}</Label>
                        <Input
                            id="reg-first"
                            autoComplete="given-name"
                            aria-invalid={Boolean(errors.first_name)}
                            {...register("first_name")}
                        />
                        {errors.first_name && (
                            <p className="text-xs text-danger">{errors.first_name.message}</p>
                        )}
                    </div>

                    <div className="space-y-1.5">
                        <Label htmlFor="reg-last">{t("fields.lastName")}</Label>
                        <Input
                            id="reg-last"
                            autoComplete="family-name"
                            aria-invalid={Boolean(errors.last_name)}
                            {...register("last_name")}
                        />
                        {errors.last_name && (
                            <p className="text-xs text-danger">{errors.last_name.message}</p>
                        )}
                    </div>
                </div>

                <div className="space-y-1.5">
                    <Label htmlFor="reg-email">{t("fields.email")}</Label>
                    <Input
                        id="reg-email"
                        type="email"
                        dir="ltr"
                        autoComplete="email"
                        placeholder={t("fields.emailPlaceholder")}
                        aria-invalid={Boolean(errors.email)}
                        {...register("email")}
                    />
                    {errors.email && (
                        <p className="text-xs text-danger">{errors.email.message}</p>
                    )}
                </div>

                <div className="space-y-1.5">
                    <Label htmlFor="reg-phone">{t("fields.phoneNumber")}</Label>
                    <Input
                        id="reg-phone"
                        type="tel"
                        dir="ltr"
                        autoComplete="tel"
                        placeholder="+967 770 000 000"
                        {...register("phone_number")}
                    />
                </div>

                <div className="space-y-1.5">
                    <Label htmlFor="reg-password">{t("fields.password")}</Label>
                    <Input
                        id="reg-password"
                        type="password"
                        autoComplete="new-password"
                        aria-invalid={Boolean(errors.password)}
                        {...register("password")}
                    />
                    {errors.password && (
                        <p className="text-xs text-danger">{errors.password.message}</p>
                    )}
                </div>

                <div className="space-y-1.5">
                    <Label htmlFor="reg-password-confirm">
                        {t("fields.passwordConfirm")}
                    </Label>
                    <Input
                        id="reg-password-confirm"
                        type="password"
                        autoComplete="new-password"
                        aria-invalid={Boolean(errors.password_confirm)}
                        {...register("password_confirm")}
                    />
                    {errors.password_confirm && (
                        <p className="text-xs text-danger">
                            {errors.password_confirm.message}
                        </p>
                    )}
                </div>

                <Button type="submit" className="w-full" disabled={isSubmitting}>
                    {isSubmitting ? t("register.submitting") : t("register.submit")}
                </Button>
            </form>

            <p className="border-t border-hairline pt-5 text-sm text-ink-muted">
                {t("register.hasAccount")}{" "}
                <Link href="/login" className="font-medium text-brand hover:underline">
                    {t("register.loginLink")}
                </Link>
            </p>
        </div>
    );
}