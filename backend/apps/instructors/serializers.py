from rest_framework import serializers

from .models import InstructorProfile


class InstructorProfileSerializer(serializers.ModelSerializer):
    user_id = serializers.UUIDField(source="user.id", read_only=True)
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_full_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = InstructorProfile
        fields = (
            "id",
            "user_id",
            "user_email",
            "user_full_name",
            "headline",
            "bio",
            "expertise",
            "website_url",
            "status",
            "reviewed_at",
            "rejection_reason",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "user_id",
            "user_email",
            "user_full_name",
            "status",
            "reviewed_at",
            "rejection_reason",
            "created_at",
            "updated_at",
        )

    def validate_headline(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Headline cannot be blank.")
        return cleaned

    def validate_bio(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Bio cannot be blank.")
        return cleaned

    def validate_expertise(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Expertise cannot be blank.")
        return cleaned


class InstructorApplySerializer(serializers.Serializer):
    headline = serializers.CharField(max_length=160)
    bio = serializers.CharField(min_length=20)
    expertise = serializers.CharField(max_length=255)
    website_url = serializers.URLField(required=False, allow_blank=True, default="")

    def validate_headline(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Headline is required.")
        return cleaned

    def validate_bio(self, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 20:
            raise serializers.ValidationError("Bio must be at least 20 characters.")
        return cleaned

    def validate_expertise(self, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Expertise is required.")
        return cleaned


class InstructorReviewSerializer(serializers.Serializer):
    decision = serializers.ChoiceField(choices=["approve", "reject", "suspend"])
    rejection_reason = serializers.CharField(required=False, allow_blank=True, default="")

    def validate(self, attrs: dict) -> dict:
        if attrs["decision"] == "reject" and not attrs.get("rejection_reason", "").strip():
            raise serializers.ValidationError(
                {"rejection_reason": ["A rejection reason is required when rejecting."]}
            )
        return attrs