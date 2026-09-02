from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


# ---------------------------------------------------------------------------
# 1. USERS  (table: users)
# ---------------------------------------------------------------------------
class UserManager(BaseUserManager):
    """Manager for the custom User model. Handles password hashing via
    Django's configured PASSWORD_HASHERS (bcrypt first — see settings.py)."""

    def create_user(self, email, full_name, phone_number, password=None):
        if not email:
            raise ValueError("Users must have an email address.")
        if not password:
            raise ValueError("Users must have a password.")

        email = self.normalize_email(email).lower()
        user = self.model(email=email, full_name=full_name, phone_number=phone_number)
        user.set_password(password)  # hashed automatically (bcrypt), never stored in plain text
        user.save(using=self._db)
        return user

    def create_superuser(self, email, full_name, phone_number, password=None):
        user = self.create_user(email, full_name, phone_number, password)
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name", "phone_number"]

    class Meta:
        db_table = "users"

    def __str__(self):
        return f"{self.full_name} <{self.email}>"


# ---------------------------------------------------------------------------
# 2. BILLING INFORMATION  (table: billing_information)
# ---------------------------------------------------------------------------
class BillingInformation(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="billing_records",
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    work_email = models.EmailField()
    company_name = models.CharField(max_length=150)
    country = models.CharField(max_length=100)
    gst_tax_number = models.CharField(max_length=50, blank=True)
    billing_address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "billing_information"

    def __str__(self):
        return f"{self.first_name} {self.last_name} — {self.company_name}"


# ---------------------------------------------------------------------------
# 3. ORDERS  (table: orders)
# ---------------------------------------------------------------------------
class Order(models.Model):
    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_FAILED = "failed"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_PAID, "Paid"),
        (STATUS_FAILED, "Failed"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    billing_information = models.ForeignKey(
        BillingInformation,
        on_delete=models.SET_NULL,
        null=True,
        related_name="orders",
    )
    plan_name = models.CharField(max_length=100)
    billing_cycle = models.CharField(max_length=20)  # e.g. "monthly" / "annually"
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=10, default="INR")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "orders"

    def __str__(self):
        return f"Order #{self.pk} — {self.plan_name} ({self.status})"


# ---------------------------------------------------------------------------
# 4. PAYMENTS  (table: payments)
#    Only NON-sensitive data is ever stored here. Raw card numbers and CVVs
#    are never written to the database — they only pass through the
#    payment-gateway stub in pages/payment_gateway.py.
# ---------------------------------------------------------------------------
class Payment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="payments")
    payment_id = models.CharField(max_length=100, unique=True)
    transaction_id = models.CharField(max_length=100, unique=True)
    payment_status = models.CharField(max_length=20)
    payment_method = models.CharField(max_length=20)  # card / upi / bank
    card_last4 = models.CharField(max_length=4, blank=True, null=True)
    payment_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "payments"

    def __str__(self):
        return f"Payment {self.payment_id} — {self.payment_status}"


# ---------------------------------------------------------------------------
# 5. DEMO REQUESTS  (table: demo_requests)  — from request.html
# ---------------------------------------------------------------------------
class DemoRequest(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="demo_requests",
    )
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone_code = models.CharField(max_length=6, default="+91")
    phone = models.CharField(max_length=20)
    company_name = models.CharField(max_length=150)
    num_users = models.PositiveIntegerField(default=1)
    job_title = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "demo_requests"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} — {self.company_name}"


# ---------------------------------------------------------------------------
# 6. PRICE ESTIMATES  (table: price_estimates)  — from calculator.html
# ---------------------------------------------------------------------------
class PriceEstimate(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="price_estimates",
    )
    plan_type = models.CharField(max_length=20, default="crm")     # crm / bundles
    plan_name = models.CharField(max_length=100)
    billing_cycle = models.CharField(max_length=20, default="yearly")
    num_users = models.PositiveIntegerField(default=1)
    addons = models.JSONField(default=dict, blank=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=10, default="INR")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "price_estimates"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Estimate #{self.pk} — {self.plan_name} ({self.total_amount} {self.currency})"


# ---------------------------------------------------------------------------
# 7. ADMIT RECORDS  (table: admit_records)  — shown on admit.html
# ---------------------------------------------------------------------------
class AdmitRecord(models.Model):
    STATUS_PENDING = "pending"
    STATUS_APPROVED = "approved"
    STATUS_REJECTED = "rejected"
    STATUS_WAITLISTED = "waitlisted"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_APPROVED, "Approved"),
        (STATUS_REJECTED, "Rejected"),
        (STATUS_WAITLISTED, "Waitlisted"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="admit_records",
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    organization = models.CharField(max_length=150, blank=True)
    program = models.CharField(max_length=150, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    admitted_on = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "admit_records"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["email"]),
        ]

    def __str__(self):
        return f"{self.full_name} — {self.status}"


# ---------------------------------------------------------------------------
# 8. ACTIVITY LOGS  (table: activity_logs)
# ---------------------------------------------------------------------------
class ActivityLog(models.Model):
    ACTION_CREATE = "create"
    ACTION_UPDATE = "update"
    ACTION_DELETE = "delete"
    ACTION_LOGIN = "login"
    ACTION_LOGOUT = "logout"
    ACTION_OTHER = "other"
    ACTION_CHOICES = [
        (ACTION_CREATE, "Create"),
        (ACTION_UPDATE, "Update"),
        (ACTION_DELETE, "Delete"),
        (ACTION_LOGIN, "Login"),
        (ACTION_LOGOUT, "Logout"),
        (ACTION_OTHER, "Other"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activity_logs",
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES, default=ACTION_OTHER)
    module = models.CharField(max_length=50)  # e.g. "orders", "admit_records"
    object_id = models.CharField(max_length=50, blank=True)
    description = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "activity_logs"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["module"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.action} on {self.module} by {self.user_id}"

    @staticmethod
    def log(request, action, module, description, object_id=""):
        try:
            ActivityLog.objects.create(
                user=request.user if getattr(request, "user", None) and request.user.is_authenticated else None,
                action=action,
                module=module,
                object_id=str(object_id),
                description=description,
                ip_address=request.META.get("REMOTE_ADDR"),
            )
        except Exception:
            pass  # logging must never break the primary request


# ---------------------------------------------------------------------------
# 9. SETTINGS  (table: settings) — simple key/value app settings
# ---------------------------------------------------------------------------
class Setting(models.Model):
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField(blank=True)
    description = models.CharField(max_length=255, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "settings"

    def __str__(self):
        return self.key

