"use client";

import { ArrowRight, BookOpen, FilePlus2, Layers } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useEffect, useState } from "react";

import { Alert } from "@/components/ui/alert";
import { Card } from "@/components/ui/card";
import { CourseStatusBadge } from "@/features/studio/course-status-badge";
import { Link } from "@/i18n/navigation";
import { ApiError } from "@/lib/api-client";
import { studioService } from "@/services/studio.service";
import type { CourseListItem } from "@/types/course";

export default function StudioCoursesPage() {
    const t = useTranslations("studio.courses");
    const tCommon = useTranslations("common");
    const tAuth = useTranslations("auth.errors");
    const locale = useLocale();

    const [courses, setCourses] = useState<CourseListItem[]>([]);
    const [loading, setLoading] = useState(true);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    useEffect(() => {
        let active = true;
        (async () => {
            try {
                const data = await studioService.listCourses(locale);
                if (active) setCourses(data);
            } catch (err) {
                if (active) {
                    setErrorMsg(err instanceof ApiError ? err.message : tAuth("generic"));
                }
            } finally {
                if (active) setLoading(false);
            }
        })();
        return () => {
            active = false;
        };
    }, [locale, tAuth]);

    return (
        <div className="space-y-8">
            <header className="flex flex-wrap items-end justify-between gap-4 border-b border-hairline pb-6">
                <div className="space-y-2">
                    <p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand">
                        {t("eyebrow")}
                    </p>
                    <h1 className="font-editorial text-3xl font-semibold text-ink sm:text-4xl">
                        {t("title")}
                    </h1>
                    <p className="max-w-2xl text-sm text-ink-muted">{t("subtitle")}</p>
                </div>

                <Link
                    href="/studio/courses/new"
                    className="inline-flex h-11 items-center gap-2 rounded-md bg-brand px-5 text-sm font-medium text-[#FAF8F3] transition-colors hover:bg-brand-hover"
                >
                    <FilePlus2 className="h-4 w-4" aria-hidden="true" />
                    <span>{t("createCta")}</span>
                </Link>
            </header>

            {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

            {loading ? (
                <p className="text-sm text-ink-muted">{tCommon("loading")}</p>
            ) : courses.length === 0 ? (
                <Card className="space-y-5 bg-elevated p-8 sm:p-10">
                    <div className="inline-flex h-10 w-10 items-center justify-center rounded-md bg-surface text-brand">
                        <BookOpen className="h-5 w-5" aria-hidden="true" />
                    </div>
                    <div className="space-y-2">
                        <h2 className="font-editorial text-2xl font-semibold text-ink">
                            {t("emptyTitle")}
                        </h2>
                        <p className="max-w-xl text-sm leading-relaxed text-ink-muted">
                            {t("emptyBody")}
                        </p>
                    </div>
                    <div>
                        <Link
                            href="/studio/courses/new"
                            className="inline-flex h-10 items-center gap-2 rounded-md bg-brand px-5 text-sm font-medium text-[#FAF8F3] transition-colors hover:bg-brand-hover"
                        >
                            <span>{t("createCta")}</span>
                            <ArrowRight className="h-4 w-4 rtl:rotate-180" aria-hidden="true" />
                        </Link>
                    </div>
                </Card>
            ) : (
                <div className="grid gap-5">
                    {courses.map((course) => {
                        const categoryName =
                            locale === "ar" ? course.category_name_ar : course.category_name_en;
                        const priceLabel = course.is_free
                            ? t("free")
                            : `${course.price} ${course.currency}`;

                        return (
                            <Card
                                key={course.id}
                                className="flex flex-col justify-between gap-5 bg-elevated p-6 sm:flex-row sm:items-center"
                            >
                                <div className="space-y-2.5">
                                    <div className="flex flex-wrap items-center gap-2.5">
                                        <CourseStatusBadge status={course.status} />
                                        <span className="text-xs font-medium text-ink-muted">
                                            {categoryName}
                                        </span>
                                        <span className="text-xs text-ink-muted">•</span>
                                        <span className="text-xs font-semibold text-ink">
                                            {priceLabel}
                                        </span>
                                    </div>

                                    <h2 className="font-editorial text-2xl font-semibold text-ink">
                                        {course.title}
                                    </h2>

                                    {course.subtitle && (
                                        <p className="max-w-2xl text-sm text-ink-muted">
                                            {course.subtitle}
                                        </p>
                                    )}

                                    {course.status === "rejected" && course.rejection_reason && (
                                        <p className="text-xs font-medium text-danger">
                                            {t("rejectionNote", { reason: course.rejection_reason })}
                                        </p>
                                    )}

                                    <div className="flex flex-wrap items-center gap-4 pt-1 text-xs text-ink-muted">
                                        <span className="inline-flex items-center gap-1.5">
                                            <Layers className="h-3.5 w-3.5" aria-hidden="true" />
                                            {t("sectionsCount", { count: course.section_count })}
                                        </span>
                                        <span className="inline-flex items-center gap-1.5">
                                            <BookOpen className="h-3.5 w-3.5" aria-hidden="true" />
                                            {t("lessonsCount", { count: course.lesson_count })}
                                        </span>
                                    </div>
                                </div>

                                <div className="shrink-0">
                                    <Link
                                        href={`/studio/courses/${course.id}`}
                                        className="inline-flex h-10 items-center gap-2 rounded-md border border-hairline bg-surface px-4 text-sm font-medium text-ink transition-colors hover:border-brand hover:text-brand"
                                    >
                                        <span>{t("editCourse")}</span>
                                        <ArrowRight
                                            className="h-4 w-4 rtl:rotate-180"
                                            aria-hidden="true"
                                        />
                                    </Link>
                                </div>
                            </Card>
                        );
                    })}
                </div>
            )}
        </div>
    );
}