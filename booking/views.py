from datetime import timezone
from booking.models import ServiceCategory
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from .forms import CustomerRegistrationForm, SupportTicketForm
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Service, Appointment, SupportTicket
from .forms import AppointmentForm
from django.urls import reverse
from django.db import IntegrityError
from datetime import time, timedelta, datetime
from django.utils import timezone
from .models import Service, Appointment, CustomerProfile
from .models import Review
from django.contrib.auth.models import User
from django.db import models  
from django.db.models import Count # already have, but for Count
from django.contrib import messages

def register(request):
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Save phone number to the auto-created profile
            phone = form.cleaned_data.get('phone_number', '')
            if hasattr(user, 'profile'):
                user.profile.phone_number = phone
                user.profile.save()
            login(request, user, backend='booking.backends.EmailAuthBackend')
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
    else:
        form = CustomerRegistrationForm()
    return render(request, 'booking/register.html', {'form': form})



@login_required
def book_redirect(request):

    if request.user.is_staff:
        messages.warning(request, "Staff members cannot book appointments.")
        return redirect('dashboard')
    service_id = request.GET.get('service_id')
    url = reverse('book')
    if service_id:
        url += f'?service_id={service_id}'
    return redirect(url)
    # Capture the service_id if provided
    service_id = request.GET.get('service_id')
    if request.user.is_authenticated:
        # Go to booking, passing the service_id along
        url = reverse('book')
        if service_id:
            url += f'?service_id={service_id}'
        return redirect(url)
    else:
        # Unauthenticated: send to register, and after login return to book with service_id
        book_url = reverse('book')
        if service_id:
            book_url += f'?service_id={service_id}'
        register_url = reverse('register')
        return redirect(f'{register_url}?next={book_url}')




from datetime import time, timedelta, datetime, date
from django.utils import timezone
from django.contrib import messages

@login_required
def book_appointment(request):
    # Prevent staff from booking
    if request.user.is_staff:
        messages.warning(request, "Staff members cannot book appointments.")
        return redirect('dashboard')

    # Determine the date (default today)
    date_str = request.GET.get('date')
    if date_str:
        try:
            chosen_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            chosen_date = date.today()
    else:
        chosen_date = date.today()

    # All possible 30‑min slots from 9:00 to 17:00
    slot_times = []
    t = time(9, 0)
    end = time(17, 0)
    while t <= end:
        slot_times.append(t)
        t = (datetime.combine(chosen_date, t) + timedelta(minutes=30)).time()

    # Active appointments (exclude rejected) for this date
    active_appointments = Appointment.objects.filter(date=chosen_date).exclude(
    status__in=['rejected', 'cancelled']
    )

    # Calculate blocked start times (appointment start + 2‑hour buffer)
    blocked_starts = set()
    for appt in active_appointments:
        appt_start = appt.time
        blocked_starts.add(appt_start)
        # Buffer of 2 hours (4 additional 30‑min slots)
        for offset in [30, 60, 90, 120]:
            blocked_time = (datetime.combine(chosen_date, appt_start) + timedelta(minutes=offset)).time()
            if blocked_time in slot_times:
                blocked_starts.add(blocked_time)

    # Build available_slots list for display
    available_slots = []
    for slot in slot_times:
        slot_str = slot.strftime('%H:%M')
        is_blocked = slot in blocked_starts
        available_slots.append({
            'time': slot_str,
            'booked': is_blocked,
        })

    # Service availability based on free slots
    services = Service.objects.all()
    services_with_availability = []
    for srv in services:
        slots_needed = (srv.duration + 29) // 30   # ceil(duration/30)
        available = False
        for i in range(len(slot_times) - slots_needed + 1):
            needed = [slot_times[j] for j in range(i, i + slots_needed)]
            if all(slot not in blocked_starts for slot in needed):
                available = True
                break
        services_with_availability.append({
            'service': srv,
            'available_today': available,
        })

    # Handle form submission
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            sel_date = form.cleaned_data['date']
            sel_time = form.cleaned_data['time']
            sel_service = form.cleaned_data['service']

            # Double‑booking check: must ignore rejected appointments
            if active_appointments.filter(date=sel_date, time=sel_time).exists():
                form.add_error('time', "This slot is already booked.")
            else:
                appointment = form.save(commit=False)
                appointment.customer = request.user
                appointment.status = 'pending'
                appointment.save()
                return redirect('success')
    else:
        initial = {}
        service_id = request.GET.get('service_id')
        if service_id:
            try:
                initial['service'] = Service.objects.get(id=service_id)
            except Service.DoesNotExist:
                pass
        form = AppointmentForm(initial=initial)

    context = {
        'form': form,
        'services_with_availability': services_with_availability,
        'available_slots': available_slots,
        'chosen_date': chosen_date,
    }
    return render(request, 'booking/book.html', context)



def success(request):
    return render(request, 'booking/success.html')

def home(request):
    premium_names = [
        "VIP Grooming Package",
        "Executive Package",
        "Royal Treatment Package"
    ]
    premium_services = Service.objects.filter(name__in=premium_names)
    latest_reviews = Review.objects.order_by('-created_at')[:3]
    return render(request, 'booking/home.html', {
        'premium_services': premium_services,
        'latest_reviews': latest_reviews,
    })

@staff_member_required
def dashboard(request):
    # Appointments assigned to this staff member (approved by them)
    my_appointments = Appointment.objects.filter(
        staff=request.user
    ).order_by('date', 'time')

    # All pending appointments (unassigned) – any date
    pending_appointments = Appointment.objects.filter(
        status='pending',
        staff__isnull=True
    ).order_by('date', 'time')

    context = {
        'my_appointments': my_appointments,
        'pending_appointments': pending_appointments,
    }
    return render(request, 'booking/dashboard.html', context)

@staff_member_required
def update_status(request, appointment_id, new_status):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    if new_status == 'approved':
        appointment.status = 'approved'
        appointment.staff = request.user   # assign to the staff who approved it
        appointment.save()
        messages.success(request, f"Appointment approved and assigned to you.")
    elif new_status == 'rejected':
        appointment.status = 'rejected'
        appointment.staff = None
        appointment.save()
        messages.info(request, "Appointment rejected.")
    return redirect('dashboard')

# ---------- Customer Dashboard ----------
@login_required
def user_dashboard(request):
    if request.user.is_staff:
        return redirect('staff_profile')   # staff have their own dashboard
    now = timezone.now()
    upcoming = Appointment.objects.filter(
        customer=request.user, date__gte=now.date()
    ).order_by('date', 'time')
    past = Appointment.objects.filter(
        customer=request.user, date__lt=now.date()
    ).order_by('-date', '-time')
    profile = request.user.profile
    return render(request, 'booking/user_dashboard.html', {
        'upcoming': upcoming,
        'past': past,
        'profile': profile,
    })

from .forms import UserProfileForm, CustomerProfileForm

@login_required
def edit_profile(request):
    """Allow both customers and staff to edit name, email, phone, picture."""
    user = request.user
    profile = request.user.profile

    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, instance=user)
        profile_form = CustomerProfileForm(request.POST, request.FILES, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated.')
            # Redirect based on role
            if user.is_staff:
                return redirect('staff_profile')
            else:
                return redirect('user_dashboard')
    else:
        user_form = UserProfileForm(instance=user)
        profile_form = CustomerProfileForm(instance=profile)

    return render(request, 'booking/edit_profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })

@login_required
def staff_profile(request):
    """Staff’s own dashboard – shows profile, work status, rank."""
    if not request.user.is_staff:
        return redirect('user_dashboard')
    profile = request.user.profile
    return render(request, 'booking/staff_dashboard.html', {
        'profile': profile,
    })

# ---------- Submit Review ----------
@login_required
def submit_review(request):
    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '')
        if rating and 1 <= int(rating) <= 5:
            Review.objects.create(
                customer=request.user,
                rating=int(rating),
                comment=comment
            )
        return redirect('user_dashboard')
    return redirect('user_dashboard')

# ---------- Admin Analytics ----------
@staff_member_required
def admin_analytics(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    today = timezone.now().date()
    total_bookings = Appointment.objects.count()
    this_week = Appointment.objects.filter(date__gte=today - timedelta(days=7)).count()
    today_bookings = Appointment.objects.filter(date=today).count()

    all_appts = Appointment.objects.all()
    revenue_estimate = 0
    for appt in all_appts:
        try:
            revenue_estimate += float(appt.service.price.replace(',', ''))
        except (ValueError, AttributeError):
            pass
    revenue_estimate = int(revenue_estimate)

    from django.db.models import Count
    services = Service.objects.annotate(num=Count('appointment')).order_by('-num')
    max_count = max([s.num for s in services]) if services else 1
    popular_services = []
    for s in services[:5]:
        s.percentage = (s.num / max_count * 100) if max_count > 0 else 0
        popular_services.append(s)

    # Select related staff to avoid extra queries
    recent_appointments = Appointment.objects.select_related('staff', 'customer', 'service').order_by('-date', '-time')[:10]

    return render(request, 'booking/admin_analytics.html', {
        'total_bookings': total_bookings,
        'this_week': this_week,
        'today_bookings': today_bookings,
        'revenue_estimate': revenue_estimate,
        'popular_services': popular_services,
        'recent_appointments': recent_appointments,
    })

# ---------- Manage Staff ----------
from django.contrib.auth.hashers import make_password
from django.contrib import messages

from django.contrib import messages
from django.contrib.auth.models import User

@staff_member_required
def manage_staff(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    form_error = None

    if request.method == 'POST':
        action = request.POST.get('action')

        # ---- CREATE NEW STAFF ----
        if action == 'create':
            username = request.POST.get('username')
            email = request.POST.get('email')
            password = request.POST.get('password')
            if User.objects.filter(username=username).exists():
                form_error = "Username already taken."
            elif User.objects.filter(email=email).exists():
                form_error = "Email already registered."
            else:
                new_user = User.objects.create_user(
                    username=username, email=email, password=password,
                    is_staff=True
                )
                messages.success(request, f"Staff '{username}' created.")
                return redirect('manage_staff')

        # ---- UPDATE RANK ----
        elif action == 'update_rank':
            user_id = request.POST.get('user_id')
            new_rank = request.POST.get('rank')
            try:
                user = User.objects.get(id=user_id)
                if user == request.user:
                    messages.error(request, "You cannot change your own rank.")
                else:
                    profile = user.profile
                    profile.staff_rank = int(new_rank) if new_rank else None
                    profile.save()
                    messages.success(request, f"Rank updated for {user.username}.")
            except (User.DoesNotExist, ValueError):
                pass
            return redirect('manage_staff')

        # ---- TOGGLE ACTIVE STATUS ----
        elif action == 'toggle_active':
            user_id = request.POST.get('user_id')
            try:
                user = User.objects.get(id=user_id)
                if user == request.user:
                    messages.error(request, "You cannot change your own status.")
                else:
                    user.is_active = not user.is_active
                    user.save()
                    state = "active" if user.is_active else "inactive"
                    messages.success(request, f"{user.username} is now {state}.")
            except User.DoesNotExist:
                pass
            return redirect('manage_staff')

    # Only show staff users
    staff_members = User.objects.filter(is_staff=True).order_by('-is_staff', 'username')
    return render(request, 'booking/manage_staff.html', {
        'staff_members': staff_members,
        'form_error': form_error,
    })
    

@login_required
def cancel_appointment(request, appointment_id):
    appointment = get_object_or_404(Appointment, id=appointment_id)
    # Only the customer who owns the appointment can cancel
    if appointment.customer != request.user:
        messages.error(request, "You can only cancel your own appointments.")
        return redirect('user_dashboard')
    if appointment.status in ['approved', 'pending']:
        appointment.status = 'cancelled'
        appointment.save()
        messages.success(request, "Appointment cancelled.")
    else:
        messages.warning(request, "This appointment cannot be cancelled.")
    return redirect('user_dashboard')


# ---------- Manage Services ----------
@staff_member_required
def manage_services(request):
    if not request.user.is_superuser:
        return redirect('dashboard')
    services = Service.objects.all()
    return render(request, 'booking/manage_services.html', {'services': services})


@login_required
def create_support_ticket(request):
    if request.method == 'POST':
        form = SupportTicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.customer = request.user
            ticket.save()
            messages.success(request, 'Your message has been sent. We will get back to you shortly.')
            return redirect('user_dashboard')
    else:
        form = SupportTicketForm()
    return render(request, 'booking/contact_support.html', {'form': form})

@staff_member_required
def support_tickets(request):
    tickets = SupportTicket.objects.all().order_by('-created_at')
    return render(request, 'booking/support_tickets.html', {'tickets': tickets})

@staff_member_required
def resolve_ticket(request, ticket_id):
    ticket = get_object_or_404(SupportTicket, id=ticket_id)
    ticket.is_resolved = True
    ticket.resolved_by = request.user
    ticket.save()
    messages.success(request, f'Ticket #{ticket.id} marked as resolved.')
    return redirect('support_tickets')