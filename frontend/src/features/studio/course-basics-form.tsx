"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { Trash2 } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useRouter } from "@/i18n/navigation";
import { ApiError } from "@/lib/api-client";
import { studioService } from "@/services/studio.service";
import type { Category } from "@/types/catalog";
import type { CourseDetail } from "@/types/course";

const PRICE_REGEX = /^\d+(\.\d{1,2})?$/;

function linesToArray(text: string): string[] {
    return text
        .split("\n")
        .map((line) => line.trim())
        .filter(Boolean);
}

interface CourseBasicsFormProps {
    course: CourseDetail;
    categories: Category[];
    onUpdated: (course: CourseDetail) => void;
}

export function CourseBasicsForm({
    course,
    categories,
    onUpdated,
}: CourseBasicsFormProps) {
    const t = useTranslations("studio.editor");
    const tCommon = useTranslations("common");
    const tAuth = useTranslations("auth.errors");
    const locale = useLocale();
    const router = useRouter();

    const [successMsg, setSuccessMsg] = useState<string | null>(null);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);
    const [deleting, setDeleting] = useState(false);

    const isArchived = course.status === "archived";
    const canDelete = course.status === "draft" || course.status === "rejected";

    const schema = z.object({
        title: z.string().trim().min(1, tAuth("required")).max(180),
        subtitle: z.string().max(240),
        category: z.string().min(1, tAuth("required")),
        language: z.enum(["ar", "en"]),
        level: z.enum(["beginner", "intermediate", "advanced", "all_levels"]),
        description: z.string(),
        learning_outcomes_text: z.string(),
        requirements_text: z.string(),
        is_free: z.boolean(),
        price: z.string().refine((val) => PRICE_REGEX.test(val), {
            message: t("errors.invalidPrice"),
        }),
        currency: z.enum(["USD", "YER", "SAR"]),
    });

    type FormValues = z.infer<typeof schema>;

    const {
        register,
        handleSubmit,
        watch,
        formState: { errors, isSubmitting },
    } = useForm<FormValues>({
        resolver: zodResolver(schema),
        defaultValues: {
            title: course.title,
            subtitle: course.subtitle,
            category: course.category,
            language: course.language,
            level: course.level,
            description: course.description,
            learning_outcomes_text: course.learning_outcomes.join("\n"),
            requirements_text: course.requirements.join("\n"),
            is_free: course.is_free,
            price: course.price,
            currency: course.currency,
        },
    });

    const isFree = watch("is_free");

    const onSubmit = async (values: FormValues) => {
        setSuccessMsg(null);
        setErrorMsg(null);
        try {
            const updated = await studioService.updateCourse(
                course.id,
                {
                    title: values.title,
                    subtitle: values.subtitle,
                    category: values.category,
                    language: values.language,
                    level: values.level,
                    description: values.description,
                    learning_outcomes: linesToArray(values.learning_outcomes_text),
                    requirements: linesToArray(values.requirements_text),
                    is_free: values.is_free,
                    price: values.is_free ? "0.00" : values.price,
                    currency: values.currency,
                },
                locale,
            );
            onUpdated(updated);
            setSuccessMsg(t("savedSuccess"));
        } catch (err) {
            setErrorMsg(err instanceof ApiError ? err.message : tAuth("generic"));
        }
    };

    const handleDelete = async () => {
        if (!window.confirm(t("deleteConfirm"))) return;
        setDeleting(true);
        setErrorMsg(null);
        try {
            await studioService.deleteCourse(course.id, locale);
            router.replace("/studio");
        } catch (err) {
            setErrorMsg(err instanceof ApiError ? err.message : tAuth("generic"));
            setDeleting(false);
        }
    };

    return (
        <Card className="bg-elevated p-6 sm:p-8">
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
                {successMsg && <Alert variant="success">{successMsg}</Alert>}
                {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

                <div className="space-y-1.5">
                    <Label htmlFor="edit-title">{t("fields.title")}</Label>
                    <Input
                        id="edit-title"
                        disabled={isArchived}
                        aria-invalid={Boolean(errors.title)}
                        {...register("title")}
                    />
                    {errors.title && (
                        <p className="text-xs text-danger">{errors.title.message}</p>
                    )}
                </div>

                <div className="space-y-1.5">
                    <Label htmlFor="edit-subtitle">{t("fields.subtitle")}</Label>
                    <Input
                        id="edit-subtitle"
                        disabled={isArchived}
                        placeholder={t("fields.subtitlePlaceholder")}
                        {...register("subtitle")}
                    />
                </div>

                <div className="grid gap-4 sm:grid-cols-3">
                    <div className="space-y-1.5">
                        <Label htmlFor="edit-category">{t("fields.category")}</Label>
                        <select
                            id="edit-category"
                            disabled={isArchived}
                            className="flex h-11 w-full rounded-md border border-hairline bg-elevated px-3.5 text-sm text-ink focus-visible:border-brand focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/25 disabled:opacity-60"
                            {...register("category")}
                        >
                            {categories.map((cat) => (
                                <option key={cat.id} value={cat.id}>
                                    {locale === "ar" ? cat.name_ar : cat.name_en}
                                </option>
                            ))}
                        </select>
                    </div>

                    <div className="space-y-1.5">
                        <Label htmlFor="edit-language">{t("fields.language")}</Label>
                        <select
                            id="edit-language"
                            disabled={isArchived}
                            className="flex h-11 w-full rounded-md border border-hairline bg-elevated px-3.5 text-sm text-ink focus-visible:border-brand focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/25 disabled:opacity-60"
                            {...register("language")}
                        >
                            <option value="ar">{tCommon("arabic")}</option>
                            <option value="en">{tCommon("english")}</option>
                        </select>
                    </div>

                    <div className="space-y-1.5">
                        <Label htmlFor="edit-level">{t("fields.level")}</Label>
                        <select
                            id="edit-level"
                            disabled={isArchived}
                            className="flex h-11 w-full rounded-md border border-hairline bg-elevated px-3.5 text-sm text-ink focus-visible:border-brand focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/25 disabled:opacity-60"
                            {...register("level")}
                        >
                            <option value="all_levels">{t("levels.all_levels")}</option>
                            <option value="beginner">{t("levels.beginner")}</option>
                            <option value="intermediate">{t("levels.intermediate")}</option>
                            <option value="advanced">{t("levels.advanced")}</option>
                        </select>
                    </div>
                </div>

                <div className="space-y-1.5">
                    <Label htmlFor="edit-description">{t("fields.description")}</Label>
                    <Textarea
                        id="edit-description"
                        rows={5}
                        disabled={isArchived}
                        placeholder={t("fields.descriptionPlaceholder")}
                        {...register("description")}
                    />
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                    <div className="space-y-1.5">
                        <Label htmlFor="edit-outcomes">
                            {t("fields.learningOutcomes")}
                        </Label>
                        <Textarea
                            id="edit-outcomes"
                            rows={4}
                            disabled={isArchived}
                            {...register("learning_outcomes_text")}
                        />
                    </div>

                    <div className="space-y-1.5">
                        <Label htmlFor="edit-requirements">
                            {t("fields.requirements")}
                        </Label>
                        <Textarea
                            id="edit-requirements"
                            rows={4}
                            disabled={isArchived}
                            {...register("requirements_text")}
                        />
                    </div>
                </div>

                <div className="space-y-4 border-t border-hairline pt-5">
                    <label className="inline-flex items-center gap-2.5 text-sm font-medium text-ink cursor-pointer">
                        <input
                            type="checkbox"
                            disabled={isArchived}
                            className="h-4 w-4 accent-brand"
                            {...register("is_free")}
                        />
                        <span>{t("fields.isFree")}</span>
                    </label>

                    {!isFree && (
                        <div className="grid gap-4 sm:grid-cols-2">
                            <div className="space-y-1.5">
                                <Label htmlFor="edit-price">{t("fields.price")}</Label>
                                <Input
                                    id="edit-price"
                                    dir="ltr"
                                    inputMode="decimal"
                                    disabled={isArchived}
                                    aria-invalid={Boolean(errors.price)}
                                    {...register("price")}
                                />
                                {errors.price && (
                                    <p className="text-xs text-danger">{errors.price.message}</p>
                                )}
                            </div>

                            <div className="space-y-1.5">
                                <Label htmlFor="edit-currency">{t("fields.currency")}</Label>
                                <select
                                    id="edit-currency"
                                    disabled={isArchived}
                                    className="flex h-11 w-full rounded-md border border-hairline bg-elevated px-3.5 text-sm text-ink focus-visible:border-brand focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/25 disabled:opacity-60"
                                    {...register("currency")}
                                >
                                    <option value="USD">USD</option>
                                    <option value="YER">YER</option>
                                    <option value="SAR">SAR</option>
                                </select>
                            </div>
                        </div>
                    )}
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 border-t border-hairline pt-5">
                    <Button type="submit" disabled={isSubmitting || isArchived}>
                        {isSubmitting ? tCommon("saving") : tCommon("saveChanges")}
                    </Button>

                    {canDelete && (
                        <Button
                            type="button"
                            variant="ghost"
                            size="sm"
                            disabled={deleting}
                            onClick={handleDelete}
                            className="text-danger hover:bg-danger/10 hover:text-danger"
                        >
                            <Trash2 className="h-4 w-4" aria-hidden="true" />
                            <span>{t("deleteDraft")}</span>
                        </Button>
                    )}
                </div>
            </form>
        </Card>
    );
}