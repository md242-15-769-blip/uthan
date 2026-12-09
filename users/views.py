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

from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, get_user_model
from django.contrib import messages
from .notifications import generate_otp, send_email_otp, send_phone_otp

User = get_user_model()


def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return render(request, "signup.html")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return render(request, "signup.html")

        # Create inactive user until OTP is verified
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
            is_active=False,
        )
        if hasattr(user, "phone") and phone:
            user.phone = phone
            user.save()

        otp = generate_otp()
        request.session["otp_code"] = otp
        request.session["otp_user_id"] = str(user.pk)
        request.session["otp_purpose"] = "Account Verification"

        if phone:
            ok, msg = send_phone_otp(phone, otp, "Account Verification")
            request.session["otp_target"] = f"+88{phone}"
        else:
            ok, msg = send_email_otp(email, otp, "Account Verification")
            request.session["otp_target"] = email

        messages.info(request, msg)
        return redirect("verify_otp")

    return render(request, "signup.html")


def login_view(request):
    if request.method == "POST":
        username_or_email = request.POST.get("username", "").strip()
        password = request.POST.get("password")

        user = authenticate(request, username=username_or_email, password=password)
        if not user and "@" in username_or_email:
            matched = User.objects.filter(email=username_or_email).first()
            if matched:
                user = authenticate(request, username=matched.username, password=password)

        if user is not None:
            otp = generate_otp()
            request.session["otp_code"] = otp
            request.session["otp_user_id"] = str(user.pk)
            request.session["otp_purpose"] = "Login Verification"

            user_phone = getattr(user, "phone", "")
            if user_phone:
                ok, msg = send_phone_otp(user_phone, otp, "Login Verification")
                request.session["otp_target"] = f"+88{user_phone}"
            else:
                ok, msg = send_email_otp(user.email, otp, "Login Verification")
                request.session["otp_target"] = user.email

            messages.info(request, msg)
            return redirect("verify_otp")
        else:
            messages.error(request, "Invalid credentials. Please try again.")

    return render(request, "login.html")


def verify_otp_view(request):
    target = request.session.get("otp_target", "your Gmail or Phone")
    purpose = request.session.get("otp_purpose", "Verification")

    if request.method == "POST":
        entered_otp = request.POST.get("otp", "").strip()
        saved_otp = request.session.get("otp_code")
        user_id = request.session.get("otp_user_id")

        if entered_otp and entered_otp == saved_otp and user_id:
            user = User.objects.get(pk=user_id)
            user.is_active = True
            user.save()
            login(request, user)

            # Clear session OTP
            for key in ["otp_code", "otp_user_id", "otp_target", "otp_purpose"]:
                request.session.pop(key, None)

            messages.success(request, "Verified & logged in successfully!")
            return redirect("/")
        else:
            messages.error(request, "Invalid verification code. Please try again.")

    return render(request, "verify_otp.html", {"target": target, "purpose": purpose})