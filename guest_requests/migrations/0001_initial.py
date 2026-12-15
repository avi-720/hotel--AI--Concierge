from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("bookings", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="GuestRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("request_id", models.CharField(db_index=True, max_length=24, unique=True)),
                ("room_number", models.CharField(db_index=True, max_length=16)),
                (
                    "request_type",
                    models.CharField(
                        choices=[
                            ("extra_towels", "Extra Towels"),
                            ("drinking_water", "Drinking Water"),
                            ("room_cleaning", "Room Cleaning"),
                            ("food_service", "Food Service"),
                            ("maintenance", "Maintenance"),
                            ("laundry", "Laundry"),
                            ("other", "Other Guest Request"),
                        ],
                        default="other",
                        max_length=32,
                    ),
                ),
                ("description", models.TextField()),
                (
                    "priority",
                    models.CharField(
                        choices=[("low", "Low"), ("normal", "Normal"), ("high", "High"), ("urgent", "Urgent")],
                        default="normal",
                        max_length=16,
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("pending", "Pending"),
                            ("accepted", "Accepted"),
                            ("in_progress", "In Progress"),
                            ("completed", "Completed"),
                            ("cancelled", "Cancelled"),
                        ],
                        db_index=True,
                        default="pending",
                        max_length=20,
                    ),
                ),
                ("staff_notes", models.TextField(blank=True, default="")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "booking",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="service_requests",
                        to="bookings.booking",
                    ),
                ),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="guest_requests",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
        migrations.AddIndex(
            model_name="guestrequest",
            index=models.Index(fields=["user", "status"], name="guest_reque_user_id_48e4c1_idx"),
        ),
        migrations.AddIndex(
            model_name="guestrequest",
            index=models.Index(fields=["request_id"], name="guest_reque_request_27f9d8_idx"),
        ),
    ]
