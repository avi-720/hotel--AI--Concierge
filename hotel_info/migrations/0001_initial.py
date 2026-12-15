from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="HotelInformation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("category", models.CharField(db_index=True, max_length=64, unique=True)),
                ("title", models.CharField(max_length=120)),
                ("summary", models.TextField()),
                ("hours_or_details", models.CharField(blank=True, default="", max_length=160)),
                ("location_in_hotel", models.CharField(blank=True, default="", max_length=120)),
                ("is_active", models.BooleanField(default=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Hotel Information",
                "verbose_name_plural": "Hotel Information",
                "ordering": ["title"],
            },
        ),
        migrations.CreateModel(
            name="LocalRecommendation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("city", models.CharField(db_index=True, default="Nashik, Maharashtra", max_length=80)),
                (
                    "category",
                    models.CharField(
                        choices=[
                            ("sightseeing", "Sightseeing"),
                            ("dining", "Restaurants & Dining"),
                            ("vineyard", "Vineyards"),
                            ("shopping", "Shopping"),
                            ("heritage", "Heritage & Temples"),
                        ],
                        db_index=True,
                        default="sightseeing",
                        max_length=32,
                    ),
                ),
                ("description", models.TextField()),
                ("distance_from_hotel", models.CharField(blank=True, default="", max_length=64)),
                ("highlights", models.CharField(blank=True, default="", max_length=255)),
                (
                    "is_sample_content",
                    models.BooleanField(
                        default=True,
                        help_text="Indicates curated sample hotel content editable in Django Admin.",
                    ),
                ),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "verbose_name": "Local Recommendation",
                "verbose_name_plural": "Local Recommendations",
                "ordering": ["name"],
            },
        ),
    ]
