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
import { Link } from "@/i18n/navigation";
import { ApiError } from "@/lib/api-client";
import { authService } from "@/services/auth.service";

export default function ForgotPasswordPage() {
    const t = useTranslations("auth");
    const tCommon = useTranslations("common");
    const locale = useLocale();
    const [submitted, setSubmitted] = useState(false);
    const [serverError, setServerError] = useState<string | null>(null);

    const schema = z.object({
        email: z.string().email(t("errors.invalidEmail")),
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
            await authService.requestPasswordReset(values.email, locale);
            setSubmitted(true);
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
                    {t("forgot.eyebrow")}
                </p>
                <h1 className="font-editorial text-3xl font-semibold text-ink">
                    {t("forgot.title")}
                </h1>
                <p className="text-sm text-ink-muted">{t("forgot.subtitle")}</p>
            </div>

            {serverError && <Alert variant="error">{serverError}</Alert>}
            {submitted && <Alert variant="success">{t("forgot.success")}</Alert>}

            {!submitted && (
                <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
                    <div className="space-y-1.5">
                        <Label htmlFor="forgot-email">{t("fields.email")}</Label>
                        <Input
                            id="forgot-email"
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

                    <Button type="submit" className="w-full" disabled={isSubmitting}>
                        {isSubmitting ? t("forgot.submitting") : t("forgot.submit")}
                    </Button>
                </form>
            )}

            <p className="border-t border-hairline pt-5 text-sm">
                <Link href="/login" className="font-medium text-brand hover:underline">
                    {tCommon("backToLogin")}
                </Link>
            </p>
        </div>
    );
}