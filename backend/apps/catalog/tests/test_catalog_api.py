import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.catalog.models import Category

User = get_user_model()


@pytest.fixture
def learner(db):
    return User.objects.create_user(
        email="learner.cat@qylearning.com",
        password="StrongPassword!2026",
        first_name="Reem",
        last_name="Adel",
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email="admin.cat@qylearning.com",
        password="AdminPassword!2026",
        first_name="Catalog",
        last_name="Admin",
    )


@pytest.mark.django_db
class TestCatalogAPI:
    def test_public_categories_endpoint_returns_only_active_ordered(self):
        Category.objects.create(
            slug="design",
            name_en="Design",
            name_ar="التصميم",
            display_order=2,
            is_active=True,
        )
        Category.objects.create(
            slug="engineering",
            name_en="Engineering",
            name_ar="الهندسة",
            display_order=1,
            is_active=True,
        )
        Category.objects.create(
            slug="archived",
            name_en="Archived",
            name_ar="مؤرشف",
            display_order=0,
            is_active=False,
        )

        client = APIClient()
        res = client.get(reverse("catalog-categories"))

        assert res.status_code == status.HTTP_200_OK
        assert [c["slug"] for c in res.data] == ["engineering", "design"]

    def test_non_admin_cannot_create_category(self, learner):
        client = APIClient()
        client.force_authenticate(user=learner)

        res = client.post(
            reverse("catalog-admin-categories"),
            {"name_en": "Music", "name_ar": "الموسيقى"},
            format="json",
        )
        assert res.status_code == status.HTTP_403_FORBIDDEN

    def test_admin_can_create_update_and_delete_category(self, admin_user):
        client = APIClient()
        client.force_authenticate(user=admin_user)

        create_res = client.post(
            reverse("catalog-admin-categories"),
            {
                "name_en": "Mobile Development",
                "name_ar": "تطوير تطبيقات الجوال",
                "display_order": 5,
            },
            format="json",
        )
        assert create_res.status_code == status.HTTP_201_CREATED
        assert create_res.data["slug"] == "mobile-development"
        cat_id = create_res.data["id"]

        patch_res = client.patch(
            reverse("catalog-admin-category-detail", kwargs={"pk": cat_id}),
            {"is_active": False},
            format="json",
        )
        assert patch_res.status_code == status.HTTP_200_OK
        assert patch_res.data["is_active"] is False

        del_res = client.delete(reverse("catalog-admin-category-detail", kwargs={"pk": cat_id}))
        assert del_res.status_code == status.HTTP_204_NO_CONTENT
        assert Category.objects.filter(pk=cat_id).exists() is False