import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'barbershop.settings')
django.setup()

from booking.models import ServiceCategory, Service

# Clear existing data
Service.objects.all().delete()
ServiceCategory.objects.all().delete()

# Categories
cat_data = [
    "Core Hair Services",
    "Beard Services",
    "Colour & Enhancement",
    "Treatment & Care",
    "Grooming & Body Care",
    "Premium Packages",
    "Optional Modern Add-ons"
]
cats = {name: ServiceCategory.objects.create(name=name) for name in cat_data}

# Services (category name, service name, duration, price as string)
services = [
    ("Core Hair Services", "Haircut", 30, "2000.00"),
    ("Core Hair Services", "Hair + Beard combo", 45, "2500.00"),
    ("Core Hair Services", "Head shave (clean bald cut)", 25, "1500.00"),
    ("Core Hair Services", "Hair wash", 15, "5000.00"),
    ("Core Hair Services", "Hair styling / finishing", 20, "7000.00"),
    ("Beard Services", "Beard trim", 15, "1000.00"),
    ("Beard Services", "Beard shaping / carving", 20, "2000.00"),
    ("Beard Services", "Full beard grooming", 30, "3000.00"),
    ("Beard Services", "Hot towel shave", 30, "5000.00"),
    ("Colour & Enhancement", "Hair dye (basic colouring)", 45, "4000.00"),
    ("Colour & Enhancement", "Beard dye", 25, "3000.00"),
    ("Colour & Enhancement", "Hair + beard dye combo", 60, "5000.00"),
    ("Colour & Enhancement", "Highlights / streak colouring", 60, "6000.00"),
    ("Treatment & Care", "Scalp treatment", 30, "7000.00"),
    ("Treatment & Care", "Hair therapy treatment", 35, "10000.00"),
    ("Treatment & Care", "Deep conditioning wash", 20, "12000.00"),
    ("Treatment & Care", "Anti-hair loss treatment", 40, "15000.00"),
    ("Grooming & Body Care", "Manicure", 30, "5000.00"),
    ("Grooming & Body Care", "Pedicure", 40, "5000.00"),
    ("Grooming & Body Care", "Facial treatment", 25, "5000.00"),
    ("Premium Packages", "VIP Grooming Package", 75, "15000.00"),
    ("Premium Packages", "Executive Package", 60, "20000.00"),
    ("Premium Packages", "Royal Treatment Package", 120, "30000.00"),
    ("Optional Modern Add-ons", "Home service appointment", 45, "20000.00"),
    ("Optional Modern Add-ons", "Express 30-minute haircut", 30, "10000.00"),
    ("Optional Modern Add-ons", "Student discount service", 30, "1500.00"),
]

for cat_name, name, dur, price in services:
    Service.objects.create(
        category=cats[cat_name],
        name=name,
        duration=dur,
        price=price,   # now a string
        image_url=None  # we'll add images later
    )

print(f"Created {Service.objects.count()} services.")