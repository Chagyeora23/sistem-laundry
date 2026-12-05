from django import forms

from .models import Customer, Order, Promo, Service


class MemberRegisterForm(forms.Form):
    name = forms.CharField(label="Nama lengkap", max_length=100)
    phone = forms.CharField(label="No. HP (untuk login member)", max_length=20)
    address = forms.CharField(label="Alamat", required=False, widget=forms.Textarea(attrs={"rows": 2}))


class OrderForm(forms.Form):
    customer_name = forms.CharField(label="Nama", max_length=100)
    phone = forms.CharField(label="No. HP", max_length=20)
    address = forms.CharField(label="Alamat", required=False, widget=forms.Textarea(attrs={"rows": 2}))
    service = forms.ModelChoiceField(label="Layanan", queryset=Service.objects.filter(is_active=True))
    weight_kg = forms.DecimalField(label="Berat (kg)", min_value=0.1, max_digits=6, decimal_places=2)
    promo_code = forms.CharField(label="Kode Promo", required=False, max_length=30)
    payment_method = forms.ChoiceField(label="Pembayaran", choices=Order.PaymentMethod.choices)

    def clean_promo_code(self):
        code = self.cleaned_data.get("promo_code", "").strip().upper()
        if not code:
            return None
        try:
            promo = Promo.objects.get(code=code)
        except Promo.DoesNotExist:
            raise forms.ValidationError("Kode promo tidak ditemukan.")
        if not promo.is_usable():
            raise forms.ValidationError("Kode promo sudah tidak berlaku atau kuota habis.")
        return promo

    def clean(self):
        cleaned = super().clean()
        promo = cleaned.get("promo_code")
        phone = (cleaned.get("phone") or "").strip()
        if promo and promo.member_only:
            is_member = Customer.objects.filter(phone=phone, is_member=True).exists()
            if not is_member:
                self.add_error("promo_code", "Promo ini khusus member. Daftar member terlebih dahulu.")
        return cleaned
