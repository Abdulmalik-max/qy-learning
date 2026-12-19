"use client";

import {
    ArrowLeft,
    BookMarked,
    FilePlus2,
    GraduationCap,
    LogOut,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { useEffect, type ReactNode } from "react";

import { LocaleSwitcher } from "@/components/layout/locale-switcher";
import { ThemeToggle } from "@/components/layout/theme-toggle";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/features/auth/auth-context";
import { Link, usePathname, useRouter } from "@/i18n/navigation";
import { cn } from "@/lib/utils";

export default function StudioLayout({ children }: { children: ReactNode }) {
    const t = useTranslations();
    const { user, isLoading, logout } = useAuth();
    const pathname = usePathname();
    const router = useRouter();

    const isApplyRoute = pathname === "/studio/apply";
    const isApproved = user?.instructor_status === "approved";

    useEffect(() => {
        if (isLoading) return;
        if (!user) {
            router.replace("/login");
            return;
        }
        if (!isApproved && !isApplyRoute) {
            router.replace("/studio/apply");
        }
    }, [isLoading, user, isApproved, isApplyRoute, router]);

    if (isLoading || !user || (!isApproved && !isApplyRoute)) {
        return (
            <div className="flex min-h-screen items-center justify-center bg-canvas">
                <p className="text-sm text-ink-muted">{t("common.loading")}</p>
            </div>
        );
    }

    const navItems = isApproved
        ? [
            { href: "/studio", label: t("studio.nav.courses"), icon: BookMarked },
            {
                href: "/studio/courses/new",
                label: t("studio.nav.newCourse"),
                icon: FilePlus2,
            },
            {
                href: "/studio/apply",
                label: t("studio.nav.application"),
                icon: GraduationCap,
            },
        ]
        : [
            {
                href: "/studio/apply",
                label: t("studio.nav.application"),
                icon: GraduationCap,
            },
        ];

    const handleLogout = async () => {
        await logout();
        router.replace("/login");
    };

    return (
        <div className="min-h-screen bg-canvas lg:grid lg:grid-cols-12">
            <aside className="flex flex-col justify-between border-b border-hairline bg-surface px-5 py-5 lg:col-span-3 lg:min-h-screen lg:border-b-0 lg:border-e lg:px-6 lg:py-8">
                <div className="space-y-8">
                    <div className="flex items-center justify-between">
                        <div className="space-y-1">
                            <Link
                                href={isApproved ? "/studio" : "/dashboard"}
                                className="font-editorial text-2xl font-semibold text-ink"
                            >
                                {t("brand.name")}
                            </Link>
                            <div>
                                <Badge variant="brand">{t("studio.badge")}</Badge>
                            </div>
                        </div>
                        <div className="flex items-center gap-2 lg:hidden">
                            <LocaleSwitcher />
                            <ThemeToggle />
                        </div>
                    </div>

                    <nav className="flex flex-wrap gap-2 lg:flex-col" aria-label="Studio">
                        {navItems.map((item) => {
                            const Icon = item.icon;
                            const active = pathname === item.href;
                            return (
                                <Link
                                    key={item.href}
                                    href={item.href}
                                    className={cn(
                                        "inline-flex items-center gap-3 rounded-md px-3.5 py-2.5 text-sm font-medium transition-colors",
                                        active
                                            ? "bg-brand text-[#FAF8F3]"
                                            : "text-ink-muted hover:bg-elevated hover:text-ink",
                                    )}
                                >
                                    <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
                                    <span>{item.label}</span>
                                </Link>
                            );
                        })}
                    </nav>

                    <div className="border-t border-hairline pt-4">
                        <Link
                            href="/dashboard"
                            className="inline-flex items-center gap-2 text-xs font-medium text-ink-muted transition-colors hover:text-brand"
                        >
                            <ArrowLeft className="h-3.5 w-3.5 rtl:rotate-180" aria-hidden="true" />
                            <span>{t("studio.nav.backToDesk")}</span>
                        </Link>
                    </div>
                </div>

                <div className="mt-6 hidden space-y-4 border-t border-hairline pt-5 lg:block">
                    <div className="space-y-0.5">
                        <p className="truncate text-sm font-medium text-ink">
                            {user.full_name}
                        </p>
                        <p className="truncate text-xs text-ink-muted" dir="ltr">
                            {user.email}
                        </p>
                    </div>
                    <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={handleLogout}
                        className="w-full justify-start"
                    >
                        <LogOut className="h-4 w-4 rtl:rotate-180" aria-hidden="true" />
                        <span>{t("common.signOut")}</span>
                    </Button>
                </div>
            </aside>

            <div className="flex flex-col lg:col-span-9">
                <header className="hidden items-center justify-end gap-2.5 border-b border-hairline px-8 py-4 lg:flex">
                    <LocaleSwitcher />
                    <ThemeToggle />
                </header>

                <main className="mx-auto w-full max-w-5xl flex-1 px-6 py-8 lg:px-10 lg:py-10">
                    {children}
                </main>
            </div>
        </div>
    );
}