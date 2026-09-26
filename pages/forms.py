from django import forms
from django.contrib.auth import get_user_model

from .models import AdmitRecord, BillingInformation, DemoRequest, PriceEstimate, Setting

User = get_user_model()


class SignUpForm(forms.Form):
    full_name = forms.CharField(max_length=150, error_messages={
        "required": "Please enter your full name.",
    })
    email = forms.EmailField(error_messages={
        "required": "Please enter your email.",
        "invalid": "Please enter a valid email.",
    })
    password = forms.CharField(min_length=8, error_messages={
        "required": "Please create a password.",
        "min_length": "Password cannot be less than 8 characters.",
    })
    phone = forms.RegexField(
        regex=r"^[0-9]{10}$",
        error_messages={
            "required": "Please enter your phone number.",
            "invalid": "Please enter a valid 10-digit mobile number.",
        },
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class SignInForm(forms.Form):
    email = forms.EmailField(error_messages={
        "required": "Please enter your email.",
        "invalid": "Please enter a valid email.",
    })
    password = forms.CharField(error_messages={
        "required": "Please enter your password.",
    })


class BillingInformationForm(forms.ModelForm):
    class Meta:
        model = BillingInformation
        fields = [
            "first_name",
            "last_name",
            "work_email",
            "company_name",
            "country",
            "gst_tax_number",
            "billing_address",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != "gst_tax_number":
                field.required = True


class CardPaymentForm(forms.Form):
    """Not a ModelForm on purpose — none of these raw fields are ever saved."""
    card_number = forms.RegexField(regex=r"^[0-9\s]{12,19}$", error_messages={
        "required": "Please enter your card number.",
        "invalid": "Please enter a valid card number.",
    })
    expiry_date = forms.RegexField(regex=r"^(0[1-9]|1[0-2])\s*/\s*[0-9]{2}$", error_messages={
        "required": "Please enter the card expiry date.",
        "invalid": "Please enter expiry as MM/YY.",
    })
    cvv = forms.RegexField(regex=r"^[0-9]{3,4}$", error_messages={
        "required": "Please enter the CVV.",
        "invalid": "Please enter a valid CVV.",
    })
    cardholder_name = forms.CharField(max_length=150, error_messages={
        "required": "Please enter the cardholder name.",
    })


class DemoRequestForm(forms.ModelForm):
    class Meta:
        model = DemoRequest
        fields = [
            "name", "email", "phone_code", "phone", "company_name",
            "num_users", "job_title", "country", "state", "message",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name not in ("phone_code",):
                field.required = True


class PriceEstimateForm(forms.ModelForm):
    class Meta:
        model = PriceEstimate
        fields = [
            "plan_type", "plan_name", "billing_cycle", "num_users",
            "addons", "subtotal", "total_amount", "currency",
        ]


class AdmitRecordForm(forms.ModelForm):
    class Meta:
        model = AdmitRecord
        fields = [
            "full_name", "email", "phone", "organization",
            "program", "status", "admitted_on", "notes",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("full_name", "email"):
            self.fields[name].required = True


class SettingForm(forms.ModelForm):
    class Meta:
        model = Setting
        fields = ["key", "value", "description"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["key"].required = True
