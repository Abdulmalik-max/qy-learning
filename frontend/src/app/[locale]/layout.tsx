import type { Metadata } from "next";
import { Amiri, Fraunces, IBM_Plex_Sans_Arabic, Plus_Jakarta_Sans } from "next/font/google";
import { notFound } from "next/navigation";
import { NextIntlClientProvider, hasLocale } from "next-intl";
import { getMessages } from "next-intl/server";
import { AuthProvider } from "@/features/auth/auth-context";

import { routing } from "@/i18n/routing";
import "@/styles/globals.css";

const fraunces = Fraunces({
    subsets: ["latin"],
    variable: "--font-display",
    display: "swap",
});

const plusJakarta = Plus_Jakarta_Sans({
    subsets: ["latin"],
    variable: "--font-body",
    display: "swap",
});

const amiri = Amiri({
    subsets: ["arabic"],
    weight: ["400", "700"],
    variable: "--font-arabic-display",
    display: "swap",
});

const ibmArabic = IBM_Plex_Sans_Arabic({
    subsets: ["arabic"],
    weight: ["400", "500", "600", "700"],
    variable: "--font-arabic-body",
    display: "swap",
});

export const metadata: Metadata = {
    title: "qy-learning — The Learning Atelier",
    description: "An original bilingual multi-instructor educational marketplace.",
};

export default async function LocaleLayout({
    children,
    params,
}: Readonly<{
    children: React.ReactNode;
    params: Promise<{ locale: string }>;
}>) {
    const { locale } = await params;

    if (!hasLocale(routing.locales, locale)) {
        notFound();
    }

    const messages = await getMessages();
    const dir = locale === "ar" ? "rtl" : "ltr";

    return (
        <html
            lang={locale}
            dir={dir}
            className={`${fraunces.variable} ${plusJakarta.variable} ${amiri.variable} ${ibmArabic.variable}`}
            suppressHydrationWarning
        >
            <body className="min-h-screen bg-canvas text-ink antialiased">
                <NextIntlClientProvider messages={messages}>
                    <AuthProvider>{children}</AuthProvider>
                </NextIntlClientProvider>
            </body>
        </html>
    );
}