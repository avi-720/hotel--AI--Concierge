"""Idempotent management command to seed rooms, hotel information, and sample Nashik recommendations."""

from decimal import Decimal
from django.core.management.base import BaseCommand

from hotel_info.models import HotelInformation, LocalRecommendation
from rooms.models import Room, RoomCategory


class Command(BaseCommand):
    help = "Seeds initial room categories, rooms, hotel policies, and sample Nashik recommendations."

    def handle(self, *args, **options):
        categories_data = [
            {
                "name": "Standard Room",
                "slug": "standard",
                "description": (
                    "Thoughtfully appointed sanctuary featuring a plush queen bed, tailored cotton linens, "
                    "ergonomic work desk, rain shower, and quiet courtyard views."
                ),
                "base_price_per_night": Decimal("4500.00"),
                "max_capacity": 2,
                "size_sqft": 310,
                "amenities": "Queen Bed, High-Speed Wi-Fi, Rain Shower, Artisan Tea & Coffee, Work Desk, 24/7 Concierge",
                "image_path": "/static/images/room-standard.jpg",
            },
            {
                "name": "Deluxe Room",
                "slug": "deluxe",
                "description": (
                    "Spacious hillside retreat with a king-sized bed, velvet reading lounge, floor-to-ceiling "
                    "windows, and complimentary breakfast buffet for two."
                ),
                "base_price_per_night": Decimal("7200.00"),
                "max_capacity": 3,
                "size_sqft": 440,
                "amenities": "King Bed, Hillside View, Lounge Seating, Complimentary Breakfast, Smart TV, Espresso Bar",
                "image_path": "/static/images/room-deluxe.jpg",
            },
            {
                "name": "Premium Room",
                "slug": "premium",
                "description": (
                    "Signature top-floor suite offering a private living salon, panoramic Sahyadri terrace, "
                    "soaking tub, evening turndown service, and priority airport transfers."
                ),
                "base_price_per_night": Decimal("12500.00"),
                "max_capacity": 4,
                "size_sqft": 680,
                "amenities": "King Suite, Private Terrace, Separate Living Salon, Soaking Tub, Butler Service, Breakfast Included",
                "image_path": "/static/images/room-premium.jpg",
            },
        ]

        category_map = {}
        for item in categories_data:
            cat, _ = RoomCategory.objects.update_or_create(slug=item["slug"], defaults=item)
            category_map[item["slug"]] = cat

        rooms_data = [
            ("101", "standard", 1, "Courtyard View"),
            ("102", "standard", 1, "Garden View"),
            ("103", "standard", 1, "Courtyard View"),
            ("201", "deluxe", 2, "Sahyadri Hill View"),
            ("202", "deluxe", 2, "Vineyard Ridge View"),
            ("203", "deluxe", 2, "Poolside Vista"),
            ("301", "premium", 3, "Panoramic Sunset Terrace"),
            ("302", "premium", 3, "Panoramic Vineyard Terrace"),
            ("303", "premium", 3, "Royal Garden Terrace"),
        ]
        for room_num, slug, floor, view_type in rooms_data:
            Room.objects.update_or_create(
                room_number=room_num,
                defaults={
                    "category": category_map[slug],
                    "floor": floor,
                    "view_type": view_type,
                    "status": Room.STATUS_AVAILABLE,
                    "is_active": True,
                },
            )

        info_data = [
            (
                "breakfast",
                "Breakfast Timings",
                "Complimentary gourmet breakfast buffet featuring regional Maharashtrian specialties, freshly baked pastries, and live egg stations.",
                "Daily, 7:00 AM – 10:30 AM",
                "The Conservatory, Ground Floor",
            ),
            (
                "checkin_policy",
                "Check-in Policy",
                "Standard check-in begins at 2:00 PM. Valid government-issued photo ID is required at arrival. Early check-in is accommodated subject to room availability.",
                "From 2:00 PM IST",
                "Main Reception Lobby",
            ),
            (
                "checkout_policy",
                "Check-out Policy",
                "Standard check-out is until 11:00 AM. Express digital check-out and luggage storage are available through the concierge.",
                "Until 11:00 AM IST",
                "Main Reception Lobby",
            ),
            (
                "wifi",
                "Complimentary Wi-Fi",
                "High-speed symmetrical fiber Wi-Fi is complimentary across all suites, dining venues, and conference lounges. Connect to 'AureliaGrand_Guest' using your booking reference.",
                "24/7 Unlimited Access",
                "Property-wide",
            ),
            (
                "amenities",
                "Hotel Amenities",
                "Guests enjoy access to our temperature-controlled infinity pool, 24-hour fitness pavilion, Aurelia Wellness Spa, business library, and evening courtyard tea.",
                "Pool & Spa: 6:30 AM – 9:30 PM | Gym: 24 Hours",
                "East & Garden Wings",
            ),
            (
                "parking",
                "Valet & EV Parking",
                "Complimentary covered valet parking and 4 dedicated EV fast-charging bays are available for all resident and dining guests.",
                "24/7 Valet Service",
                "Main Porte-Cochère",
            ),
            (
                "restaurant",
                "Restaurant & In-Room Dining",
                "Saffron & Vine serves contemporary Indian and coastal cuisine for lunch and dinner. 24-hour curated in-room dining is available directly via our AI Concierge.",
                "Lunch: 12:30 PM – 3:30 PM | Dinner: 7:00 PM – 11:30 PM",
                "Mezzanine Level",
            ),
            (
                "contact",
                "Contact & Reception",
                "Reach our 24/7 front desk at +91 253 555 0190 or concierge@aureliagrand.example for airport transfers, group events, and special requests.",
                "24/7 Concierge Desk",
                "Gangapur Road, Nashik 422013",
            ),
        ]
        for category, title, summary, hours, loc in info_data:
            HotelInformation.objects.update_or_create(
                category=category,
                defaults={
                    "title": title,
                    "summary": summary,
                    "hours_or_details": hours,
                    "location_in_hotel": loc,
                    "is_active": True,
                },
            )

        recs_data = [
            (
                "Sula Vineyards Estate",
                "Nashik, Maharashtra",
                LocalRecommendation.CATEGORY_VINEYARD,
                "Sample Hotel Guide: Scenic hillside estate known for guided vineyard walks, tasting rooms, and sunset amphitheater views.",
                "~15 min drive (7 km)",
                "Vineyard tours, sunset tastings, open-air dining",
            ),
            (
                "Pandavleni Caves (Trirashmi Caves)",
                "Nashik, Maharashtra",
                LocalRecommendation.CATEGORY_HERITAGE,
                "Sample Hotel Guide: Ancient rock-cut Buddhist caves perched on Trirashmi hill offering panoramic views over Nashik valley.",
                "~22 min drive (11 km)",
                "Ancient stone carvings, morning hill hike, heritage architecture",
            ),
            (
                "Godavari Ghat & Ramkund",
                "Nashik, Maharashtra",
                LocalRecommendation.CATEGORY_SIGHTSEEING,
                "Sample Hotel Guide: Historic riverside steps along the sacred Godavari river featuring centuries-old stone temples and evening aarti.",
                "~18 min drive (6.5 km)",
                "Riverfront heritage walk, historic temples, evening lamps",
            ),
            (
                "Trimbakeshwar Jyotirlinga Temple",
                "Nashik, Maharashtra",
                LocalRecommendation.CATEGORY_HERITAGE,
                "Sample Hotel Guide: Revered black-stone temple nestled at the foothills of Brahmagiri mountain, origin of the Godavari river.",
                "~45 min drive (29 km)",
                "Hemadpanthi architecture, Brahmagiri hills, cultural heritage",
            ),
            (
                "Gangapur Dam Backwaters & Boat Club",
                "Nashik, Maharashtra",
                LocalRecommendation.CATEGORY_SIGHTSEEING,
                "Sample Hotel Guide: Serene lakeside promenade ideal for sunrise walks, birdwatching, and calm evening breezes.",
                "~12 min drive (5 km)",
                "Lakeside sunset, photography, calm nature trail",
            ),
            (
                "Saraf Bazaar & Sadhana Misal",
                "Nashik, Maharashtra",
                LocalRecommendation.CATEGORY_DINING,
                "Sample Hotel Guide: Experience authentic Nashik culinary traditions—famous spicy misal pav served in an open-air courtyard, plus local brassware markets.",
                "~16 min drive (6 km)",
                "Authentic Maharashtrian cuisine, spice markets, local crafts",
            ),
        ]
        for name, city, cat, desc, dist, highlights in recs_data:
            LocalRecommendation.objects.update_or_create(
                name=name,
                city=city,
                defaults={
                    "category": cat,
                    "description": desc,
                    "distance_from_hotel": dist,
                    "highlights": highlights,
                    "is_sample_content": True,
                    "is_active": True,
                },
            )

        self.stdout.write(self.style.SUCCESS("Successfully seeded AI Hotel Concierge sample data."))
