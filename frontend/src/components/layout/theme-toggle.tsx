"use client";

import { Moon, Sun } from "lucide-react";
import { useTranslations } from "next-intl";
import { useEffect, useState } from "react";

export function ThemeToggle() {
    const t = useTranslations("common");
    const [dark, setDark] = useState(false);

    useEffect(() => {
        setDark(document.documentElement.classList.contains("dark"));
    }, []);

    const toggle = () => {
        const next = !dark;
        setDark(next);
        document.documentElement.classList.toggle("dark", next);
    };

    return (
        <button
            type="button"
            onClick={toggle}
            aria-label={t("toggleTheme")}
            className="inline-flex h-9 w-9 items-center justify-center rounded-md border border-hairline bg-elevated text-ink transition-colors hover:border-brand hover:text-brand cursor-pointer"
        >
            {dark ? (
                <Sun className="h-4 w-4" aria-hidden="true" />
            ) : (
                <Moon className="h-4 w-4" aria-hidden="true" />
            )}
        </button>
    );
}