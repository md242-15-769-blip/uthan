from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from users import views as user_views
from products import views as product_views

urlpatterns = [
    path("admin/", admin.site.urls),

    # Homepage
    path("", product_views.home, name="home"),

    # Authentication & OTP
    path("signup/", user_views.signup_view, name="signup"),
    path("login/", user_views.login_view, name="login"),
    path("verify-otp/", user_views.verify_otp_view, name="verify_otp"),
    path("logout/", auth_views.LogoutView.as_view(next_page="/"), name="logout"),
    path("dashboard/", user_views.dashboard, name="dashboard"),

    # Products & Orders
    path("products/add/", product_views.add_product, name="add_product"),
    path("products/my/", product_views.my_products, name="my_products"),
    path("products/<str:pk>/edit/", product_views.edit_product, name="edit_product"),
    path("products/<str:pk>/delete/", product_views.delete_product, name="delete_product"),
    path("products/<str:pk>/", product_views.product_detail, name="product_detail"),
    path("products/<str:pk>/order/", product_views.place_order, name="place_order"),
    path("orders/my/", product_views.my_orders, name="my_orders"),
    path("orders/<str:pk>/status/", product_views.update_order_status, name="update_order_status"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)