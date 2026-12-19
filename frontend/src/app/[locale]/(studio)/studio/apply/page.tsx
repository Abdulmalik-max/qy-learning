"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowRight, CheckCircle2, Clock, ShieldAlert } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useAuth } from "@/features/auth/auth-context";
import { Link } from "@/i18n/navigation";
import { ApiError } from "@/lib/api-client";
import { instructorService } from "@/services/instructor.service";
import type { InstructorProfile } from "@/types/instructor";

export default function InstructorApplyPage() {
    const t = useTranslations("studio.apply");
    const tAuth = useTranslations("auth.errors");
    const tCommon = useTranslations("common");
    const locale = useLocale();
    const { refreshUser } = useAuth();

    const [profile, setProfile] = useState<InstructorProfile | null>(null);
    const [loadingProfile, setLoadingProfile] = useState(true);
    const [successMsg, setSuccessMsg] = useState<string | null>(null);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    const schema = z.object({
        headline: z.string().trim().min(1, tAuth("required")).max(160),
        expertise: z.string().trim().min(1, tAuth("required")).max(255),
        bio: z.string().trim().min(20, t("bioMin")),
        website_url: z
            .string()
            .trim()
            .url()
            .or(z.literal(""))
            .optional(),
    });

    type FormValues = z.infer<typeof schema>;

    const {
        register,
        handleSubmit,
        reset,
        formState: { errors, isSubmitting },
    } = useForm<FormValues>({ resolver: zodResolver(schema) });

    useEffect(() => {
        let active = true;
        (async () => {
            try {
                const data = await instructorService.getMe(locale);
                if (!active) return;
                setProfile(data);
                reset({
                    headline: data.headline,
                    expertise: data.expertise,
                    bio: data.bio,
                    website_url: data.website_url || "",
                });
            } catch (err) {
                if (err instanceof ApiError && err.status === 404) {
                    setProfile(null);
                }
            } finally {
                if (active) setLoadingProfile(false);
            }
        })();
        return () => {
            active = false;
        };
    }, [locale, reset]);

    const onSubmit = async (values: FormValues) => {
        setErrorMsg(null);
        setSuccessMsg(null);
        try {
            const updated = await instructorService.apply(values, locale);
            setProfile(updated);
            setSuccessMsg(t("submittedSuccess"));
            await refreshUser();
        } catch (err) {
            setErrorMsg(err instanceof ApiError ? err.message : tAuth("generic"));
        }
    };

    if (loadingProfile) {
        return <p className="text-sm text-ink-muted">{tCommon("loading")}</p>;
    }

    const canSubmitForm = !profile || profile.status === "rejected";

    return (
        <div className="space-y-8">
            <header className="space-y-2 border-b border-hairline pb-6">
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand">
                    {t("eyebrow")}
                </p>
                <h1 className="font-editorial text-3xl font-semibold text-ink sm:text-4xl">
                    {t("title")}
                </h1>
                <p className="max-w-2xl text-sm text-ink-muted">{t("subtitle")}</p>
            </header>

            {successMsg && <Alert variant="success">{successMsg}</Alert>}
            {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

            {profile?.status === "approved" && (
                <Card className="space-y-5 bg-elevated p-8">
                    <div className="flex items-center gap-3 text-brand">
                        <CheckCircle2 className="h-5 w-5" aria-hidden="true" />
                        <h2 className="font-editorial text-2xl font-semibold text-ink">
                            {t("approvedTitle")}
                        </h2>
                    </div>
                    <p className="max-w-xl text-sm text-ink-muted">{t("approvedBody")}</p>
                    <div className="space-y-1 border-t border-hairline pt-4 text-sm">
                        <p className="font-medium text-ink">{profile.headline}</p>
                        <p className="text-ink-muted">{profile.expertise}</p>
                    </div>
                    <div>
                        <Link
                            href="/studio"
                            className="inline-flex h-10 items-center gap-2 rounded-md bg-brand px-5 text-sm font-medium text-[#FAF8F3] transition-colors hover:bg-brand-hover"
                        >
                            <span>{t("openStudio")}</span>
                            <ArrowRight className="h-4 w-4 rtl:rotate-180" aria-hidden="true" />
                        </Link>
                    </div>
                </Card>
            )}

            {profile?.status === "pending" && (
                <Card className="space-y-4 bg-elevated p-8">
                    <div className="flex items-center gap-3 text-accent">
                        <Clock className="h-5 w-5" aria-hidden="true" />
                        <h2 className="font-editorial text-2xl font-semibold text-ink">
                            {t("pendingTitle")}
                        </h2>
                    </div>
                    <p className="max-w-xl text-sm text-ink-muted">{t("pendingBody")}</p>
                    <div className="space-y-1.5 border-t border-hairline pt-4 text-sm">
                        <p className="font-medium text-ink">{profile.headline}</p>
                        <p className="text-ink-muted">{profile.expertise}</p>
                        <p className="text-ink-muted">{profile.bio}</p>
                    </div>
                </Card>
            )}

            {profile?.status === "suspended" && (
                <Card className="space-y-3 border-danger/30 bg-elevated p-8">
                    <div className="flex items-center gap-3 text-danger">
                        <ShieldAlert className="h-5 w-5" aria-hidden="true" />
                        <h2 className="font-editorial text-2xl font-semibold text-ink">
                            {t("suspendedTitle")}
                        </h2>
                    </div>
                    <p className="text-sm text-ink-muted">{t("suspendedBody")}</p>
                </Card>
            )}

            {profile?.status === "rejected" && (
                <Alert variant="error" className="space-y-1">
                    <p className="font-semibold">{t("rejectedTitle")}</p>
                    {profile.rejection_reason && (
                        <p>
                            {t("rejectedReasonLabel")} {profile.rejection_reason}
                        </p>
                    )}
                </Alert>
            )}

            {canSubmitForm && (
                <Card className="bg-elevated p-6 sm:p-8">
                    <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
                        <div className="space-y-1.5">
                            <Label htmlFor="inst-headline">{t("headline")}</Label>
                            <Input
                                id="inst-headline"
                                placeholder={t("headlinePlaceholder")}
                                aria-invalid={Boolean(errors.headline)}
                                {...register("headline")}
                            />
                            {errors.headline && (
                                <p className="text-xs text-danger">{errors.headline.message}</p>
                            )}
                        </div>

                        <div className="space-y-1.5">
                            <Label htmlFor="inst-expertise">{t("expertise")}</Label>
                            <Input
                                id="inst-expertise"
                                placeholder={t("expertisePlaceholder")}
                                aria-invalid={Boolean(errors.expertise)}
                                {...register("expertise")}
                            />
                            {errors.expertise && (
                                <p className="text-xs text-danger">{errors.expertise.message}</p>
                            )}
                        </div>

                        <div className="space-y-1.5">
                            <Label htmlFor="inst-bio">{t("bio")}</Label>
                            <Textarea
                                id="inst-bio"
                                rows={5}
                                placeholder={t("bioPlaceholder")}
                                aria-invalid={Boolean(errors.bio)}
                                {...register("bio")}
                            />
                            {errors.bio && (
                                <p className="text-xs text-danger">{errors.bio.message}</p>
                            )}
                        </div>

                        <div className="space-y-1.5">
                            <Label htmlFor="inst-website">{t("websiteUrl")}</Label>
                            <Input
                                id="inst-website"
                                type="url"
                                dir="ltr"
                                placeholder="https://example.com"
                                aria-invalid={Boolean(errors.website_url)}
                                {...register("website_url")}
                            />
                            {errors.website_url && (
                                <p className="text-xs text-danger">
                                    {errors.website_url.message}
                                </p>
                            )}
                        </div>

                        <Button type="submit" disabled={isSubmitting}>
                            {isSubmitting
                                ? t("submitting")
                                : profile?.status === "rejected"
                                    ? t("resubmit")
                                    : t("submit")}
                        </Button>
                    </form>
                </Card>
            )}
        </div>
    );
}