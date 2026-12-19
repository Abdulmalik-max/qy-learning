export type CourseLanguage = "ar" | "en";
export type CourseLevel = "beginner" | "intermediate" | "advanced" | "all_levels";
export type CourseCurrency = "USD" | "YER" | "SAR";
export type CourseStatus =
    | "draft"
    | "pending_review"
    | "published"
    | "rejected"
    | "archived";
export type LessonType = "video" | "article";

export interface Lesson {
    id: string;
    section_id: string;
    title: string;
    lesson_type: LessonType;
    content: string;
    is_preview: boolean;
    duration_seconds: number;
    order: number;
    created_at: string;
    updated_at: string;
}

export interface Section {
    id: string;
    course_id: string;
    title: string;
    description: string;
    order: number;
    lessons: Lesson[];
    created_at: string;
    updated_at: string;
}

export interface CourseListItem {
    id: string;
    title: string;
    slug: string;
    subtitle: string;
    category: string;
    category_name_ar: string;
    category_name_en: string;
    instructor_name: string;
    language: CourseLanguage;
    level: CourseLevel;
    thumbnail: string | null;
    price: string;
    currency: CourseCurrency;
    is_free: boolean;
    status: CourseStatus;
    rejection_reason: string;
    section_count: number;
    lesson_count: number;
    published_at: string | null;
    created_at: string;
    updated_at: string;
}

export interface CourseDetail extends CourseListItem {
    description: string;
    learning_outcomes: string[];
    requirements: string[];
    sections: Section[];
    readiness_issues: string[];
}

export interface CourseCreatePayload {
    category: string;
    title: string;
    subtitle?: string;
    description?: string;
    learning_outcomes?: string[];
    requirements?: string[];
    language?: CourseLanguage;
    level?: CourseLevel;
    price?: string;
    currency?: CourseCurrency;
    is_free?: boolean;
}

export type CourseUpdatePayload = Partial<CourseCreatePayload>;

export interface SectionWritePayload {
    title: string;
    description?: string;
}

export interface LessonWritePayload {
    title: string;
    lesson_type?: LessonType;
    content?: string;
    is_preview?: boolean;
    duration_seconds?: number;
}