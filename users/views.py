from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import redirect, render
from products.models import Order, Product
from .forms import SignUpForm


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = SignUpForm()
    return render(request, "signup.html", {"form": form})


@login_required
def dashboard(request):
    my_products = Product.objects.filter(seller=request.user)
    received_orders = Order.objects.filter(product__seller=request.user)
    delivered_orders = received_orders.filter(status="DELIVERED")

    total_revenue = delivered_orders.aggregate(total=Sum("total_price"))["total"] or 0
    pending_count = received_orders.filter(status="PENDING").count()

    if request.method == "POST":
        request.user.email = request.POST.get("email", request.user.email)
        request.user.phone = request.POST.get("phone", request.user.phone)
        request.user.save()
        return redirect("dashboard")

    return render(
        request,
        "dashboard.html",
        {
            "total_products": my_products.count(),
            "total_orders": received_orders.count(),
            "pending_count": pending_count,
            "total_revenue": total_revenue,
        },
    )