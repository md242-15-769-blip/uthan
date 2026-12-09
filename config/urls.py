from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from products.views import (
    add_product,
    delete_product,
    edit_product,
    home,
    my_orders,
    my_products,
    place_order,
    product_detail,
    update_order_status,
)
from users.views import dashboard, signup

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("product/<str:pk>/", product_detail, name="product_detail"),
    path("sell/", add_product, name="add_product"),
    path("my-products/", my_products, name="my_products"),
    path("product/<str:pk>/edit/", edit_product, name="edit_product"),
    path("product/<str:pk>/delete/", delete_product, name="delete_product"),
    path("product/<str:pk>/order/", place_order, name="place_order"),
    path("my-orders/", my_orders, name="my_orders"),
    path("order/<str:pk>/status/", update_order_status, name="update_order_status"),
    path("signup/", signup, name="signup"),
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("dashboard/", dashboard, name="dashboard"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)



from django.contrib import admin
from django.urls import path
from users import views as user_views  # তোমার ফাইলে যেভাবে ইম্পোর্ট করা আছে সেটিই রাখবে

urlpatterns = [
    path("admin/", admin.site.urls),
    # ... তোমার বাকি URL গুলো যেমন আছে তেমনই থাকবে
    path("signup/", user_views.signup_view, name="signup"),
    path("login/", user_views.login_view, name="login"),
    path("verify-otp/", user_views.verify_otp_view, name="verify_otp"),
]