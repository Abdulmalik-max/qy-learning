from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.common.cache import invalidate_public_catalog_cache

from .models import InstructorProfile


@transaction.atomic
def apply_for_instructor(
    *,
    user,
    headline: str,
    bio: str,
    expertise: str,
    website_url: str = "",
) -> tuple[InstructorProfile, bool]:
    """
    Create an instructor application or resubmit a previously rejected one.
    Returns (profile, created).
    """
    existing = InstructorProfile.objects.select_for_update().filter(user=user).first()

    if existing is None:
        profile = InstructorProfile.objects.create(
            user=user,
            headline=headline.strip(),
            bio=bio.strip(),
            expertise=expertise.strip(),
            website_url=website_url.strip(),
            status=InstructorProfile.Status.PENDING,
        )
        return profile, True

    if existing.status == InstructorProfile.Status.REJECTED:
        existing.headline = headline.strip()
        existing.bio = bio.strip()
        existing.expertise = expertise.strip()
        existing.website_url = website_url.strip()
        existing.status = InstructorProfile.Status.PENDING
        existing.rejection_reason = ""
        existing.reviewed_by = None
        existing.reviewed_at = None
        existing.save(
            update_fields=[
                "headline",
                "bio",
                "expertise",
                "website_url",
                "status",
                "rejection_reason",
                "reviewed_by",
                "reviewed_at",
                "updated_at",
            ]
        )
        return existing, False

    if existing.status == InstructorProfile.Status.PENDING:
        raise ValidationError({"detail": "Your instructor application is already pending review."})
    if existing.status == InstructorProfile.Status.APPROVED:
        raise ValidationError({"detail": "Your account is already an approved instructor."})

    raise ValidationError(
        {"detail": "Suspended instructor accounts cannot reapply automatically."}
    )


@transaction.atomic
def review_instructor_application(
    *,
    profile: InstructorProfile,
    reviewer,
    decision: str,
    rejection_reason: str = "",
) -> InstructorProfile:
    """Apply an administrator moderation decision to an instructor profile."""
    locked = InstructorProfile.objects.select_for_update().get(pk=profile.pk)

    if decision == "approve":
        locked.status = InstructorProfile.Status.APPROVED
        locked.rejection_reason = ""
    elif decision == "reject":
        cleaned_reason = rejection_reason.strip()
        if not cleaned_reason:
            raise ValidationError(
                {"rejection_reason": ["A rejection reason is required when rejecting."]}
            )
        locked.status = InstructorProfile.Status.REJECTED
        locked.rejection_reason = cleaned_reason
    elif decision == "suspend":
        locked.status = InstructorProfile.Status.SUSPENDED
        locked.rejection_reason = rejection_reason.strip()
    else:
        raise ValidationError({"decision": ["Unsupported moderation decision."]})

    locked.reviewed_by = reviewer
    locked.reviewed_at = timezone.now()
    locked.save(
        update_fields=[
            "status",
            "rejection_reason",
            "reviewed_by",
            "reviewed_at",
            "updated_at",
        ]
    )
    invalidate_public_catalog_cache()
    return locked