from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.catalog.models import Category
from apps.common.cache import invalidate_public_catalog_cache
from apps.courses.models import Course, Lesson, Section
from apps.instructors.models import InstructorProfile

User = get_user_model()

DEMO_COURSES = [
    {
        "slug": "django-modular-monolith-craft",
        "instructor_email": "demo.architect@qylearning.local",
        "category_slug": "software-engineering",
        "title": "هندسة الأنظمة الخلفية باستخدام Django و PostgreSQL",
        "subtitle": "منهج عملي لبناء تطبيقات Modular Monolith آمنة وقابلة للتوسع.",
        "description": (
            "تعلّم كيفية تصميم وبناء أنظمة خلفية احترافية باستخدام Django 5.2 و DRF "
            "و PostgreSQL مع تركيز عملي على الأمان، الاختبارات الآلية، وهيكلة الخدمات."
        ),
        "learning_outcomes": [
            "تصميم معمارية Modular Monolith نظيفة وسهلة الصيانة",
            "بناء مصادقة آمنة تعتمد على HttpOnly Cookies و CSRF",
            "كتابة اختبارات pytest-django سريعة وشاملة",
        ],
        "requirements": [
            "معرفة أساسية بلغة Python",
            "إلمام مبسط بقواعد البيانات العلائقية",
        ],
        "language": Course.Language.ARABIC,
        "level": Course.Level.INTERMEDIATE,
        "price": Decimal("39.00"),
        "currency": Course.Currency.USD,
        "is_free": False,
        "sections": [
            {
                "title": "الأساس المعماري وإعداد البيئة",
                "description": "فصل الإعدادات وهيكلة التطبيقات بشكل تدريجي.",
                "lessons": [
                    {
                        "title": "لماذا نختار Modular Monolith بدلاً من Microservices المبكرة؟",
                        "lesson_type": Lesson.LessonType.ARTICLE,
                        "is_preview": True,
                        "duration_seconds": 420,
                        "content": (
                            "تمنحك معمارية Modular Monolith سرعة التطوير والوضوح التشغيلي "
                            "مع الحفاظ على حدود واضحة بين المجالات البرمجية."
                        ),
                    },
                    {
                        "title": "إعداد طبقة الخدمات والمعاملات الذرية",
                        "lesson_type": Lesson.LessonType.VIDEO,
                        "is_preview": False,
                        "duration_seconds": 960,
                        "content": "ملاحظات الدرس الخاص بالمشتركين حول transaction.atomic.",
                    },
                ],
            },
            {
                "title": "أمان واجهات البرمجة والاختبارات",
                "description": "حماية نقاط النهاية وبناء اختبارات IDOR.",
                "lessons": [
                    {
                        "title": "منع ثغرات الصلاحيات على مستوى الكائنات",
                        "lesson_type": Lesson.LessonType.ARTICLE,
                        "is_preview": False,
                        "duration_seconds": 600,
                        "content": "محتوى محمي يشرح كتابة Object-Level Permissions.",
                    },
                ],
            },
        ],
    },
    {
        "slug": "bilingual-editorial-design-systems",
        "instructor_email": "demo.designer@qylearning.local",
        "category_slug": "design-and-craft",
        "title": "Bilingual Editorial Design Systems (RTL & LTR)",
        "subtitle": "Craft warm, calm web interfaces in Arabic and English with Tailwind CSS.",
        "description": (
            "Explore typography pairing, warm color systems, CSS logical properties, "
            "and accessible component architecture for modern bilingual products."
        ),
        "learning_outcomes": [
            "Pair Arabic and Latin editorial fonts harmoniously",
            "Build true RTL/LTR layouts using CSS logical properties",
            "Design token-driven Light and Dark modes without visual clutter",
        ],
        "requirements": ["Familiarity with HTML, CSS, and modern React or Next.js"],
        "language": Course.Language.ENGLISH,
        "level": Course.Level.ALL_LEVELS,
        "price": Decimal("0.00"),
        "currency": Course.Currency.USD,
        "is_free": True,
        "sections": [
            {
                "title": "Editorial Foundations & Color",
                "description": "Moving beyond generic SaaS templates.",
                "lessons": [
                    {
                        "title": "Warm Canvas vs. Cold White Interfaces",
                        "lesson_type": Lesson.LessonType.ARTICLE,
                        "is_preview": True,
                        "duration_seconds": 360,
                        "content": (
                            "Warm paper surfaces reduce eye fatigue during long study sessions "
                            "and immediately establish a recognizable visual voice."
                        ),
                    },
                    {
                        "title": "CSS Logical Properties in Practice",
                        "lesson_type": Lesson.LessonType.ARTICLE,
                        "is_preview": False,
                        "duration_seconds": 540,
                        "content": "Protected lesson notes on ms-*, me-*, border-e, and icons.",
                    },
                ],
            },
        ],
    },
    {
        "slug": "applied-rag-and-search-pipelines",
        "instructor_email": "demo.architect@qylearning.local",
        "category_slug": "data-and-ai",
        "title": "Applied Retrieval & Search Engineering in Python",
        "subtitle": "Combine lexical search, vector embeddings, and cross-encoder reranking.",
        "description": (
            "A focused engineering workshop on building accurate document search and "
            "retrieval-augmented generation pipelines with measurable evaluation."
        ),
        "learning_outcomes": [
            "Combine BM25 lexical retrieval with dense vector search",
            "Apply cross-encoder reranking for high-precision top-k results",
            "Evaluate retrieval quality systematically before shipping",
        ],
        "requirements": ["Intermediate Python experience"],
        "language": Course.Language.ENGLISH,
        "level": Course.Level.ADVANCED,
        "price": Decimal("59.00"),
        "currency": Course.Currency.USD,
        "is_free": False,
        "sections": [
            {
                "title": "Hybrid Retrieval Architecture",
                "description": "Balancing recall and precision.",
                "lessons": [
                    {
                        "title": "Why Hybrid Search Outperforms Vector-Only Pipelines",
                        "lesson_type": Lesson.LessonType.ARTICLE,
                        "is_preview": True,
                        "duration_seconds": 480,
                        "content": (
                            "Exact domain terms, identifiers, and Arabic morphological forms "
                            "benefit significantly from combining BM25 with "
                            "multilingual embeddings."
                        ),
                    },
                ],
            },
        ],
    },
    {
        "slug": "practical-accounting-for-founders",
        "instructor_email": "demo.designer@qylearning.local",
        "category_slug": "business-and-finance",
        "title": "أساسيات الإدارة المالية للمشاريع الناشئة والمستقلين",
        "subtitle": "دليل عملي لفهم التدفقات النقدية، التسعير، ونقطة التعادل بوضوح.",
        "description": (
            "دورة تطبيقية تساعد رواد الأعمال والمستقلين على قراءة القوائم المالية الأساسية "
            "ووضع خطط تسعير واقعية تضمن استدامة المشروع."
        ),
        "learning_outcomes": [
            "بناء جدول تدفقات نقدية شهري واضح",
            "حساب هامش الربح ونقطة التعادل بدقة",
        ],
        "requirements": ["لا توجد متطلبات مسبقة"],
        "language": Course.Language.ARABIC,
        "level": Course.Level.BEGINNER,
        "price": Decimal("0.00"),
        "currency": Course.Currency.USD,
        "is_free": True,
        "sections": [
            {
                "title": "فهم الأرقام الأساسية",
                "description": "الإيرادات والتكاليف والربح الصافي.",
                "lessons": [
                    {
                        "title": "الفرق بين الربح المحاسبي والتدفق النقدي",
                        "lesson_type": Lesson.LessonType.ARTICLE,
                        "is_preview": True,
                        "duration_seconds": 300,
                        "content": (
                            "قد يحقق المشروع أرباحاً على الورق لكنه يتعثر نقدياً إذا لم تُدر "
                            "مواعيد التحصيل والمصروفات بعناية."
                        ),
                    },
                ],
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Seed idempotent bilingual demo instructors and published courses for local UI testing."

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        if Category.objects.count() == 0:
            call_command("seed_categories")

        instructors = {}
        demo_accounts = [
            (
                "demo.architect@qylearning.local",
                "طارق",
                "المنصور",
                "Senior Backend & AI Systems Architect",
                "Python, Django, PostgreSQL, Search Systems",
                "مهندس برمجيات متخصص في بناء الأنظمة الخلفية وتطبيقات البحث والذكاء الاصطناعي.",
            ),
            (
                "demo.designer@qylearning.local",
                "Lina",
                "Al-Harbi",
                "Editorial Product Designer & Educator",
                "Design Systems, Typography, Bilingual UX",
                "Product designer focused on calm editorial design systems and bilingual craft.",
            ),
        ]

        for email, first, last, headline, expertise, bio in demo_accounts:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "is_active": True,
                },
            )
            if created:
                user.set_password("DemoInstructor!2026")
                user.save(update_fields=["password"])

            profile, _ = InstructorProfile.objects.update_or_create(
                user=user,
                defaults={
                    "headline": headline,
                    "expertise": expertise,
                    "bio": bio,
                    "status": InstructorProfile.Status.APPROVED,
                    "reviewed_at": timezone.now(),
                },
            )
            instructors[email] = profile

        created_courses = 0
        for item in DEMO_COURSES:
            category = Category.objects.get(slug=item["category_slug"])
            course, created = Course.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "instructor": instructors[item["instructor_email"]],
                    "category": category,
                    "title": item["title"],
                    "subtitle": item["subtitle"],
                    "description": item["description"],
                    "learning_outcomes": item["learning_outcomes"],
                    "requirements": item["requirements"],
                    "language": item["language"],
                    "level": item["level"],
                    "price": item["price"],
                    "currency": item["currency"],
                    "is_free": item["is_free"],
                    "status": Course.Status.PUBLISHED,
                    "published_at": timezone.now(),
                },
            )
            if created:
                created_courses += 1

            # Ensure curriculum exists cleanly on fresh seed
            if course.sections.count() == 0:
                for sec_idx, sec_data in enumerate(item["sections"], start=1):
                    section = Section.objects.create(
                        course=course,
                        title=sec_data["title"],
                        description=sec_data["description"],
                        order=sec_idx,
                    )
                    for les_idx, les_data in enumerate(sec_data["lessons"], start=1):
                        Lesson.objects.create(
                            section=section,
                            title=les_data["title"],
                            lesson_type=les_data["lesson_type"],
                            is_preview=les_data["is_preview"],
                            duration_seconds=les_data["duration_seconds"],
                            content=les_data["content"],
                            order=les_idx,
                        )

        invalidate_public_catalog_cache()
        self.stdout.write(
            self.style.SUCCESS(
                f"Demo catalog ready ({created_courses} new courses created, "
                f"{len(DEMO_COURSES)} total)."
            )
        )