"use client";

import { ArrowLeft, CheckCircle2, Send } from "lucide-react";
import { useParams } from "next/navigation";
import { useLocale, useTranslations } from "next-intl";
import { useCallback, useEffect, useState } from "react";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { CourseBasicsForm } from "@/features/studio/course-basics-form";
import { CourseStatusBadge } from "@/features/studio/course-status-badge";
import { CurriculumBuilder } from "@/features/studio/curriculum-builder";
import { Link } from "@/i18n/navigation";
import { ApiError } from "@/lib/api-client";
import { cn } from "@/lib/utils";
import { catalogService } from "@/services/catalog.service";
import { studioService } from "@/services/studio.service";
import type { Category } from "@/types/catalog";
import type { CourseDetail } from "@/types/course";

type EditorTab = "basics" | "curriculum";

export default function CourseEditorPage() {
    const { id } = useParams<{ id: string }>();
    const t = useTranslations("studio.editor");
    const tCourses = useTranslations("studio.courses");
    const tCommon = useTranslations("common");
    const tAuth = useTranslations("auth.errors");
    const locale = useLocale();

    const [course, setCourse] = useState<CourseDetail | null>(null);
    const [categories, setCategories] = useState<Category[]>([]);
    const [activeTab, setActiveTab] = useState<EditorTab>("basics");
    const [loading, setLoading] = useState(true);
    const [submitting, setSubmitting] = useState(false);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);
    const [submitSuccess, setSubmitSuccess] = useState<string | null>(null);

    const loadCourse = useCallback(async () => {
        const data = await studioService.getCourse(id, locale);
        setCourse(data);
    }, [id, locale]);

    useEffect(() => {
        let active = true;
        (async () => {
            try {
                const [courseData, catData] = await Promise.all([
                    studioService.getCourse(id, locale),
                    catalogService.listCategories(locale),
                ]);
                if (active) {
                    setCourse(courseData);
                    setCategories(catData);
                }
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
    }, [id, locale, tAuth]);

    const handleSubmitForReview = async () => {
        if (!course) return;
        setSubmitting(true);
        setErrorMsg(null);
        setSubmitSuccess(null);
        try {
            const submitted = await studioService.submitCourse(course.id, locale);
            setCourse(submitted);
            setSubmitSuccess(t("submittedSuccess"));
        } catch (err) {
            setErrorMsg(err instanceof ApiError ? err.message : tAuth("generic"));
        } finally {
            setSubmitting(false);
        }
    };

    if (loading) {
        return <p className="text-sm text-ink-muted">{tCommon("loading")}</p>;
    }

    if (!course) {
        return (
            <div className="space-y-4">
                {errorMsg && <Alert variant="error">{errorMsg}</Alert>}
                <Link href="/studio" className="text-sm font-medium text-brand hover:underline">
                    {t("backToCourses")}
                </Link>
            </div>
        );
    }

    const canSubmitStatus =
        course.status === "draft" || course.status === "rejected";
    const isReady = course.readiness_issues.length === 0;

    return (
        <div className="space-y-6">
            {/* Editorial Course Header */}
            <header className="space-y-3 border-b border-hairline pb-6">
                <Link
                    href="/studio"
                    className="inline-flex items-center gap-2 text-xs font-medium text-ink-muted transition-colors hover:text-brand"
                >
                    <ArrowLeft className="h-3.5 w-3.5 rtl:rotate-180" aria-hidden="true" />
                    <span>{t("backToCourses")}</span>
                </Link>

                <div className="flex flex-wrap items-center gap-3">
                    <h1 className="font-editorial text-3xl font-semibold text-ink">
                        {course.title}
                    </h1>
                    <CourseStatusBadge status={course.status} />
                </div>
            </header>

            {submitSuccess && <Alert variant="success">{submitSuccess}</Alert>}
            {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

            {course.status === "rejected" && course.rejection_reason && (
                <Alert variant="error">
                    {tCourses("rejectionNote", { reason: course.rejection_reason })}
                </Alert>
            )}

            {/* Readiness & Submission Bar */}
            <Card className="flex flex-col justify-between gap-4 bg-surface p-5 sm:flex-row sm:items-center">
                <div className="space-y-1.5">
                    <p className="text-xs font-semibold uppercase tracking-[0.14em] text-ink-muted">
                        {t("readinessTitle")}
                    </p>

                    {course.status === "pending_review" ? (
                        <p className="text-sm text-ink">{t("pendingNotice")}</p>
                    ) : course.status === "published" ? (
                        <p className="text-sm text-brand">{t("publishedNotice")}</p>
                    ) : course.status === "archived" ? (
                        <p className="text-sm text-ink-muted">{t("archivedNotice")}</p>
                    ) : isReady ? (
                        <p className="flex items-center gap-2 text-sm font-medium text-brand">
                            <CheckCircle2 className="h-4 w-4 shrink-0" aria-hidden="true" />
                            <span>{t("readyToSubmit")}</span>
                        </p>
                    ) : (
                        <ul className="space-y-1 text-xs text-ink-muted">
                            {course.readiness_issues.map((issue) => (
                                <li key={issue}>• {issue}</li>
                            ))}
                        </ul>
                    )}
                </div>

                {canSubmitStatus && (
                    <Button
                        type="button"
                        disabled={!isReady || submitting}
                        onClick={handleSubmitForReview}
                        className="shrink-0"
                    >
                        <Send className="h-4 w-4 rtl:rotate-180" aria-hidden="true" />
                        <span>{submitting ? t("submitting") : t("submitForReview")}</span>
                    </Button>
                )}
            </Card>

            {/* Tab Navigation */}
            <div className="flex gap-2 border-b border-hairline" role="tablist">
                <button
                    type="button"
                    role="tab"
                    aria-selected={activeTab === "basics"}
                    onClick={() => setActiveTab("basics")}
                    className={cn(
                        "border-b-2 px-4 py-2.5 text-sm font-medium transition-colors cursor-pointer",
                        activeTab === "basics"
                            ? "border-brand text-brand"
                            : "border-transparent text-ink-muted hover:text-ink",
                    )}
                >
                    {t("tabBasics")}
                </button>

                <button
                    type="button"
                    role="tab"
                    aria-selected={activeTab === "curriculum"}
                    onClick={() => setActiveTab("curriculum")}
                    className={cn(
                        "border-b-2 px-4 py-2.5 text-sm font-medium transition-colors cursor-pointer",
                        activeTab === "curriculum"
                            ? "border-brand text-brand"
                            : "border-transparent text-ink-muted hover:text-ink",
                    )}
                >
                    {t("tabCurriculum")} ({course.sections.length})
                </button>
            </div>

            {/* Active Tab Content */}
            {activeTab === "basics" ? (
                <CourseBasicsForm
                    course={course}
                    categories={categories}
                    onUpdated={setCourse}
                />
            ) : (
                <CurriculumBuilder course={course} onRefresh={loadCourse} />
            )}
        </div>
    );
}