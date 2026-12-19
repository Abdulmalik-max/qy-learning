"use client";

import {
    ArrowDown,
    ArrowUp,
    FileText,
    Pencil,
    Plus,
    Trash2,
    Video,
} from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useState, type FormEvent } from "react";

import { Alert } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { ApiError } from "@/lib/api-client";
import { studioService } from "@/services/studio.service";
import type { CourseDetail, Lesson, LessonType, Section } from "@/types/course";

interface CurriculumBuilderProps {
    course: CourseDetail;
    onRefresh: () => Promise<void>;
}

function swapIds(ids: string[], index: number, targetIndex: number): string[] {
    const next = [...ids];
    const [moved] = next.splice(index, 1);
    next.splice(targetIndex, 0, moved);
    return next;
}

export function CurriculumBuilder({
    course,
    onRefresh,
}: CurriculumBuilderProps) {
    const t = useTranslations("studio.curriculum");
    const tAuth = useTranslations("auth.errors");
    const locale = useLocale();

    const [busy, setBusy] = useState(false);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    // Add Section state
    const [newSecTitle, setNewSecTitle] = useState("");
    const [newSecDesc, setNewSecDesc] = useState("");

    // Edit Section state
    const [editingSecId, setEditingSecId] = useState<string | null>(null);
    const [editSecTitle, setEditSecTitle] = useState("");
    const [editSecDesc, setEditSecDesc] = useState("");

    // Add Lesson state (active per section)
    const [addingLessonSecId, setAddingLessonSecId] = useState<string | null>(null);
    const [newLesTitle, setNewLesTitle] = useState("");
    const [newLesType, setNewLesType] = useState<LessonType>("article");
    const [newLesContent, setNewLesContent] = useState("");
    const [newLesPreview, setNewLesPreview] = useState(false);
    const [newLesDuration, setNewLesDuration] = useState("0");

    // Edit Lesson state
    const [editingLesId, setEditingLesId] = useState<string | null>(null);
    const [editLesTitle, setEditLesTitle] = useState("");
    const [editLesType, setEditLesType] = useState<LessonType>("article");
    const [editLesContent, setEditLesContent] = useState("");
    const [editLesPreview, setEditLesPreview] = useState(false);
    const [editLesDuration, setEditLesDuration] = useState("0");

    const runAction = async (fn: () => Promise<void>) => {
        setBusy(true);
        setErrorMsg(null);
        try {
            await fn();
            await onRefresh();
        } catch (err) {
            setErrorMsg(err instanceof ApiError ? err.message : tAuth("generic"));
        } finally {
            setBusy(false);
        }
    };

    const handleAddSection = async (e: FormEvent) => {
        e.preventDefault();
        if (!newSecTitle.trim()) return;
        await runAction(async () => {
            await studioService.createSection(
                course.id,
                { title: newSecTitle.trim(), description: newSecDesc.trim() },
                locale,
            );
            setNewSecTitle("");
            setNewSecDesc("");
        });
    };

    const startEditSection = (sec: Section) => {
        setEditingSecId(sec.id);
        setEditSecTitle(sec.title);
        setEditSecDesc(sec.description);
    };

    const handleSaveSection = async (sectionId: string) => {
        if (!editSecTitle.trim()) return;
        await runAction(async () => {
            await studioService.updateSection(
                course.id,
                sectionId,
                { title: editSecTitle.trim(), description: editSecDesc.trim() },
                locale,
            );
            setEditingSecId(null);
        });
    };

    const handleDeleteSection = async (sectionId: string) => {
        if (!window.confirm(t("deleteSectionConfirm"))) return;
        await runAction(async () => {
            await studioService.deleteSection(course.id, sectionId, locale);
        });
    };

    const handleMoveSection = async (index: number, delta: -1 | 1) => {
        const target = index + delta;
        if (target < 0 || target >= course.sections.length) return;
        const orderedIds = swapIds(
            course.sections.map((s) => s.id),
            index,
            target,
        );
        await runAction(async () => {
            await studioService.reorderSections(course.id, orderedIds, locale);
        });
    };

    const handleAddLesson = async (e: FormEvent, sectionId: string) => {
        e.preventDefault();
        if (!newLesTitle.trim()) return;
        const duration = Math.max(0, Number.parseInt(newLesDuration, 10) || 0);
        await runAction(async () => {
            await studioService.createLesson(
                course.id,
                sectionId,
                {
                    title: newLesTitle.trim(),
                    lesson_type: newLesType,
                    content: newLesContent,
                    is_preview: newLesPreview,
                    duration_seconds: duration,
                },
                locale,
            );
            setAddingLessonSecId(null);
            setNewLesTitle("");
            setNewLesType("article");
            setNewLesContent("");
            setNewLesPreview(false);
            setNewLesDuration("0");
        });
    };

    const startEditLesson = (lesson: Lesson) => {
        setEditingLesId(lesson.id);
        setEditLesTitle(lesson.title);
        setEditLesType(lesson.lesson_type);
        setEditLesContent(lesson.content);
        setEditLesPreview(lesson.is_preview);
        setEditLesDuration(String(lesson.duration_seconds));
    };

    const handleSaveLesson = async (lessonId: string) => {
        if (!editLesTitle.trim()) return;
        const duration = Math.max(0, Number.parseInt(editLesDuration, 10) || 0);
        await runAction(async () => {
            await studioService.updateLesson(
                course.id,
                lessonId,
                {
                    title: editLesTitle.trim(),
                    lesson_type: editLesType,
                    content: editLesContent,
                    is_preview: editLesPreview,
                    duration_seconds: duration,
                },
                locale,
            );
            setEditingLesId(null);
        });
    };

    const handleDeleteLesson = async (lessonId: string) => {
        if (!window.confirm(t("deleteLessonConfirm"))) return;
        await runAction(async () => {
            await studioService.deleteLesson(course.id, lessonId, locale);
        });
    };

    const handleMoveLesson = async (
        section: Section,
        index: number,
        delta: -1 | 1,
    ) => {
        const target = index + delta;
        if (target < 0 || target >= section.lessons.length) return;
        const orderedIds = swapIds(
            section.lessons.map((l) => l.id),
            index,
            target,
        );
        await runAction(async () => {
            await studioService.reorderLessons(
                course.id,
                section.id,
                orderedIds,
                locale,
            );
        });
    };

    return (
        <div className="space-y-6">
            <div className="space-y-1">
                <h2 className="font-editorial text-2xl font-semibold text-ink">
                    {t("title")}
                </h2>
                <p className="text-sm text-ink-muted">{t("subtitle")}</p>
            </div>

            {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

            {/* Existing Sections */}
            {course.sections.length === 0 ? (
                <Card className="bg-elevated p-6 text-sm text-ink-muted">
                    {t("emptySections")}
                </Card>
            ) : (
                <div className="space-y-5">
                    {course.sections.map((section, secIndex) => (
                        <Card key={section.id} className="space-y-4 bg-elevated p-5 sm:p-6">
                            {editingSecId === section.id ? (
                                <div className="space-y-3 border-b border-hairline pb-4">
                                    <Input
                                        value={editSecTitle}
                                        onChange={(e) => setEditSecTitle(e.target.value)}
                                        placeholder={t("sectionTitlePlaceholder")}
                                    />
                                    <Input
                                        value={editSecDesc}
                                        onChange={(e) => setEditSecDesc(e.target.value)}
                                        placeholder={t("sectionDescPlaceholder")}
                                    />
                                    <div className="flex items-center gap-2">
                                        <Button
                                            type="button"
                                            size="sm"
                                            disabled={busy}
                                            onClick={() => handleSaveSection(section.id)}
                                        >
                                            {t("save")}
                                        </Button>
                                        <Button
                                            type="button"
                                            variant="ghost"
                                            size="sm"
                                            onClick={() => setEditingSecId(null)}
                                        >
                                            {t("cancel")}
                                        </Button>
                                    </div>
                                </div>
                            ) : (
                                <div className="flex flex-wrap items-start justify-between gap-3 border-b border-hairline pb-4">
                                    <div className="space-y-1">
                                        <p className="text-xs font-semibold uppercase tracking-[0.14em] text-brand">
                                            {t("sectionLabel", { order: section.order })}
                                        </p>
                                        <h3 className="font-editorial text-xl font-semibold text-ink">
                                            {section.title}
                                        </h3>
                                        {section.description && (
                                            <p className="text-xs text-ink-muted">
                                                {section.description}
                                            </p>
                                        )}
                                    </div>

                                    <div className="flex items-center gap-1.5">
                                        <Button
                                            type="button"
                                            variant="outline"
                                            size="sm"
                                            aria-label={t("moveUp")}
                                            disabled={busy || secIndex === 0}
                                            onClick={() => handleMoveSection(secIndex, -1)}
                                        >
                                            <ArrowUp className="h-3.5 w-3.5" aria-hidden="true" />
                                        </Button>
                                        <Button
                                            type="button"
                                            variant="outline"
                                            size="sm"
                                            aria-label={t("moveDown")}
                                            disabled={busy || secIndex === course.sections.length - 1}
                                            onClick={() => handleMoveSection(secIndex, 1)}
                                        >
                                            <ArrowDown className="h-3.5 w-3.5" aria-hidden="true" />
                                        </Button>
                                        <Button
                                            type="button"
                                            variant="outline"
                                            size="sm"
                                            aria-label={t("edit")}
                                            disabled={busy}
                                            onClick={() => startEditSection(section)}
                                        >
                                            <Pencil className="h-3.5 w-3.5" aria-hidden="true" />
                                        </Button>
                                        <Button
                                            type="button"
                                            variant="ghost"
                                            size="sm"
                                            aria-label={t("delete")}
                                            disabled={busy}
                                            onClick={() => handleDeleteSection(section.id)}
                                            className="text-danger hover:bg-danger/10 hover:text-danger"
                                        >
                                            <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                                        </Button>
                                    </div>
                                </div>
                            )}

                            {/* Lessons inside Section */}
                            <div className="space-y-2.5">
                                {section.lessons.length === 0 ? (
                                    <p className="text-xs text-ink-muted">{t("noLessons")}</p>
                                ) : (
                                    section.lessons.map((lesson, lesIndex) => (
                                        <div
                                            key={lesson.id}
                                            className="rounded-md border border-hairline bg-surface p-3.5"
                                        >
                                            {editingLesId === lesson.id ? (
                                                <div className="space-y-3">
                                                    <Input
                                                        value={editLesTitle}
                                                        onChange={(e) => setEditLesTitle(e.target.value)}
                                                        placeholder={t("lessonTitlePlaceholder")}
                                                    />
                                                    <div className="grid gap-3 sm:grid-cols-2">
                                                        <select
                                                            value={editLesType}
                                                            onChange={(e) =>
                                                                setEditLesType(e.target.value as LessonType)
                                                            }
                                                            className="flex h-10 w-full rounded-md border border-hairline bg-elevated px-3 text-sm text-ink"
                                                        >
                                                            <option value="article">{t("typeArticle")}</option>
                                                            <option value="video">{t("typeVideo")}</option>
                                                        </select>
                                                        <Input
                                                            type="number"
                                                            min={0}
                                                            dir="ltr"
                                                            value={editLesDuration}
                                                            onChange={(e) => setEditLesDuration(e.target.value)}
                                                            placeholder={t("durationSeconds")}
                                                        />
                                                    </div>
                                                    <Textarea
                                                        rows={3}
                                                        value={editLesContent}
                                                        onChange={(e) => setEditLesContent(e.target.value)}
                                                        placeholder={t("lessonContentPlaceholder")}
                                                    />
                                                    <label className="inline-flex items-center gap-2 text-xs font-medium text-ink cursor-pointer">
                                                        <input
                                                            type="checkbox"
                                                            className="h-4 w-4 accent-brand"
                                                            checked={editLesPreview}
                                                            onChange={(e) =>
                                                                setEditLesPreview(e.target.checked)
                                                            }
                                                        />
                                                        <span>{t("isPreview")}</span>
                                                    </label>
                                                    <div className="flex items-center gap-2">
                                                        <Button
                                                            type="button"
                                                            size="sm"
                                                            disabled={busy}
                                                            onClick={() => handleSaveLesson(lesson.id)}
                                                        >
                                                            {t("save")}
                                                        </Button>
                                                        <Button
                                                            type="button"
                                                            variant="ghost"
                                                            size="sm"
                                                            onClick={() => setEditingLesId(null)}
                                                        >
                                                            {t("cancel")}
                                                        </Button>
                                                    </div>
                                                </div>
                                            ) : (
                                                <div className="flex flex-wrap items-center justify-between gap-3">
                                                    <div className="flex items-center gap-2.5">
                                                        {lesson.lesson_type === "video" ? (
                                                            <Video
                                                                className="h-4 w-4 shrink-0 text-brand"
                                                                aria-hidden="true"
                                                            />
                                                        ) : (
                                                            <FileText
                                                                className="h-4 w-4 shrink-0 text-brand"
                                                                aria-hidden="true"
                                                            />
                                                        )}
                                                        <div>
                                                            <p className="text-sm font-medium text-ink">
                                                                {lesson.order}. {lesson.title}
                                                            </p>
                                                            <div className="mt-0.5 flex flex-wrap items-center gap-2">
                                                                <span className="text-xs text-ink-muted">
                                                                    {lesson.lesson_type === "video"
                                                                        ? t("typeVideo")
                                                                        : t("typeArticle")}
                                                                </span>
                                                                {lesson.is_preview && (
                                                                    <Badge variant="sage">
                                                                        {t("previewBadge")}
                                                                    </Badge>
                                                                )}
                                                            </div>
                                                        </div>
                                                    </div>

                                                    <div className="flex items-center gap-1">
                                                        <Button
                                                            type="button"
                                                            variant="ghost"
                                                            size="sm"
                                                            aria-label={t("moveUp")}
                                                            disabled={busy || lesIndex === 0}
                                                            onClick={() =>
                                                                handleMoveLesson(section, lesIndex, -1)
                                                            }
                                                        >
                                                            <ArrowUp className="h-3.5 w-3.5" aria-hidden="true" />
                                                        </Button>
                                                        <Button
                                                            type="button"
                                                            variant="ghost"
                                                            size="sm"
                                                            aria-label={t("moveDown")}
                                                            disabled={
                                                                busy || lesIndex === section.lessons.length - 1
                                                            }
                                                            onClick={() =>
                                                                handleMoveLesson(section, lesIndex, 1)
                                                            }
                                                        >
                                                            <ArrowDown
                                                                className="h-3.5 w-3.5"
                                                                aria-hidden="true"
                                                            />
                                                        </Button>
                                                        <Button
                                                            type="button"
                                                            variant="ghost"
                                                            size="sm"
                                                            aria-label={t("edit")}
                                                            disabled={busy}
                                                            onClick={() => startEditLesson(lesson)}
                                                        >
                                                            <Pencil className="h-3.5 w-3.5" aria-hidden="true" />
                                                        </Button>
                                                        <Button
                                                            type="button"
                                                            variant="ghost"
                                                            size="sm"
                                                            aria-label={t("delete")}
                                                            disabled={busy}
                                                            onClick={() => handleDeleteLesson(lesson.id)}
                                                            className="text-danger hover:bg-danger/10 hover:text-danger"
                                                        >
                                                            <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                                                        </Button>
                                                    </div>
                                                </div>
                                            )}
                                        </div>
                                    ))
                                )}
                            </div>

                            {/* Add Lesson Form inside Section */}
                            {addingLessonSecId === section.id ? (
                                <form
                                    onSubmit={(e) => handleAddLesson(e, section.id)}
                                    className="space-y-3 rounded-md border border-hairline bg-canvas p-4"
                                >
                                    <Input
                                        value={newLesTitle}
                                        onChange={(e) => setNewLesTitle(e.target.value)}
                                        placeholder={t("lessonTitlePlaceholder")}
                                        required
                                    />
                                    <div className="grid gap-3 sm:grid-cols-2">
                                        <div className="space-y-1">
                                            <Label>{t("lessonType")}</Label>
                                            <select
                                                value={newLesType}
                                                onChange={(e) =>
                                                    setNewLesType(e.target.value as LessonType)
                                                }
                                                className="flex h-10 w-full rounded-md border border-hairline bg-elevated px-3 text-sm text-ink"
                                            >
                                                <option value="article">{t("typeArticle")}</option>
                                                <option value="video">{t("typeVideo")}</option>
                                            </select>
                                        </div>
                                        <div className="space-y-1">
                                            <Label>{t("durationSeconds")}</Label>
                                            <Input
                                                type="number"
                                                min={0}
                                                dir="ltr"
                                                value={newLesDuration}
                                                onChange={(e) => setNewLesDuration(e.target.value)}
                                            />
                                        </div>
                                    </div>
                                    <Textarea
                                        rows={3}
                                        value={newLesContent}
                                        onChange={(e) => setNewLesContent(e.target.value)}
                                        placeholder={t("lessonContentPlaceholder")}
                                    />
                                    <label className="inline-flex items-center gap-2 text-xs font-medium text-ink cursor-pointer">
                                        <input
                                            type="checkbox"
                                            className="h-4 w-4 accent-brand"
                                            checked={newLesPreview}
                                            onChange={(e) => setNewLesPreview(e.target.checked)}
                                        />
                                        <span>{t("isPreview")}</span>
                                    </label>
                                    <div className="flex items-center gap-2">
                                        <Button type="submit" size="sm" disabled={busy}>
                                            {t("addLessonBtn")}
                                        </Button>
                                        <Button
                                            type="button"
                                            variant="ghost"
                                            size="sm"
                                            onClick={() => setAddingLessonSecId(null)}
                                        >
                                            {t("cancel")}
                                        </Button>
                                    </div>
                                </form>
                            ) : (
                                <div>
                                    <Button
                                        type="button"
                                        variant="outline"
                                        size="sm"
                                        disabled={busy}
                                        onClick={() => setAddingLessonSecId(section.id)}
                                    >
                                        <Plus className="h-3.5 w-3.5" aria-hidden="true" />
                                        <span>{t("addLessonBtn")}</span>
                                    </Button>
                                </div>
                            )}
                        </Card>
                    ))}
                </div>
            )}

            {/* Add New Section Card */}
            <Card className="bg-surface p-6">
                <form onSubmit={handleAddSection} className="space-y-4">
                    <h3 className="font-editorial text-lg font-semibold text-ink">
                        {t("addSectionTitle")}
                    </h3>
                    <div className="grid gap-3 sm:grid-cols-2">
                        <Input
                            value={newSecTitle}
                            onChange={(e) => setNewSecTitle(e.target.value)}
                            placeholder={t("sectionTitlePlaceholder")}
                            required
                        />
                        <Input
                            value={newSecDesc}
                            onChange={(e) => setNewSecDesc(e.target.value)}
                            placeholder={t("sectionDescPlaceholder")}
                        />
                    </div>
                    <Button type="submit" size="sm" disabled={busy}>
                        <Plus className="h-4 w-4" aria-hidden="true" />
                        <span>{t("addSectionBtn")}</span>
                    </Button>
                </form>
            </Card>
        </div>
    );
}