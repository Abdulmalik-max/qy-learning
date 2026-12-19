import { apiFetch } from "@/lib/api-client";
import type { Category } from "@/types/catalog";

export const catalogService = {
    listCategories(locale?: string) {
        return apiFetch<Category[]>("/catalog/categories/", {
            method: "GET",
            skipRefresh: true,
            locale,
        });
    },
};