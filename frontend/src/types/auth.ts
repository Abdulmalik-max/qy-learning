export type PreferredLanguage = "ar" | "en";
export type InstructorStatus = "pending" | "approved" | "rejected" | "suspended";

export interface UserProfile {
    id: string;
    email: string;
    first_name: string;
    last_name: string;
    full_name: string;
    phone_number: string;
    profile_picture: string | null;
    preferred_language: PreferredLanguage;
    instructor_status: InstructorStatus | null;
    is_staff: boolean;
    date_joined: string;
    updated_at: string;
}

export interface RegisterPayload {
    email: string;
    first_name: string;
    last_name: string;
    phone_number?: string;
    preferred_language?: PreferredLanguage;
    password: string;
    password_confirm: string;
}

export interface LoginPayload {
    email: string;
    password: string;
}

export interface UpdateProfilePayload {
    first_name?: string;
    last_name?: string;
    phone_number?: string;
    preferred_language?: PreferredLanguage;
}

export interface PasswordResetConfirmPayload {
    uid: string;
    token: string;
    new_password: string;
    new_password_confirm: string;
}