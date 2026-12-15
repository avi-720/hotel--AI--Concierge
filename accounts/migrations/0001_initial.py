from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="GuestProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("phone_number", models.CharField(blank=True, default="", max_length=20)),
                ("city", models.CharField(blank=True, default="", max_length=100)),
                ("country", models.CharField(blank=True, default="India", max_length=100)),
                (
                    "preferences",
                    models.TextField(
                        blank=True,
                        default="",
                        help_text="Dietary notes, pillow preferences, or accessibility requests.",
                    ),
                ),
                (
                    "loyalty_tier",
                    models.CharField(
                        choices=[("Silver", "Silver"), ("Gold", "Gold"), ("Platinum", "Platinum")],
                        default="Silver",
                        max_length=20,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "user",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="guest_profile",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "verbose_name": "Guest Profile",
                "verbose_name_plural": "Guest Profiles",
                "ordering": ["-created_at"],
            },
        ),
    ]
