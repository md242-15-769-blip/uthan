import time
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import redirect, render
from products.models import Order, Product
from .notifications import generate_otp, send_email_otp, send_phone_otp

User = get_user_model()
OTP_EXPIRY_SECONDS = 300  # 5 minutes


@login_required(login_url="/login/")
def dashboard(request):
    my_products = Product.objects.filter(seller=request.user)
    received_orders = Order.objects.filter(product__seller=request.user)
    delivered_orders = received_orders.filter(status="DELIVERED")

    total_revenue = delivered_orders.aggregate(total=Sum("total_price"))["total"] or 0
    pending_count = received_orders.filter(status="PENDING").count()

    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip() or None
        district = request.POST.get("district", request.user.district).strip()

        if email and User.objects.filter(email=email).exclude(pk=request.user.pk).exists():
            messages.error(request, "এই ইমেইলটি অন্য অ্যাকাউন্টে ব্যবহৃত হচ্ছে।")
            return redirect("dashboard")

        if phone and User.objects.filter(phone=phone).exclude(pk=request.user.pk).exists():
            messages.error(request, "এই ফোন নম্বরটি অন্য অ্যাকাউন্টে ব্যবহৃত হচ্ছে।")
            return redirect("dashboard")

        request.user.email = email
        request.user.phone = phone
        request.user.district = district
        request.user.save()
        messages.success(request, "প্রোফাইল তথ্য সফলভাবে আপডেট হয়েছে!")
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


def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip() or None
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return render(request, "signup.html")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return render(request, "signup.html")

        if phone and User.objects.filter(phone=phone).exists():
            messages.error(request, "This phone number is already registered.")
            return render(request, "signup.html")

        if email and User.objects.filter(email=email).exists():
            messages.error(request, "This email is already registered.")
            return render(request, "signup.html")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
            phone=phone,
            is_active=False,
        )

        otp = generate_otp()
        request.session["otp_code"] = otp
        request.session["otp_user_id"] = str(user.pk)
        request.session["otp_purpose"] = "Account Verification"
        request.session["otp_created_at"] = time.time()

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
            request.session["otp_created_at"] = time.time()

            user_phone = getattr(user, "phone", None)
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
    target = request.session.get("otp_target", "your Email or Phone")
    purpose = request.session.get("otp_purpose", "Verification")

    if request.method == "POST":
        entered_otp = request.POST.get("otp", "").strip()
        saved_otp = request.session.get("otp_code")
        user_id = request.session.get("otp_user_id")
        created_at = request.session.get("otp_created_at", 0)

        if time.time() - created_at > OTP_EXPIRY_SECONDS:
            for key in ["otp_code", "otp_user_id", "otp_target", "otp_purpose", "otp_created_at"]:
                request.session.pop(key, None)
            messages.error(request, "OTP expired (5 minutes limit). Please try again.")
            return redirect("login")

        if entered_otp and entered_otp == saved_otp and user_id:
            try:
                user = User.objects.get(pk=user_id)
            except User.DoesNotExist:
                messages.error(request, "Account not found. Please sign up again.")
                return redirect("signup")

            user.is_active = True
            user.save()
            login(request, user)

            for key in ["otp_code", "otp_user_id", "otp_target", "otp_purpose", "otp_created_at"]:
                request.session.pop(key, None)

            messages.success(request, "Verified & logged in successfully!")
            return redirect("/")
        else:
            messages.error(request, "Invalid verification code. Please try again.")

    return render(request, "verify_otp.html", {"target": target, "purpose": purpose})