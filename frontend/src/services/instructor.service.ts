import { apiFetch } from "@/lib/api-client";
import type {
    InstructorApplyPayload,
    InstructorProfile,
} from "@/types/instructor";

export const instructorService = {
    getMe(locale?: string) {
        return apiFetch<InstructorProfile>("/instructors/me/", {
            method: "GET",
            locale,
        });
    },

    apply(payload: InstructorApplyPayload, locale?: string) {
        return apiFetch<InstructorProfile>("/instructors/apply/", {
            method: "POST",
            body: JSON.stringify(payload),
            locale,
        });
    },

    updateMe(payload: Partial<InstructorApplyPayload>, locale?: string) {
        return apiFetch<InstructorProfile>("/instructors/me/", {
            method: "PATCH",
            body: JSON.stringify(payload),
            locale,
        });
    },
};