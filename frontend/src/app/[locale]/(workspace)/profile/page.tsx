"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useAuth } from "@/features/auth/auth-context";
import { usePathname, useRouter } from "@/i18n/navigation";
import { ApiError } from "@/lib/api-client";
import { authService } from "@/services/auth.service";

export default function ProfilePage() {
    const t = useTranslations("workspace.profile");
    const tAuth = useTranslations("auth");
    const tCommon = useTranslations("common");
    const locale = useLocale();
    const pathname = usePathname();
    const router = useRouter();
    const { user, setUser } = useAuth();

    const [successMsg, setSuccessMsg] = useState<string | null>(null);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    const schema = z.object({
        first_name: z.string().trim().min(1, tAuth("errors.required")),
        last_name: z.string().trim().min(1, tAuth("errors.required")),
        phone_number: z.string().optional(),
        preferred_language: z.enum(["ar", "en"]),
    });

    type FormValues = z.infer<typeof schema>;

    const {
        register,
        handleSubmit,
        formState: { errors, isSubmitting },
    } = useForm<FormValues>({
        resolver: zodResolver(schema),
        defaultValues: {
            first_name: user?.first_name ?? "",
            last_name: user?.last_name ?? "",
            phone_number: user?.phone_number ?? "",
            preferred_language: user?.preferred_language ?? "ar",
        },
    });

    if (!user) return null;

    const onSubmit = async (values: FormValues) => {
        setSuccessMsg(null);
        setErrorMsg(null);
        try {
            const updated = await authService.updateProfile(values, locale);
            setUser(updated);
            setSuccessMsg(t("updatedSuccess"));

            if (updated.preferred_language !== locale) {
                router.replace(pathname, { locale: updated.preferred_language });
            }
        } catch (err) {
            setErrorMsg(
                err instanceof ApiError ? err.message : tAuth("errors.generic"),
            );
        }
    };

    return (
        <div className="space-y-6">
            <header className="space-y-2 border-b border-hairline pb-6">
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand">
                    {t("eyebrow")}
                </p>
                <h1 className="font-editorial text-3xl font-semibold text-ink">
                    {t("title")}
                </h1>
                <p className="text-sm text-ink-muted">{t("subtitle")}</p>
            </header>

            <Card className="bg-elevated p-6 sm:p-8">
                <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
                    {successMsg && <Alert variant="success">{successMsg}</Alert>}
                    {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

                    <div className="space-y-1.5">
                        <Label htmlFor="profile-email">{tAuth("fields.email")}</Label>
                        <Input
                            id="profile-email"
                            type="email"
                            dir="ltr"
                            value={user.email}
                            disabled
                        />
                        <p className="text-xs text-ink-muted">{t("emailNote")}</p>
                    </div>

                    <div className="grid gap-4 sm:grid-cols-2">
                        <div className="space-y-1.5">
                            <Label htmlFor="profile-first">{tAuth("fields.firstName")}</Label>
                            <Input
                                id="profile-first"
                                aria-invalid={Boolean(errors.first_name)}
                                {...register("first_name")}
                            />
                            {errors.first_name && (
                                <p className="text-xs text-danger">
                                    {errors.first_name.message}
                                </p>
                            )}
                        </div>

                        <div className="space-y-1.5">
                            <Label htmlFor="profile-last">{tAuth("fields.lastName")}</Label>
                            <Input
                                id="profile-last"
                                aria-invalid={Boolean(errors.last_name)}
                                {...register("last_name")}
                            />
                            {errors.last_name && (
                                <p className="text-xs text-danger">
                                    {errors.last_name.message}
                                </p>
                            )}
                        </div>
                    </div>

                    <div className="grid gap-4 sm:grid-cols-2">
                        <div className="space-y-1.5">
                            <Label htmlFor="profile-phone">
                                {tAuth("fields.phoneNumber")}
                            </Label>
                            <Input
                                id="profile-phone"
                                type="tel"
                                dir="ltr"
                                placeholder="+967 770 000 000"
                                {...register("phone_number")}
                            />
                        </div>

                        <div className="space-y-1.5">
                            <Label htmlFor="profile-lang">
                                {tAuth("fields.preferredLanguage")}
                            </Label>
                            <select
                                id="profile-lang"
                                className="flex h-11 w-full rounded-md border border-hairline bg-elevated px-3.5 text-sm text-ink focus-visible:border-brand focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/25"
                                {...register("preferred_language")}
                            >
                                <option value="ar">{tCommon("arabic")}</option>
                                <option value="en">{tCommon("english")}</option>
                            </select>
                        </div>
                    </div>

                    <div className="pt-2">
                        <Button type="submit" disabled={isSubmitting}>
                            {isSubmitting ? tCommon("saving") : tCommon("saveChanges")}
                        </Button>
                    </div>
                </form>
            </Card>
        </div>
    );
}