"use client";

import { useTranslations } from "next-intl";
import { useEffect, type ReactNode } from "react";

import { LocaleSwitcher } from "@/components/layout/locale-switcher";
import { ThemeToggle } from "@/components/layout/theme-toggle";
import { useAuth } from "@/features/auth/auth-context";
import { Link, useRouter } from "@/i18n/navigation";

export default function AuthLayout({ children }: { children: ReactNode }) {
    const t = useTranslations();
    const { user, isLoading } = useAuth();
    const router = useRouter();

    useEffect(() => {
        if (!isLoading && user) {
            router.replace("/dashboard");
        }
    }, [isLoading, user, router]);

    return (
        <div className="grid min-h-screen lg:grid-cols-12">
            {/* Editorial Atelier Showcase Panel */}
            <aside className="flex flex-col justify-between border-b border-hairline bg-surface p-6 lg:col-span-5 lg:border-b-0 lg:border-e lg:p-12">
                <div className="flex items-center justify-between">
                    <Link
                        href="/"
                        className="font-editorial text-2xl font-semibold tracking-tight text-ink"
                    >
                        {t("brand.name")}
                    </Link>
                    <div className="flex items-center gap-2 lg:hidden">
                        <LocaleSwitcher />
                        <ThemeToggle />
                    </div>
                </div>

                <div className="my-10 space-y-5 lg:my-auto">
                    <div className="h-0.5 w-12 bg-accent" aria-hidden="true" />
                    <blockquote className="font-editorial text-2xl leading-snug text-ink sm:text-3xl">
                        “{t("auth.asideQuote")}”
                    </blockquote>
                    <p className="max-w-sm text-sm leading-relaxed text-ink-muted">
                        {t("auth.asideCaption")}
                    </p>
                </div>

                <p className="hidden text-xs text-ink-muted lg:block">
                    {t("brand.tagline")}
                </p>
            </aside>

            {/* Focused Form Column */}
            <main className="flex flex-col justify-between bg-canvas p-6 lg:col-span-7 lg:p-12">
                <div className="hidden items-center justify-end gap-2 lg:flex">
                    <LocaleSwitcher />
                    <ThemeToggle />
                </div>

                <div className="mx-auto my-auto w-full max-w-md py-8">{children}</div>

                <div className="h-4" aria-hidden="true" />
            </main>
        </div>
    );
}