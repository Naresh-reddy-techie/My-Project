from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from admin_dashboard.models import CompanyInfo

# Create your views here.
@login_required
def homepage(request):
    company_info = CompanyInfo.objects.first()
    return render(request,'homepage.html',{'company_info':company_info})

