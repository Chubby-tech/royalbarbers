import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'barbershop.settings')
django.setup()

from booking.models import Service

image_map = {
    "Haircut": "https://images.unsplash.com/photo-1618376645601-5a8b88a6cffe?w=600&q=80",
    "Hair + Beard combo": "https://images.unsplash.com/photo-1562003388-7b5f5f95f6c8?w=600&q=80",
    "Head shave (clean bald cut)": "https://images.unsplash.com/photo-1598331668826-0ffbe877b0c5?w=600&q=80",
    "Hair wash": "https://images.unsplash.com/photo-1600948836101-f9ffda59d250?w=600&q=80",
    "Hair styling / finishing": "https://images.unsplash.com/photo-1599351431202-596416c8a9a6?w=600&q=80",
    "Beard trim": "https://images.unsplash.com/photo-1621605815971-fbc98d665033?w=600&q=80",
    "Beard shaping / carving": "https://images.unsplash.com/photo-1517832606297-7aa45a4a10a6?w=600&q=80",
    "Full beard grooming": "https://images.unsplash.com/photo-1622296089863-2e0f5e5bd4f6?w=600&q=80",
    "Hot towel shave": "https://images.unsplash.com/photo-1599351431202-596416c8a9a6?w=600&q=80",
    "Hair dye (basic colouring)": "https://images.unsplash.com/photo-1560179406-90b79c8c75b1?w=600&q=80",
    "Beard dye": "https://images.unsplash.com/photo-1586962397647-fa2384e73ac3?w=600&q=80",
    "Hair + beard dye combo": "https://images.unsplash.com/photo-1560179406-90b79c8c75b1?w=600&q=80",
    "Highlights / streak colouring": "https://images.unsplash.com/photo-1599351431202-596416c8a9a6?w=600&q=80",
    "Scalp treatment": "https://images.unsplash.com/photo-1570172619644-dfd03ed5d881?w=600&q=80",
    "Hair therapy treatment": "https://images.unsplash.com/photo-1560179406-90b79c8c75b1?w=600&q=80",
    "Deep conditioning wash": "https://images.unsplash.com/photo-1600948836101-f9ffda59d250?w=600&q=80",
    "Anti-hair loss treatment": "https://images.unsplash.com/photo-1570172619644-dfd03ed5d881?w=600&q=80",
    "Manicure": "https://images.unsplash.com/photo-1600699449109-3ee6f156e49e?w=600&q=80",
    "Pedicure": "https://images.unsplash.com/photo-1582095133404-3e0dee1e0a23?w=600&q=80",
    "Facial treatment": "https://images.unsplash.com/photo-1570172619644-dfd03ed5d881?w=600&q=80",
    "VIP Grooming Package": "https://images.unsplash.com/photo-1599351431202-596416c8a9a6?w=600&q=80",
    "Executive Package": "https://images.unsplash.com/photo-1562003388-7b5f5f95f6c8?w=600&q=80",
    "Royal Treatment Package": "https://images.unsplash.com/photo-1598331668826-0ffbe877b0c5?w=600&q=80",
    "Home service appointment": "https://images.unsplash.com/photo-1527799820374-dcf8d9d4a388?w=600&q=80",
    "Express 30-minute haircut": "https://images.unsplash.com/photo-1618376645601-5a8b88a6cffe?w=600&q=80",
    "Student discount service": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=600&q=80",
}

for service in Service.objects.all():
    if service.name in image_map:
        service.image_url = image_map[service.name]
        service.save()
        print(f"Updated {service.name}")
    else:
        print(f"No image for {service.name}")

print("Done.")