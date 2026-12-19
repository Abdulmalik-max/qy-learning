"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { ArrowLeft } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Link, useRouter } from "@/i18n/navigation";
import { ApiError } from "@/lib/api-client";
import { catalogService } from "@/services/catalog.service";
import { studioService } from "@/services/studio.service";
import type { Category } from "@/types/catalog";
import type { CourseLanguage } from "@/types/course";

const PRICE_REGEX = /^\d+(\.\d{1,2})?$/;

export default function NewCoursePage() {
    const t = useTranslations("studio.editor");
    const tCommon = useTranslations("common");
    const tAuth = useTranslations("auth.errors");
    const locale = useLocale() as CourseLanguage;
    const router = useRouter();

    const [categories, setCategories] = useState<Category[]>([]);
    const [loadingCats, setLoadingCats] = useState(true);
    const [errorMsg, setErrorMsg] = useState<string | null>(null);

    const schema = z.object({
        title: z.string().trim().min(1, tAuth("required")).max(180),
        category: z.string().min(1, tAuth("required")),
        subtitle: z.string().max(240).optional(),
        description: z.string().optional(),
        language: z.enum(["ar", "en"]),
        level: z.enum(["beginner", "intermediate", "advanced", "all_levels"]),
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
            title: "",
            category: "",
            subtitle: "",
            description: "",
            language: locale,
            level: "all_levels",
            is_free: false,
            price: "0.00",
            currency: "USD",
        },
    });

    const isFree = watch("is_free");

    useEffect(() => {
        let active = true;
        (async () => {
            try {
                const data = await catalogService.listCategories(locale);
                if (active) setCategories(data);
            } catch (err) {
                if (active) {
                    setErrorMsg(err instanceof ApiError ? err.message : tAuth("generic"));
                }
            } finally {
                if (active) setLoadingCats(false);
            }
        })();
        return () => {
            active = false;
        };
    }, [locale, tAuth]);

    const onSubmit = async (values: FormValues) => {
        setErrorMsg(null);
        try {
            const created = await studioService.createCourse(
                {
                    ...values,
                    price: values.is_free ? "0.00" : values.price,
                },
                locale,
            );
            router.replace(`/studio/courses/${created.id}`);
        } catch (err) {
            setErrorMsg(err instanceof ApiError ? err.message : tAuth("generic"));
        }
    };

    return (
        <div className="space-y-6">
            <div className="space-y-3 border-b border-hairline pb-6">
                <Link
                    href="/studio"
                    className="inline-flex items-center gap-2 text-xs font-medium text-ink-muted transition-colors hover:text-brand"
                >
                    <ArrowLeft className="h-3.5 w-3.5 rtl:rotate-180" aria-hidden="true" />
                    <span>{t("backToCourses")}</span>
                </Link>
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand">
                    {t("newEyebrow")}
                </p>
                <h1 className="font-editorial text-3xl font-semibold text-ink sm:text-4xl">
                    {t("newTitle")}
                </h1>
                <p className="max-w-2xl text-sm text-ink-muted">{t("newSubtitle")}</p>
            </div>

            {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

            <Card className="bg-elevated p-6 sm:p-8">
                <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
                    <div className="space-y-1.5">
                        <Label htmlFor="new-title">{t("fields.title")}</Label>
                        <Input
                            id="new-title"
                            placeholder={t("fields.titlePlaceholder")}
                            aria-invalid={Boolean(errors.title)}
                            {...register("title")}
                        />
                        {errors.title && (
                            <p className="text-xs text-danger">{errors.title.message}</p>
                        )}
                    </div>

                    <div className="space-y-1.5">
                        <Label htmlFor="new-subtitle">{t("fields.subtitle")}</Label>
                        <Input
                            id="new-subtitle"
                            placeholder={t("fields.subtitlePlaceholder")}
                            {...register("subtitle")}
                        />
                    </div>

                    <div className="grid gap-4 sm:grid-cols-3">
                        <div className="space-y-1.5">
                            <Label htmlFor="new-category">{t("fields.category")}</Label>
                            <select
                                id="new-category"
                                disabled={loadingCats}
                                aria-invalid={Boolean(errors.category)}
                                className="flex h-11 w-full rounded-md border border-hairline bg-elevated px-3.5 text-sm text-ink focus-visible:border-brand focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/25"
                                {...register("category")}
                            >
                                <option value="">{t("fields.selectCategory")}</option>
                                {categories.map((cat) => (
                                    <option key={cat.id} value={cat.id}>
                                        {locale === "ar" ? cat.name_ar : cat.name_en}
                                    </option>
                                ))}
                            </select>
                            {errors.category && (
                                <p className="text-xs text-danger">{errors.category.message}</p>
                            )}
                        </div>

                        <div className="space-y-1.5">
                            <Label htmlFor="new-language">{t("fields.language")}</Label>
                            <select
                                id="new-language"
                                className="flex h-11 w-full rounded-md border border-hairline bg-elevated px-3.5 text-sm text-ink focus-visible:border-brand focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/25"
                                {...register("language")}
                            >
                                <option value="ar">{tCommon("arabic")}</option>
                                <option value="en">{tCommon("english")}</option>
                            </select>
                        </div>

                        <div className="space-y-1.5">
                            <Label htmlFor="new-level">{t("fields.level")}</Label>
                            <select
                                id="new-level"
                                className="flex h-11 w-full rounded-md border border-hairline bg-elevated px-3.5 text-sm text-ink focus-visible:border-brand focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/25"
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
                        <Label htmlFor="new-description">{t("fields.description")}</Label>
                        <Textarea
                            id="new-description"
                            rows={4}
                            placeholder={t("fields.descriptionPlaceholder")}
                            {...register("description")}
                        />
                    </div>

                    <div className="space-y-4 border-t border-hairline pt-5">
                        <label className="inline-flex items-center gap-2.5 text-sm font-medium text-ink cursor-pointer">
                            <input
                                type="checkbox"
                                className="h-4 w-4 accent-brand"
                                {...register("is_free")}
                            />
                            <span>{t("fields.isFree")}</span>
                        </label>

                        {!isFree && (
                            <div className="grid gap-4 sm:grid-cols-2">
                                <div className="space-y-1.5">
                                    <Label htmlFor="new-price">{t("fields.price")}</Label>
                                    <Input
                                        id="new-price"
                                        dir="ltr"
                                        inputMode="decimal"
                                        aria-invalid={Boolean(errors.price)}
                                        {...register("price")}
                                    />
                                    {errors.price && (
                                        <p className="text-xs text-danger">
                                            {errors.price.message}
                                        </p>
                                    )}
                                </div>

                                <div className="space-y-1.5">
                                    <Label htmlFor="new-currency">{t("fields.currency")}</Label>
                                    <select
                                        id="new-currency"
                                        className="flex h-11 w-full rounded-md border border-hairline bg-elevated px-3.5 text-sm text-ink focus-visible:border-brand focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand/25"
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

                    <div className="pt-2">
                        <Button type="submit" disabled={isSubmitting || loadingCats}>
                            {isSubmitting ? t("creating") : t("createSubmit")}
                        </Button>
                    </div>
                </form>
            </Card>
        </div>
    );
}