from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from auth.decorators import admin_permission_required


@login_required
@admin_permission_required
def payment_list_view(request):
    return render(request, "payment-list.html")
