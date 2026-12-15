"use client";

import { Globe } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";

import { usePathname, useRouter } from "@/i18n/navigation";

export function LocaleSwitcher() {
    const locale = useLocale();
    const t = useTranslations("common");
    const pathname = usePathname();
    const router = useRouter();
    const nextLocale = locale === "ar" ? "en" : "ar";

    return (
        <button
            type="button"
            onClick={() => router.replace(pathname, { locale: nextLocale })}
            className="inline-flex h-9 items-center gap-2 rounded-md border border-hairline bg-elevated px-3 text-xs font-medium text-ink transition-colors hover:border-brand hover:text-brand cursor-pointer"
        >
            <Globe className="h-3.5 w-3.5" aria-hidden="true" />
            <span>{t("switchLanguage")}</span>
        </button>
    );
}