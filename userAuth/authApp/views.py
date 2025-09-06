from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.hashers import check_password
from authApp.models import *
from authApp.forms import *
from django.contrib import messages
from django.contrib.auth.decorators import login_required


def registerPage(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        user_type = request.POST.get('user_type')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # Check if passwords match
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('registerPage')

        # Check if username exists
        if CustomUserModel.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('registerPage')

        # Check if email exists
        if CustomUserModel.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect('registerPage')

        # Create user
        user = CustomUserModel.objects.create_user(
            username=username,
            email=email,
            user_type=user_type,
            password=password,
        )
        if user:
            ProfileModel.objects.create(
                user = user,
            )
        messages.success(request, "Account created successfully. Please log in.")
        return redirect('loginPage')

    return render(request, 'registerPage.html')


def loginPage(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('home')  
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'loginPage.html')


def logoutPage(request):
    logout(request)
    return redirect('loginPage')
@login_required
def home(request):
    return render(request,'home.html')



@login_required
def changePassword(request):
    if request.method == 'POST':
        current_password = request.POST.get('current_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        user = request.user

        if not user.check_password(current_password):
            messages.error(request, "Current password is incorrect.")
            return render(request, 'changePasswordPage.html')

        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return render(request, 'changePasswordPage.html')

        user.set_password(new_password)
        user.save()

        update_session_auth_hash(request, user)

        messages.success(request, "Password changed successfully.")
        return redirect('profile') 

    return render(request, 'changePasswordPage.html')


def profile(request):
    return render(request,'profile.html')

def updateProfile(request):
    profile = request.user.profile 

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile') 
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'updateProfile.html', {'form': form})