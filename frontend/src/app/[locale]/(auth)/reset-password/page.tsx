"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useSearchParams } from "next/navigation";
import { useLocale, useTranslations } from "next-intl";
import { Suspense, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Link } from "@/i18n/navigation";
import { ApiError } from "@/lib/api-client";
import { authService } from "@/services/auth.service";

function ResetPasswordForm() {
    const t = useTranslations("auth");
    const tCommon = useTranslations("common");
    const locale = useLocale();
    const searchParams = useSearchParams();
    const uid = searchParams.get("uid") || "";
    const token = searchParams.get("token") || "";

    const [completed, setCompleted] = useState(false);
    const [serverError, setServerError] = useState<string | null>(null);

    const schema = z
        .object({
            new_password: z.string().min(10, t("errors.passwordMin")),
            new_password_confirm: z.string().min(1, t("errors.required")),
        })
        .refine((d) => d.new_password === d.new_password_confirm, {
            message: t("errors.passwordMismatch"),
            path: ["new_password_confirm"],
        });

    type FormValues = z.infer<typeof schema>;

    const {
        register,
        handleSubmit,
        formState: { errors, isSubmitting },
    } = useForm<FormValues>({ resolver: zodResolver(schema) });

    const hasValidParams = Boolean(uid && token);

    const onSubmit = async (values: FormValues) => {
        setServerError(null);
        try {
            await authService.confirmPasswordReset(
                { uid, token, ...values },
                locale,
            );
            setCompleted(true);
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
                    {t("reset.eyebrow")}
                </p>
                <h1 className="font-editorial text-3xl font-semibold text-ink">
                    {t("reset.title")}
                </h1>
                <p className="text-sm text-ink-muted">{t("reset.subtitle")}</p>
            </div>

            {!hasValidParams && <Alert variant="error">{t("reset.invalidLink")}</Alert>}
            {serverError && <Alert variant="error">{serverError}</Alert>}
            {completed && <Alert variant="success">{t("reset.success")}</Alert>}

            {hasValidParams && !completed && (
                <form onSubmit={handleSubmit(onSubmit)} className="space-y-4" noValidate>
                    <div className="space-y-1.5">
                        <Label htmlFor="reset-pw">{t("fields.newPassword")}</Label>
                        <Input
                            id="reset-pw"
                            type="password"
                            autoComplete="new-password"
                            aria-invalid={Boolean(errors.new_password)}
                            {...register("new_password")}
                        />
                        {errors.new_password && (
                            <p className="text-xs text-danger">
                                {errors.new_password.message}
                            </p>
                        )}
                    </div>

                    <div className="space-y-1.5">
                        <Label htmlFor="reset-pw-confirm">
                            {t("fields.newPasswordConfirm")}
                        </Label>
                        <Input
                            id="reset-pw-confirm"
                            type="password"
                            autoComplete="new-password"
                            aria-invalid={Boolean(errors.new_password_confirm)}
                            {...register("new_password_confirm")}
                        />
                        {errors.new_password_confirm && (
                            <p className="text-xs text-danger">
                                {errors.new_password_confirm.message}
                            </p>
                        )}
                    </div>

                    <Button type="submit" className="w-full" disabled={isSubmitting}>
                        {isSubmitting ? t("reset.submitting") : t("reset.submit")}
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

export default function ResetPasswordPage() {
    const tCommon = useTranslations("common");
    return (
        <Suspense fallback={<p className="text-sm text-ink-muted">{tCommon("loading")}</p>}>
            <ResetPasswordForm />
        </Suspense>
    );
}