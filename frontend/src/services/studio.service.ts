import { apiFetch } from "@/lib/api-client";
import type {
    CourseCreatePayload,
    CourseDetail,
    CourseListItem,
    CourseUpdatePayload,
    Lesson,
    LessonWritePayload,
    Section,
    SectionWritePayload,
} from "@/types/course";

export const studioService = {
    listCourses(locale?: string) {
        return apiFetch<CourseListItem[]>("/studio/courses/", {
            method: "GET",
            locale,
        });
    },

    createCourse(payload: CourseCreatePayload, locale?: string) {
        return apiFetch<CourseDetail>("/studio/courses/", {
            method: "POST",
            body: JSON.stringify(payload),
            locale,
        });
    },

    getCourse(courseId: string, locale?: string) {
        return apiFetch<CourseDetail>(`/studio/courses/${courseId}/`, {
            method: "GET",
            locale,
        });
    },

    updateCourse(courseId: string, payload: CourseUpdatePayload, locale?: string) {
        return apiFetch<CourseDetail>(`/studio/courses/${courseId}/`, {
            method: "PATCH",
            body: JSON.stringify(payload),
            locale,
        });
    },

    deleteCourse(courseId: string, locale?: string) {
        return apiFetch<null>(`/studio/courses/${courseId}/`, {
            method: "DELETE",
            locale,
        });
    },

    submitCourse(courseId: string, locale?: string) {
        return apiFetch<CourseDetail>(`/studio/courses/${courseId}/submit/`, {
            method: "POST",
            locale,
        });
    },

    createSection(courseId: string, payload: SectionWritePayload, locale?: string) {
        return apiFetch<Section>(`/studio/courses/${courseId}/sections/`, {
            method: "POST",
            body: JSON.stringify(payload),
            locale,
        });
    },

    updateSection(
        courseId: string,
        sectionId: string,
        payload: Partial<SectionWritePayload>,
        locale?: string,
    ) {
        return apiFetch<Section>(`/studio/courses/${courseId}/sections/${sectionId}/`, {
            method: "PATCH",
            body: JSON.stringify(payload),
            locale,
        });
    },

    deleteSection(courseId: string, sectionId: string, locale?: string) {
        return apiFetch<null>(`/studio/courses/${courseId}/sections/${sectionId}/`, {
            method: "DELETE",
            locale,
        });
    },

    reorderSections(courseId: string, orderedIds: string[], locale?: string) {
        return apiFetch<Section[]>(`/studio/courses/${courseId}/sections/reorder/`, {
            method: "POST",
            body: JSON.stringify({ ordered_ids: orderedIds }),
            locale,
        });
    },

    createLesson(
        courseId: string,
        sectionId: string,
        payload: LessonWritePayload,
        locale?: string,
    ) {
        return apiFetch<Lesson>(
            `/studio/courses/${courseId}/sections/${sectionId}/lessons/`,
            {
                method: "POST",
                body: JSON.stringify(payload),
                locale,
            },
        );
    },

    updateLesson(
        courseId: string,
        lessonId: string,
        payload: Partial<LessonWritePayload>,
        locale?: string,
    ) {
        return apiFetch<Lesson>(`/studio/courses/${courseId}/lessons/${lessonId}/`, {
            method: "PATCH",
            body: JSON.stringify(payload),
            locale,
        });
    },

    deleteLesson(courseId: string, lessonId: string, locale?: string) {
        return apiFetch<null>(`/studio/courses/${courseId}/lessons/${lessonId}/`, {
            method: "DELETE",
            locale,
        });
    },

    reorderLessons(
        courseId: string,
        sectionId: string,
        orderedIds: string[],
        locale?: string,
    ) {
        return apiFetch<Lesson[]>(
            `/studio/courses/${courseId}/sections/${sectionId}/lessons/reorder/`,
            {
                method: "POST",
                body: JSON.stringify({ ordered_ids: orderedIds }),
                locale,
            },
        );
    },
};