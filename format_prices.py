import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'barbershop.settings')
django.setup()

from booking.models import Service

def add_commas(price_str):
    # Expects a string like "2000.00" or "15000.00"
    if '.' in price_str:
        integer_part, decimal_part = price_str.rsplit('.', 1)
    else:
        integer_part, decimal_part = price_str, '00'
    # Add commas to the integer part
    integer_with_commas = f"{int(integer_part):,}"
    return f"{integer_with_commas}.{decimal_part}"

for service in Service.objects.all():
    old_price = service.price
    new_price = add_commas(old_price)
    if old_price != new_price:
        service.price = new_price
        service.save()
        print(f"Updated {service.name}: {old_price} → {new_price}")

print("All prices formatted with commas.")