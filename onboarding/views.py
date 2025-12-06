from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from .forms import StepOneSignupForm, OnboardingForm, UserUpdateForm, ProfileUpdateForm 
from .models import UserProfile
import datetime

# --- VIEW 1: REGISTRATION (STEP 1) ---
def register_step1(request):
    if request.method == 'POST':
        form = StepOneSignupForm(request.POST)
        if form.is_valid():
            # 1. Create the user but DO NOT save to DB yet
            user = form.save(commit=False)
            user.is_active = False # Deactivate until they verify email
            user.username = form.cleaned_data['email'] # Use email as username
            user.set_password(form.cleaned_data['password'])
            user.save()

            # 2. Generate Verification Link
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            # Build the link (e.g., http://localhost:8000/verify/MQ/adz-...)
            verification_link = request.build_absolute_uri(
                reverse('verify_email', args=[uid, token])
            )
            
            # 3. Send Email (This will print to your terminal because of settings.py)
            send_mail(
                subject='Verify your account',
                message=f'Click this link to complete your registration: {verification_link}',
                from_email='noreply@myapp.com',
                recipient_list=[user.email],
                fail_silently=False,
            )
            
            # 4. Show "Check your email" page
            return render(request, 'registration/check_email.html')
    else:
        form = StepOneSignupForm()
    
    return render(request, 'registration/step1.html', {'form': form})


# --- VIEW 2: EMAIL VERIFICATION ---
def verify_email(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        # Verification Success!
        user.is_active = True
        user.save()
        
        # Log the user in automatically
        login(request, user)
        
        # Redirect to Step 2 (The Wizard)
        return redirect('onboarding_step2')
    else:
        return render(request, 'registration/invalid_link.html')


# --- VIEW 3: ONBOARDING WIZARD (STEPS 2 & 3) ---
@login_required
def onboarding_wizard(request):
    profile = request.user.userprofile
    if request.method == 'POST':
        form = OnboardingForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            # CHANGE: Redirect to the new dashboard instead of 'success.html'
            return redirect('dashboard') 
    else:
        form = OnboardingForm(instance=profile)
    return render(request, 'registration/wizard.html', {'form': form})


#just trials
#Task Database

# --- ADD THIS NEW VIEW ---
@login_required
def dashboard(request):
    # Simulating data from a database
    today = datetime.date.today()
    
    tasks = [
        {
            'title': 'Review Q3 Financial Reports',
            'time': '10:00 AM',
            'status': 'urgent',
            'tag': 'Finance',
            'description': 'Analyze the variance in the marketing budget.'
        },
        {
            'title': 'Team Standup Meeting',
            'time': '11:30 AM',
            'status': 'completed',
            'tag': 'Meeting',
            'description': 'Zoom link in calendar.'
        },
        {
            'title': 'Client Project Handoff',
            'time': '2:00 PM',
            'status': 'pending',
            'tag': 'Development',
            'description': 'Upload final assets to the client server.'
        },
         {
            'title': 'Update Security Protocols',
            'time': '4:30 PM',
            'status': 'pending',
            'tag': 'IT',
            'description': 'Patch server vulnerabilities.'
        },
    ]

    context = {
        'tasks': tasks,
        'today': today,
        'user_name': request.user.first_name,
        'pending_count': 3
    }
    return render(request, 'dashboard.html', context)


# --- NEW VIEW: PROFILE SETTINGS ---
@login_required
def profile_settings(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, instance=request.user.userprofile)
        
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            return redirect('profile') # Redirect to same page to show updated data
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.userprofile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'profile.html', context)

# --- NEW VIEW: TEAM / COLLEAGUES ---
@login_required
def team_view(request):
    # Logic: Find real users with the same profession
    my_profession = request.user.userprofile.profession
    
    # Exclude the current user from the list
    colleagues = UserProfile.objects.filter(profession__icontains=my_profession).exclude(user=request.user)
    
    # DEMO DATA: If you are the only user in the DB, we fake some colleagues 
    # so the design looks good for you to test.
    if not colleagues.exists():
        fake_colleagues = [
            {'user': {'first_name': 'Sarah', 'last_name': 'Jenkins'}, 'profession': my_profession, 'bio': 'Senior Specialist working on the backend migration.'},
            {'user': {'first_name': 'Mike', 'last_name': 'Ross'}, 'profession': my_profession, 'bio': 'Just joined the team last week.'},
            {'user': {'first_name': 'Jessica', 'last_name': 'Pearson'}, 'profession': 'Manager', 'bio': 'Team Lead.'},
        ]
        context = {'colleagues': fake_colleagues, 'is_demo': True}
    else:
        context = {'colleagues': colleagues, 'is_demo': False}

    return render(request, 'team.html', context)

# ---  LOGOUT ---
def logout_view(request):
    logout(request)
    return redirect('register')