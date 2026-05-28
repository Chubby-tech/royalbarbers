from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models.signals import post_save
from django.dispatch import receiver

class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=20, blank=True, default='')
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    staff_rank = models.IntegerField(
        choices=[(i, str(i)) for i in range(1, 6)],
        blank=True,
        null=True,
        help_text="Only for staff members (1‑5)"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} — {self.phone_number or 'No phone'}"

@receiver(post_save, sender=User)
def create_or_update_profile(sender, instance, created, **kwargs):
    """Auto-create a CustomerProfile whenever a new User is created."""
    if created:
        CustomerProfile.objects.get_or_create(user=instance)


class ServiceCategory(models.Model):
    name = models.CharField(max_length=100)

    image_url = models.URLField(max_length=500, blank=True, null=True, help_text="Direct image URL (e.g., from Unsplash)")

    def __str__(self):
        return self.name

        

class Service(models.Model):
    category = models.ForeignKey(ServiceCategory, on_delete=models.CASCADE, related_name='services')
    name = models.CharField(max_length=200)
    duration = models.IntegerField(help_text="Duration in minutes", default=30)
    price = models.CharField(max_length=20, default='0.00')
    image_url = models.URLField(max_length=500, blank=True, null=True, help_text="Direct image URL (e.g., from Unsplash)")

    def __str__(self):
        return f"{self.name} ({self.category.name})"

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    PAYMENT_CHOICES = [
        ('pay_at_shop', 'Pay at Shop'),
        ('deposit_paid', 'Deposit Paid'),
        ('full_paid', 'Full Paid'),
    ]

    staff = models.ForeignKey(
    User,
    null=True,
    blank=True,
    on_delete=models.SET_NULL,
    related_name='assigned_appointments'
)

    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=15, choices=PAYMENT_CHOICES, default='pay_at_shop')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Prevent double booking at the database level
        # unique_together = ['date', 'time']
        pass
   
    
    def __str__(self):
        return f"{self.customer.username} - {self.service.name} on {self.date} at {self.time}"


class Review(models.Model):
    """Customer review/rating for the salon."""
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Rating from 1 to 5 stars"
    )
    comment = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.customer.username} — {self.rating}★"
    
class SupportTicket(models.Model):
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='support_tickets')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL, related_name='resolved_tickets'
    )

    def __str__(self):
        return f"Ticket #{self.id} - {self.subject} ({'Resolved' if self.is_resolved else 'Open'})"