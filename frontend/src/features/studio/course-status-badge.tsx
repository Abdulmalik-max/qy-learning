"use client";

import { useTranslations } from "next-intl";

import { Badge } from "@/components/ui/badge";
import type { CourseStatus } from "@/types/course";

const STATUS_VARIANT: Record<
    CourseStatus,
    "neutral" | "accent" | "brand" | "danger"
> = {
    draft: "neutral",
    pending_review: "accent",
    published: "brand",
    rejected: "danger",
    archived: "neutral",
};

export function CourseStatusBadge({ status }: { status: CourseStatus }) {
    const t = useTranslations("studio.status");
    return <Badge variant={STATUS_VARIANT[status]}>{t(status)}</Badge>;
}