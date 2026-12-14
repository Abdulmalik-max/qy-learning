import Link from "next/link";
import { getLocale, getTranslations } from "next-intl/server";

export default async function HomePage() {
    const locale = await getLocale();
    const t = await getTranslations();
    const nextLocale = locale === "ar" ? "en" : "ar";

    return (
        <main className="mx-auto flex min-h-screen max-w-5xl flex-col justify-between px-6 py-10">
            <header className="flex items-center justify-between border-b border-hairline pb-5">
                <span className="font-editorial text-2xl font-semibold tracking-tight text-ink">
                    {t("brand.name")}
                </span>
                <Link
                    href={`/${nextLocale}`}
                    className="rounded-md border border-hairline bg-surface px-4 py-1.5 text-sm font-medium text-ink transition hover:border-brand hover:text-brand"
                >
                    {t("home.switchLanguage")}
                </Link>
            </header>

            <section className="my-auto max-w-2xl space-y-6 py-16">
                <p className="text-xs font-semibold uppercase tracking-[0.2em] text-brand">
                    {t("home.eyebrow")}
                </p>
                <h1 className="font-editorial text-4xl font-semibold leading-tight text-ink sm:text-5xl">
                    {t("home.title")}
                </h1>
                <p className="text-lg text-ink-muted">{t("home.subtitle")}</p>
            </section>

            <footer className="border-t border-hairline pt-5 text-sm text-ink-muted">
                {t("brand.tagline")}
            </footer>
        </main>
    );
}