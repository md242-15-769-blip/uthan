from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from users import views as user_views
from products import views as product_views
from products.models import Product


def safe_home_view(request):
    if hasattr(product_views, "home"):
        return product_views.home(request)
    if hasattr(product_views, "home_view"):
        return product_views.home_view(request)
    query = request.GET.get("q", "").strip()
    products = Product.objects.all()
    if query:
        products = products.filter(name__icontains=query)
    return render(request, "home.html", {"products": products})


@login_required(login_url="/login/")
def safe_dashboard_view(request):
    if hasattr(user_views, "dashboard"):
        return user_views.dashboard(request)
    if hasattr(user_views, "dashboard_view"):
        return user_views.dashboard_view(request)
    return render(request, "dashboard.html")


urlpatterns = [
    path("admin/", admin.site.urls),

    # Homepage
    path("", safe_home_view, name="home"),

    # Authentication & OTP
    path("signup/", user_views.signup_view, name="signup"),
    path("login/", user_views.login_view, name="login"),
    path("verify-otp/", user_views.verify_otp_view, name="verify_otp"),
    path("logout/", auth_views.LogoutView.as_view(next_page="/"), name="logout"),
    path("dashboard/", safe_dashboard_view, name="dashboard"),

    # Products & Orders
    path("products/add/", product_views.add_product, name="add_product"),
    path("products/my/", product_views.my_products, name="my_products"),
    path("orders/my/", product_views.my_orders, name="my_orders"),
    path("products/<str:pk>/", product_views.product_detail, name="product_detail"),
    path("products/<str:pk>/order/", product_views.place_order, name="place_order"),
]