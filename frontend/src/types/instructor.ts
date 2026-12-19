import type { InstructorStatus } from "./auth";

export interface InstructorProfile {
    id: string;
    user_id: string;
    user_email: string;
    user_full_name: string;
    headline: string;
    bio: string;
    expertise: string;
    website_url: string;
    status: InstructorStatus;
    reviewed_at: string | null;
    rejection_reason: string;
    created_at: string;
    updated_at: string;
}

export interface InstructorApplyPayload {
    headline: string;
    bio: string;
    expertise: string;
    website_url?: string;
}