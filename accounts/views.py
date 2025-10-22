from django.shortcuts import render,redirect
from django.contrib.auth.models import auth
from .forms import CreateUserForm,LoginForm
from django.contrib.auth import authenticate,logout
from django.contrib.auth.decorators import login_required 
from django.contrib import messages  


def home(request):
    return render(request, 'homepage.html')


def user_signup(request):
    if request.method == 'POST':
        form = CreateUserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,"Account created Succesfully Please Log in to your Account")
            return redirect('user_signin')
      
    else:
        form = CreateUserForm()
    context = {'signupform':form}
    return render(request,'accounts/signup.html',context)

from django.contrib import messages
from django.contrib.auth import authenticate, login
from .forms import LoginForm

def user_signin(request):
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = request.POST.get('username')
            password = request.POST.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)

                if user.is_superuser:
                    return redirect('dashboard')
                else:
                    return redirect('public_dashboard')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, 'accounts/signin.html', {'form': form})



def user_logout(request):
    logout(request)
    return redirect('home')