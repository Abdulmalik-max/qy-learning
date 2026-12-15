"use client";

import { ArrowRight, CheckCircle2, Compass } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";

import { Card } from "@/components/ui/card";
import { useAuth } from "@/features/auth/auth-context";
import { Link } from "@/i18n/navigation";

export default function DashboardPage() {
    const t = useTranslations("workspace.dashboard");
    const tCommon = useTranslations("common");
    const locale = useLocale();
    const { user } = useAuth();

    if (!user) return null;

    const joinedFormatted = new Intl.DateTimeFormat(locale, {
        year: "numeric",
        month: "long",
        day: "numeric",
    }).format(new Date(user.date_joined));

    return (
        <div className="space-y-8">
            <header className="space-y-2 border-b border-hairline pb-6">
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand">
                    {t("eyebrow")}
                </p>
                <h1 className="font-editorial text-3xl font-semibold text-ink sm:text-4xl">
                    {t("greeting", { name: user.first_name })}
                </h1>
                <p className="max-w-2xl text-sm text-ink-muted">{t("subtitle")}</p>
            </header>

            {/* Account Readiness Summary */}
            <section className="grid gap-4 sm:grid-cols-3">
                <Card className="space-y-1.5">
                    <p className="text-xs font-medium text-ink-muted">
                        {t("accountStatus")}
                    </p>
                    <p className="flex items-center gap-2 text-base font-semibold text-brand">
                        <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
                        <span>{t("activeLearner")}</span>
                    </p>
                </Card>

                <Card className="space-y-1.5">
                    <p className="text-xs font-medium text-ink-muted">
                        {t("memberSince")}
                    </p>
                    <p className="text-base font-semibold text-ink">{joinedFormatted}</p>
                </Card>

                <Card className="space-y-1.5">
                    <p className="text-xs font-medium text-ink-muted">{t("language")}</p>
                    <p className="text-base font-semibold text-ink">
                        {user.preferred_language === "ar"
                            ? tCommon("arabic")
                            : tCommon("english")}
                    </p>
                </Card>
            </section>

            {/* Editorial Study Desk Empty State */}
            <Card className="space-y-5 bg-elevated p-8">
                <div className="inline-flex h-10 w-10 items-center justify-center rounded-md bg-surface text-brand">
                    <Compass className="h-5 w-5" aria-hidden="true" />
                </div>
                <div className="space-y-2">
                    <h2 className="font-editorial text-2xl font-semibold text-ink">
                        {t("coursesTitle")}
                    </h2>
                    <p className="max-w-xl text-sm leading-relaxed text-ink-muted">
                        {t("coursesEmpty")}
                    </p>
                </div>
                <div>
                    <Link
                        href="/profile"
                        className="inline-flex h-10 items-center gap-2 rounded-md bg-brand px-5 text-sm font-medium text-[#FAF8F3] transition-colors hover:bg-brand-hover"
                    >
                        <span>{t("profileCta")}</span>
                        <ArrowRight className="h-4 w-4 rtl:rotate-180" aria-hidden="true" />
                    </Link>
                </div>
            </Card>

            {/* Upcoming Atelier Milestones */}
            <Card className="space-y-4">
                <h3 className="font-editorial text-xl font-semibold text-ink">
                    {t("roadmapTitle")}
                </h3>
                <ul className="space-y-2.5 text-sm text-ink-muted">
                    <li className="flex items-start gap-2.5">
                        <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />
                        <span>{t("roadmapItems.one")}</span>
                    </li>
                    <li className="flex items-start gap-2.5">
                        <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />
                        <span>{t("roadmapItems.two")}</span>
                    </li>
                    <li className="flex items-start gap-2.5">
                        <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />
                        <span>{t("roadmapItems.three")}</span>
                    </li>
                </ul>
            </Card>
        </div>
    );
}