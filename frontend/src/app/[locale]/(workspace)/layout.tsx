"use client";

import { BookOpen, GraduationCap, LogOut, User } from "lucide-react";
import { useTranslations } from "next-intl";
import { useEffect, type ReactNode } from "react";

import { LocaleSwitcher } from "@/components/layout/locale-switcher";
import { ThemeToggle } from "@/components/layout/theme-toggle";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/features/auth/auth-context";
import { Link, usePathname, useRouter } from "@/i18n/navigation";
import { cn } from "@/lib/utils";

export default function WorkspaceLayout({ children }: { children: ReactNode }) {
    const t = useTranslations();
    const { user, isLoading, logout } = useAuth();
    const pathname = usePathname();
    const router = useRouter();

    useEffect(() => {
        if (!isLoading && !user) {
            router.replace("/login");
        }
    }, [isLoading, user, router]);

    if (isLoading || !user) {
        return (
            <div className="flex min-h-screen items-center justify-center bg-canvas">
                <p className="text-sm text-ink-muted">{t("common.loading")}</p>
            </div>
        );
    }

    const navItems = [
        { href: "/dashboard", label: t("workspace.nav.desk"), icon: BookOpen },
        { href: "/profile", label: t("workspace.nav.profile"), icon: User },
    ];

    const handleLogout = async () => {
        await logout();
        router.replace("/login");
    };

    return (
        <div className="min-h-screen bg-canvas lg:grid lg:grid-cols-12">
            {/* Persistent Editorial Sidebar */}
            <aside className="flex flex-col justify-between border-b border-hairline bg-surface px-5 py-5 lg:col-span-3 lg:min-h-screen lg:border-b-0 lg:border-e lg:px-6 lg:py-8">
                <div className="space-y-8">
                    <div className="flex items-center justify-between">
                        <Link
                            href="/dashboard"
                            className="font-editorial text-2xl font-semibold text-ink"
                        >
                            {t("brand.name")}
                        </Link>
                        <div className="flex items-center gap-2 lg:hidden">
                            <LocaleSwitcher />
                            <ThemeToggle />
                        </div>
                    </div>

                    <nav className="flex gap-2 lg:flex-col" aria-label="Workspace">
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
                            href={user.instructor_status === "approved" ? "/studio" : "/studio/apply"}
                            className="inline-flex w-full items-center gap-3 rounded-md border border-hairline bg-elevated px-3.5 py-2.5 text-sm font-medium text-ink transition-colors hover:border-brand hover:text-brand"
                        >
                            <GraduationCap className="h-4 w-4 shrink-0 text-brand" aria-hidden="true" />
                            <span>
                                {user.instructor_status === "approved"
                                    ? t("workspace.nav.studio")
                                    : t("workspace.nav.teach")}
                            </span>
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

            {/* Main Study Area */}
            <div className="flex flex-col lg:col-span-9">
                <header className="hidden items-center justify-end gap-2.5 border-b border-hairline px-8 py-4 lg:flex">
                    <LocaleSwitcher />
                    <ThemeToggle />
                </header>

                <main className="mx-auto w-full max-w-4xl flex-1 px-6 py-8 lg:px-10 lg:py-10">
                    {children}
                </main>
            </div>
        </div>
    );
}