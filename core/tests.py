from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import OrderForm
from .models import Customer, Order, Promo, Service


class OrderCalculationTests(TestCase):
    def setUp(self):
        self.service = Service.objects.create(name="Cuci Setrika", price_per_kg=Decimal("7000"))
        self.customer = Customer.objects.create(name="Budi", phone="08123")

    def make_order(self, weight="2.5", promo=None):
        return Order.objects.create(
            customer=self.customer, service=self.service,
            weight_kg=Decimal(weight), promo=promo,
        )

    def test_total_without_promo(self):
        order = self.make_order("2.5")
        self.assertEqual(order.subtotal, Decimal("17500.00"))
        self.assertEqual(order.discount, Decimal("0"))
        self.assertEqual(order.total, Decimal("17500.00"))

    def test_total_with_valid_promo(self):
        promo = Promo.objects.create(
            code="HEMAT10", discount_percent=10,
            valid_until=timezone.localdate() + timedelta(days=7),
        )
        order = self.make_order("2", promo=promo)
        self.assertEqual(order.subtotal, Decimal("14000.00"))
        self.assertEqual(order.discount, Decimal("1400.00"))
        self.assertEqual(order.total, Decimal("12600.00"))

    def test_expired_promo_gives_no_discount(self):
        promo = Promo.objects.create(
            code="LAMA", discount_percent=50,
            valid_until=timezone.localdate() - timedelta(days=1),
        )
        self.assertFalse(promo.is_usable())
        order = self.make_order("2", promo=promo)
        self.assertEqual(order.total, Decimal("14000.00"))

    def test_promo_quota_exhausted(self):
        promo = Promo.objects.create(
            code="HABIS", discount_percent=20, quota=1, used_count=1,
            valid_until=timezone.localdate() + timedelta(days=1),
        )
        self.assertFalse(promo.is_usable())

    def test_mark_paid_sets_status(self):
        order = self.make_order()
        order.mark_paid()
        order.refresh_from_db()
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID)
        self.assertIsNotNone(order.paid_at)

    def test_order_code_generated(self):
        order = self.make_order()
        self.assertTrue(order.code.startswith("LDR"))


class OrderFormTests(TestCase):
    def setUp(self):
        self.service = Service.objects.create(name="Cuci Kering", price_per_kg=Decimal("5000"))

    def data(self, **extra):
        base = {
            "customer_name": "Sari", "phone": "0812", "address": "",
            "service": self.service.pk, "weight_kg": "1.5",
            "payment_method": "cash", "promo_code": "",
        }
        base.update(extra)
        return base

    def test_valid_without_promo(self):
        self.assertTrue(OrderForm(data=self.data()).is_valid())

    def test_unknown_promo_rejected(self):
        form = OrderForm(data=self.data(promo_code="SALAH"))
        self.assertFalse(form.is_valid())
        self.assertIn("promo_code", form.errors)

    def test_promo_code_case_insensitive(self):
        Promo.objects.create(
            code="DISKON", discount_percent=5,
            valid_until=timezone.localdate() + timedelta(days=3),
        )
        form = OrderForm(data=self.data(promo_code="diskon"))
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["promo_code"].code, "DISKON")


class ViewTests(TestCase):
    def setUp(self):
        self.service = Service.objects.create(name="Cuci Kering", price_per_kg=Decimal("5000"))
        self.owner = User.objects.create_user("pemilik", password="rahasia-kuat-123")

    def test_online_order_creates_order_and_redirects(self):
        resp = self.client.post(reverse("home"), {
            "customer_name": "Andi", "phone": "0899", "address": "Jl. Mawar",
            "service": self.service.pk, "weight_kg": "3",
            "payment_method": "qris", "promo_code": "",
        })
        order = Order.objects.get()
        self.assertEqual(order.source, Order.Source.ONLINE)
        self.assertEqual(order.total, Decimal("15000.00"))
        self.assertRedirects(resp, reverse("order_detail_public", args=[order.code]))

    def test_public_tracking_page(self):
        order = Order.objects.create(
            customer=Customer.objects.create(name="A", phone="1"),
            service=self.service, weight_kg=Decimal("1"),
        )
        resp = self.client.get(reverse("order_detail_public", args=[order.code]))
        self.assertEqual(resp.status_code, 200)

    def test_dashboard_requires_login(self):
        resp = self.client.get(reverse("dashboard"))
        self.assertEqual(resp.status_code, 302)

    def test_owner_can_record_offline_order(self):
        self.client.login(username="pemilik", password="rahasia-kuat-123")
        self.client.post(reverse("offline_order"), {
            "customer_name": "Toko", "phone": "0777", "address": "",
            "service": self.service.pk, "weight_kg": "2",
            "payment_method": "cash", "promo_code": "",
        })
        self.assertEqual(Order.objects.get().source, Order.Source.OFFLINE)

    def test_report_loads(self):
        self.client.login(username="pemilik", password="rahasia-kuat-123")
        resp = self.client.get(reverse("report"))
        self.assertEqual(resp.status_code, 200)
