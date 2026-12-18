from django.core.management.base import BaseCommand

from apps.catalog.models import Category

DEFAULT_CATEGORIES = [
    {
        "slug": "software-engineering",
        "name_en": "Software Engineering",
        "name_ar": "هندسة البرمجيات",
        "description_en": "Backend systems, web development, mobile apps, and architecture.",
        "description_ar": "تطوير الويب، الأنظمة الخلفية، تطبيقات الجوال، وهندسة البرمجيات.",
        "display_order": 1,
    },
    {
        "slug": "data-and-ai",
        "name_en": "Data Science & AI",
        "name_ar": "علوم البيانات والذكاء الاصطناعي",
        "description_en": "Machine learning, analytics, and applied artificial intelligence.",
        "description_ar": "تعلّم الآلة، تحليل البيانات، وتطبيقات الذكاء الاصطناعي.",
        "display_order": 2,
    },
    {
        "slug": "design-and-craft",
        "name_en": "Design & Creative Craft",
        "name_ar": "التصميم والإبداع البصري",
        "description_en": "UI/UX design, typography, graphic systems, and digital illustration.",
        "description_ar": "تصميم واجهات وتجربة المستخدم، التايبوغرافي، والهويات البصرية.",
        "display_order": 3,
    },
    {
        "slug": "business-and-finance",
        "name_en": "Business & Finance",
        "name_ar": "الأعمال والمالية",
        "description_en": "Entrepreneurship, accounting, product strategy, and operations.",
        "description_ar": "ريادة الأعمال، المحاسبة، إدارة المنتجات، والعمليات التشغيلية.",
        "display_order": 4,
    },
    {
        "slug": "languages",
        "name_en": "Languages",
        "name_ar": "اللغات",
        "description_en": "Arabic, English, and structured language mastery.",
        "description_ar": "تعليم العربية والإنجليزية ومهارات التواصل اللغوي.",
        "display_order": 5,
    },
    {
        "slug": "sciences-and-math",
        "name_en": "Sciences & Mathematics",
        "name_ar": "العلوم والرياضيات",
        "description_en": "Foundational mathematics, chemistry, physics, and engineering math.",
        "description_ar": "الرياضيات، الكيمياء، الفيزياء، والعلوم التطبيقية.",
        "display_order": 6,
    },
]


class Command(BaseCommand):
    help = "Seed default bilingual course categories (idempotent)."

    def handle(self, *args, **options) -> None:
        created_count = 0
        updated_count = 0

        for item in DEFAULT_CATEGORIES:
            _, created = Category.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "name_en": item["name_en"],
                    "name_ar": item["name_ar"],
                    "description_en": item["description_en"],
                    "description_ar": item["description_ar"],
                    "display_order": item["display_order"],
                    "is_active": True,
                },
            )
            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Categories seeded: {created_count} created, {updated_count} updated."
            )
        )