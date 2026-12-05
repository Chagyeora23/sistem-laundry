from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import OrderForm
from .models import Customer, Order


def _create_order(form, source):
    data = form.cleaned_data
    customer, _ = Customer.objects.get_or_create(
        phone=data["phone"].strip(),
        defaults={"name": data["customer_name"], "address": data.get("address", "")},
    )
    customer.name = data["customer_name"]
    if data.get("address"):
        customer.address = data["address"]
    customer.save()

    with transaction.atomic():
        order = Order.objects.create(
            customer=customer,
            service=data["service"],
            source=source,
            weight_kg=data["weight_kg"],
            promo=data.get("promo_code"),
            payment_method=data["payment_method"],
        )
        if order.promo:
            order.promo.used_count += 1
            order.promo.save(update_fields=["used_count"])
    return order


def home(request):
    """Halaman pemesanan online (pelanggan, tanpa login)."""
    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = _create_order(form, Order.Source.ONLINE)
            return redirect("order_detail_public", code=order.code)
    else:
        form = OrderForm(initial={"payment_method": Order.PaymentMethod.QRIS})
    return render(request, "core/home.html", {"form": form, "qris_url": settings.QRIS_IMAGE_URL})


def member_register(request):
    """Pelanggan mendaftar sebagai member (tanpa login)."""
    from .forms import MemberRegisterForm

    if request.method == "POST":
        form = MemberRegisterForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data["phone"].strip()
            customer, created = Customer.objects.get_or_create(
                phone=phone,
                defaults={"name": form.cleaned_data["name"]},
            )
            customer.name = form.cleaned_data["name"]
            if form.cleaned_data.get("address"):
                customer.address = form.cleaned_data["address"]
            if not customer.is_member:
                customer.is_member = True
                customer.member_since = timezone.now()
            customer.save()
            if created or customer.member_since:
                messages.success(request, "Pendaftaran member berhasil. Gunakan No. HP ini saat memesan.")
            return redirect("member_register")
    else:
        form = MemberRegisterForm()
    return render(request, "core/member_register.html", {"form": form})


def order_detail_public(request, code):
    """Pelanggan melacak status cucian dengan kode pesanan."""
    order = get_object_or_404(Order, code=code)
    return render(request, "core/order_detail.html", {
        "order": order, "public": True, "qris_url": settings.QRIS_IMAGE_URL,
    })


@login_required
def dashboard(request):
    status = request.GET.get("status", "")
    orders = Order.objects.select_related("customer", "service")
    if status:
        orders = orders.filter(status=status)
    today = timezone.localdate()
    today_income = (
        Order.objects.filter(payment_status=Order.PaymentStatus.PAID, paid_at__date=today)
        .aggregate(s=Sum("total"))["s"] or 0
    )
    return render(request, "core/dashboard.html", {
        "orders": orders[:100],
        "statuses": Order.Status.choices,
        "current_status": status,
        "today_income": today_income,
        "pending_count": Order.objects.exclude(status=Order.Status.PICKED_UP).count(),
    })


@login_required
def offline_order(request):
    """Pemilik mencatat pesanan dari toko."""
    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = _create_order(form, Order.Source.OFFLINE)
            messages.success(request, f"Pesanan {order.code} dicatat. Total Rp {order.total}.")
            return redirect("order_detail", code=order.code)
    else:
        form = OrderForm()
    return render(request, "core/home.html", {"form": form, "is_owner": True})


@login_required
def order_detail(request, code):
    order = get_object_or_404(Order, code=code)
    return render(request, "core/order_detail.html", {
        "order": order, "statuses": Order.Status.choices,
    })


@login_required
def update_status(request, code):
    order = get_object_or_404(Order, code=code)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in dict(Order.Status.choices):
            order.status = new_status
            order.save(update_fields=["status"])
            messages.success(request, "Status diperbarui.")
    return redirect("order_detail", code=code)


@login_required
def confirm_payment(request, code):
    """Pemilik mengonfirmasi pembayaran (tunai atau QRIS setelah cek mutasi)."""
    order = get_object_or_404(Order, code=code)
    if request.method == "POST" and order.payment_status != Order.PaymentStatus.PAID:
        order.mark_paid()
        messages.success(request, "Pembayaran dikonfirmasi lunas.")
    return redirect("order_detail", code=code)


@login_required
def report(request):
    paid = Order.objects.filter(payment_status=Order.PaymentStatus.PAID)
    today = timezone.localdate()
    month_qs = paid.filter(paid_at__year=today.year, paid_at__month=today.month)
    data = {
        "today_total": paid.filter(paid_at__date=today).aggregate(s=Sum("total"))["s"] or 0,
        "month_total": month_qs.aggregate(s=Sum("total"))["s"] or 0,
        "month_orders": Order.objects.filter(created_at__year=today.year, created_at__month=today.month).count(),
        "online_count": Order.objects.filter(source=Order.Source.ONLINE).count(),
        "offline_count": Order.objects.filter(source=Order.Source.OFFLINE).count(),
        "qris_total": month_qs.filter(payment_method=Order.PaymentMethod.QRIS).aggregate(s=Sum("total"))["s"] or 0,
        "cash_total": month_qs.filter(payment_method=Order.PaymentMethod.CASH).aggregate(s=Sum("total"))["s"] or 0,
        "month_label": today.strftime("%B %Y"),
    }
    return render(request, "core/report.html", data)
