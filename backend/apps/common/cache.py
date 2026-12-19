from django.core.cache import cache

PUBLIC_CATEGORIES_CACHE_KEY = "catalog:categories:active:v1"
PUBLIC_FEATURED_COURSES_CACHE_KEY = "courses:featured:v1"
PUBLIC_CATALOG_CACHE_TTL = 300  # 5 minutes


def invalidate_public_catalog_cache() -> None:
    """Clear cached public catalog aggregates after moderation or taxonomy changes."""
    cache.delete_many(
        [
            PUBLIC_CATEGORIES_CACHE_KEY,
            PUBLIC_FEATURED_COURSES_CACHE_KEY,
        ]
    )