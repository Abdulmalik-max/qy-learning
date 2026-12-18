from django.urls import path

from .views import (
    AdminCategoryDetailView,
    AdminCategoryListCreateView,
    CategoryListView,
)

urlpatterns = [
    path("categories/", CategoryListView.as_view(), name="catalog-categories"),
    path(
        "admin/categories/",
        AdminCategoryListCreateView.as_view(),
        name="catalog-admin-categories",
    ),
    path(
        "admin/categories/<uuid:pk>/",
        AdminCategoryDetailView.as_view(),
        name="catalog-admin-category-detail",
    ),
]