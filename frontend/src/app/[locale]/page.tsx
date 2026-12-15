import { ArrowRight } from "lucide-react";
import { getTranslations } from "next-intl/server";

import { LocaleSwitcher } from "@/components/layout/locale-switcher";
import { ThemeToggle } from "@/components/layout/theme-toggle";
import { Link } from "@/i18n/navigation";

export default async function HomePage() {
    const t = await getTranslations();

    return (
        <main className="mx-auto flex min-h-screen max-w-6xl flex-col justify-between px-6 py-8">
            <header className="flex items-center justify-between border-b border-hairline pb-5">
                <div className="flex items-baseline gap-3">
                    <span className="font-editorial text-2xl font-semibold tracking-tight text-ink">
                        {t("brand.name")}
                    </span>
                    <span className="hidden text-xs text-ink-muted sm:inline">
                        {t("brand.atelier")}
                    </span>
                </div>

                <div className="flex items-center gap-2.5">
                    <LocaleSwitcher />
                    <ThemeToggle />
                    <Link
                        href="/login"
                        className="inline-flex h-9 items-center rounded-md bg-brand px-4 text-xs font-medium text-[#FAF8F3] transition-colors hover:bg-brand-hover"
                    >
                        {t("home.signIn")}
                    </Link>
                </div>
            </header>

            <section className="my-auto grid gap-10 py-16 lg:grid-cols-12 lg:items-end">
                <div className="space-y-6 lg:col-span-8">
                    <p className="text-xs font-semibold uppercase tracking-[0.2em] text-brand">
                        {t("home.eyebrow")}
                    </p>
                    <h1 className="font-editorial text-4xl font-semibold leading-tight text-ink sm:text-6xl">
                        {t("home.title")}
                    </h1>
                    <p className="max-w-xl text-lg text-ink-muted">
                        {t("home.subtitle")}
                    </p>

                    <div className="flex flex-wrap items-center gap-3 pt-2">
                        <Link
                            href="/register"
                            className="inline-flex h-11 items-center gap-2 rounded-md bg-brand px-6 text-sm font-medium text-[#FAF8F3] transition-colors hover:bg-brand-hover"
                        >
                            <span>{t("home.createAccount")}</span>
                            <ArrowRight className="h-4 w-4 rtl:rotate-180" aria-hidden="true" />
                        </Link>
                        <Link
                            href="/dashboard"
                            className="inline-flex h-11 items-center rounded-md border border-hairline bg-elevated px-5 text-sm font-medium text-ink transition-colors hover:border-brand hover:text-brand"
                        >
                            {t("home.openWorkspace")}
                        </Link>
                    </div>
                </div>
            </section>

            <footer className="border-t border-hairline pt-5 text-sm text-ink-muted">
                {t("brand.tagline")}
            </footer>
        </main>
    );
}