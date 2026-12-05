import uuid
from decimal import Decimal

from django.db import models
from django.utils import timezone


class Service(models.Model):
    """Jenis layanan, mis. Cuci Kering, Cuci Setrika, Express."""
    name = models.CharField(max_length=100)
    price_per_kg = models.DecimalField(max_digits=12, decimal_places=2)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} (Rp {self.price_per_kg}/kg)"


class Customer(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, unique=True)
    address = models.TextField(blank=True)
    is_member = models.BooleanField(default=False)
    member_since = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        label = " (member)" if self.is_member else ""
        return f"{self.name} - {self.phone}{label}"


class Promo(models.Model):
    """Kode promo: potongan persen, masa berlaku, dan kuota pemakaian."""
    code = models.CharField(max_length=30, unique=True)
    discount_percent = models.PositiveIntegerField(help_text="0-100")
    valid_until = models.DateField()
    quota = models.PositiveIntegerField(default=100)
    used_count = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    member_only = models.BooleanField(default=False, help_text="Hanya untuk member terdaftar")

    def __str__(self):
        return f"{self.code} (-{self.discount_percent}%)"

    def is_usable(self):
        today = timezone.localdate()
        return (
            self.is_active
            and self.valid_until >= today
            and self.used_count < self.quota
        )


class Order(models.Model):
    class Source(models.TextChoices):
        ONLINE = "online", "Online"
        OFFLINE = "offline", "Offline (Toko)"

    class Status(models.TextChoices):
        RECEIVED = "received", "Diterima"
        WASHING = "washing", "Dicuci"
        DRYING = "drying", "Dikeringkan"
        IRONING = "ironing", "Disetrika"
        DONE = "done", "Selesai"
        PICKED_UP = "picked_up", "Sudah Diambil"

    class PaymentMethod(models.TextChoices):
        CASH = "cash", "Tunai"
        QRIS = "qris", "QRIS"

    class PaymentStatus(models.TextChoices):
        UNPAID = "unpaid", "Belum Lunas"
        PAID = "paid", "Lunas"

    code = models.CharField(max_length=20, unique=True, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="orders")
    service = models.ForeignKey(Service, on_delete=models.PROTECT)
    source = models.CharField(max_length=10, choices=Source.choices, default=Source.ONLINE)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RECEIVED)
    weight_kg = models.DecimalField(max_digits=6, decimal_places=2)
    promo = models.ForeignKey(Promo, on_delete=models.SET_NULL, null=True, blank=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=10, choices=PaymentMethod.choices, default=PaymentMethod.CASH)
    payment_status = models.CharField(max_length=10, choices=PaymentStatus.choices, default=PaymentStatus.UNPAID)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.code

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = f"LDR{timezone.now():%y%m%d}-{uuid.uuid4().hex[:4].upper()}"
        self.subtotal = (Decimal(self.weight_kg) * self.service.price_per_kg).quantize(Decimal("0.01"))
        self.discount = Decimal("0")
        if self.promo and self.promo.is_usable():
            self.discount = (self.subtotal * self.promo.discount_percent / 100).quantize(Decimal("0.01"))
        self.total = self.subtotal - self.discount
        super().save(*args, **kwargs)

    def mark_paid(self):
        self.payment_status = self.PaymentStatus.PAID
        self.paid_at = timezone.now()
        self.save(update_fields=["payment_status", "paid_at"])
