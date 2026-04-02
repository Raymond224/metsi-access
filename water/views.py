from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.utils import timezone
from .models import *
from django.contrib.auth.models import User

def home(request):
    sections = Section.objects.all()
    return render(request, 'water/home.html', {'sections': sections})

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        section_id = request.POST.get('section')
        
        if password1 == password2:
            user = User.objects.create_user(username=username, password=password1, email=email)
            section = Section.objects.get(id=section_id)
            Resident.objects.create(user=user, section=section, phone=phone)
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Passwords do not match')
    
    sections = Section.objects.all()
    return render(request, 'water/register.html', {'sections': sections})

@login_required
def dashboard(request):
    resident = request.user.resident
    water_status = WaterStatus.objects.filter(section=resident.section).first()
    
    current_queue = Queue.objects.filter(
        resident=resident, 
        is_served=False
    ).first()
    
    people_ahead = 0
    if current_queue:
        people_ahead = Queue.objects.filter(
            section=resident.section,
            is_served=False,
            joined_at__lt=current_queue.joined_at
        ).count()
    
    return render(request, 'water/dashboard.html', {
        'resident': resident,
        'water_status': water_status,
        'current_queue': current_queue,
        'people_ahead': people_ahead,
    })

@login_required
def join_queue(request):
    resident = request.user.resident
    water_status = WaterStatus.objects.filter(section=resident.section).first()
    
    if not water_status or not water_status.is_available:
        messages.error(request, 'Water is not available in your section right now.')
        return redirect('dashboard')
    
    if Queue.objects.filter(resident=resident, is_served=False).exists():
        messages.warning(request, 'You are already in the queue!')
        return redirect('dashboard')
    
    last_ticket = Queue.objects.filter(section=resident.section).count()
    ticket_number = last_ticket + 1
    
    Queue.objects.create(
        resident=resident,
        section=resident.section,
        ticket_number=ticket_number
    )
    
    Notification.objects.create(
        user=request.user,
        message=f'You joined the queue. Ticket #{ticket_number}'
    )
    
    messages.success(request, f'You joined the queue! Ticket #{ticket_number}')
    return redirect('dashboard')

@login_required
def manage_proxies(request):
    resident = request.user.resident
    
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        Proxy.objects.create(resident=resident, name=name, phone=phone)
        messages.success(request, f'Proxy {name} added successfully!')
        return redirect('manage_proxies')
    
    proxies = Proxy.objects.filter(resident=resident)
    return render(request, 'water/proxies.html', {'proxies': proxies})

@login_required
def delete_proxy(request, proxy_id):
    proxy = get_object_or_404(Proxy, id=proxy_id, resident=request.user.resident)
    proxy.delete()
    messages.success(request, 'Proxy removed.')
    return redirect('manage_proxies')

@login_required
def operator_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('dashboard')
    
    sections = Section.objects.all()
    
    for section in sections:
        WaterStatus.objects.get_or_create(section=section)
    
    if request.method == 'POST':
        section_id = request.POST.get('section_id')
        action = request.POST.get('action')
        section = get_object_or_404(Section, id=section_id)
        water_status = WaterStatus.objects.get(section=section)
        
        if action == 'turn_on':
            water_status.is_available = True
            water_status.save()
            
            residents = Resident.objects.filter(section=section)
            for resident in residents:
                Notification.objects.create(
                    user=resident.user,
                    message=f'Water is now available in {section.name}!'
                )
            messages.success(request, f'Water turned ON for {section.name}')
            
        elif action == 'turn_off':
            water_status.is_available = False
            water_status.save()
            messages.success(request, f'Water turned OFF for {section.name}')
            
        elif action == 'serve_next':
            next_queue = Queue.objects.filter(
                section=section,
                is_served=False
            ).order_by('joined_at').first()
            
            if next_queue:
                next_queue.is_served = True
                next_queue.save()
                
                Notification.objects.create(
                    user=next_queue.resident.user,
                    message=f'Your turn to collect water! Ticket #{next_queue.ticket_number}'
                )
                messages.success(request, f'Served ticket #{next_queue.ticket_number}')
            else:
                messages.info(request, 'No one in queue for this section')
        
        return redirect('operator_dashboard')
    
    queue_data = {}
    for section in sections:
        waiting = Queue.objects.filter(section=section, is_served=False).count()
        served_today = Queue.objects.filter(
            section=section,
            is_served=True,
            joined_at__date=timezone.now().date()
        ).count()
        queue_data[section.id] = {'waiting': waiting, 'served': served_today}
    
    return render(request, 'water/operator.html', {
        'sections': sections,
        'queue_data': queue_data,
    })

@login_required
def notifications(request):
    user_notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    if request.method == 'POST':
        user_notifications.update(is_read=True)
        messages.success(request, 'All notifications marked as read.')
        return redirect('notifications')
    
    return render(request, 'water/notifications.html', {'notifications': user_notifications})