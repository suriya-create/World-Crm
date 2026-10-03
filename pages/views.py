import json
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Q, Sum
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView

import csv
import io

from django.core.paginator import Paginator
from django.http import HttpResponse

from .forms import SignUpForm, SignInForm, DemoRequestForm, AdmitRecordForm, SettingForm
from .models import (
    BillingInformation, Order, Payment, DemoRequest, PriceEstimate,
    AdmitRecord, ActivityLog, Setting,
)
from . import payment_gateway

User = get_user_model()


class HomeView(TemplateView):
    template_name = "pages/home.html"


# ---------------------------------------------------------------------------
# 1. USER AUTHENTICATION
# ---------------------------------------------------------------------------
class SignInView(View):
    template_name = "pages/signin.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        form = SignInForm(request.POST)
        if not form.is_valid():
            for field_errors in form.errors.values():
                for err in field_errors:
                    messages.error(request, err)
            return render(request, self.template_name, {"form": form})

        email = form.cleaned_data["email"].strip().lower()
        password = form.cleaned_data["password"]

        # authenticate() looks the user up by email (USERNAME_FIELD) and
        # verifies the password against the stored bcrypt hash.
        user = authenticate(request, username=email, password=password)
        if user is None:
            messages.error(request, "Invalid email or password.")
            return render(request, self.template_name, {"form": form})

        login(request, user)  # creates/maintains the session
        ActivityLog.log(request, ActivityLog.ACTION_LOGIN, "auth", f"{user.email} signed in.")
        messages.success(request, f"Welcome back, {user.full_name}!")
        next_url = request.GET.get("next") or request.POST.get("next")
        return redirect(next_url or "dashboard")


class SignUpView(View):
    template_name = "pages/signup.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        form = SignUpForm(request.POST)
        if not form.is_valid():
            for field_errors in form.errors.values():
                for err in field_errors:
                    messages.error(request, err)
            return render(request, self.template_name, {"form": form})

        user = User.objects.create_user(
            email=form.cleaned_data["email"],
            full_name=form.cleaned_data["full_name"],
            phone_number=form.cleaned_data["phone"],
            password=form.cleaned_data["password"],  # hashed via bcrypt inside create_user()
        )
        login(request, user)
        ActivityLog.log(request, ActivityLog.ACTION_CREATE, "auth", f"{user.email} created an account.")
        messages.success(request, "Account created successfully. Welcome!")
        return redirect("dashboard")


@login_required
def logout_view(request):
    ActivityLog.log(request, ActivityLog.ACTION_LOGOUT, "auth", f"{request.user.email} signed out.")
    logout(request)
    return render(request, "pages/signed_out.html")


# ---------------------------------------------------------------------------
# Simple pages
# ---------------------------------------------------------------------------
@method_decorator(ensure_csrf_cookie, name="get")
class CalculatorView(TemplateView):
    template_name = "pages/calculator.html"

    @method_decorator(csrf_protect)
    def post(self, request, *args, **kwargs):
        """AJAX endpoint called from calculator.html's `downloadEstimate()`."""
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return JsonResponse({"ok": False, "error": "Malformed request."}, status=400)

        try:
            subtotal = Decimal(str(payload.get("subtotal", "0")))
            total_amount = Decimal(str(payload.get("total_amount", "0")))
        except InvalidOperation:
            return JsonResponse({"ok": False, "error": "Invalid amount."}, status=400)

        estimate = PriceEstimate.objects.create(
            user=request.user if request.user.is_authenticated else None,
            plan_type=payload.get("plan_type", "crm"),
            plan_name=payload.get("plan_name", ""),
            billing_cycle=payload.get("billing_cycle", "yearly"),
            num_users=payload.get("num_users") or 1,
            addons=payload.get("addons") or {},
            subtotal=subtotal,
            total_amount=total_amount,
            currency=payload.get("currency", "INR"),
        )
        return JsonResponse({"ok": True, "id": estimate.id})


class CompareView(TemplateView):
    template_name = "pages/compare.html"


@method_decorator(ensure_csrf_cookie, name="get")
class RequestDemoView(TemplateView):
    template_name = "pages/request.html"

    @method_decorator(csrf_protect)
    def post(self, request, *args, **kwargs):
        """AJAX endpoint called from request.html's `handleSubmit()`."""
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return JsonResponse({"ok": False, "error": "Malformed request."}, status=400)

        data = {
            "name": payload.get("name", "").strip(),
            "email": payload.get("email", "").strip(),
            "phone_code": payload.get("phone_code", "+91").strip() or "+91",
            "phone": payload.get("phone", "").strip(),
            "company_name": payload.get("company", "").strip(),
            "num_users": payload.get("users") or 1,
            "job_title": payload.get("jobtitle", "").strip(),
            "country": payload.get("country", "").strip(),
            "state": payload.get("state", "").strip(),
            "message": payload.get("help", "").strip(),
        }

        form = DemoRequestForm(data)
        if not form.is_valid():
            errors = {field: err_list[0] for field, err_list in form.errors.items()}
            return JsonResponse({"ok": False, "error": "Please check the form fields.", "fields": errors}, status=400)

        demo_request = form.save(commit=False)
        if request.user.is_authenticated:
            demo_request.user = request.user
        demo_request.save()

        return JsonResponse({"ok": True, "id": demo_request.id})


class PricingView(TemplateView):
    template_name = "pages/pricing.html"


@method_decorator(login_required, name="dispatch")
class DashboardView(TemplateView):
    template_name = "pages/dashboard.html"


# ---------------------------------------------------------------------------
# 2. ORDER SUMMARY PAGE — billing information + payment
# ---------------------------------------------------------------------------
class OrderSummaryView(TemplateView):
    template_name = "pages/order_summary.html"


@login_required
@require_POST
@csrf_protect
def checkout_view(request):
    """
    AJAX endpoint called from order_summary.html's `processPay()`.

    1. Validates + saves billing information -> billing_information table,
       linked to request.user.
    2. Creates an Order row (pending -> paid/failed).
    3. Sends the payment details to the (stubbed) payment gateway. The raw
       card number / CVV are used only for this call and are never stored.
    4. Saves only the non-sensitive payment result -> payments table.
    """
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "Malformed request."}, status=400)

    billing = payload.get("billing", {})
    payment = payload.get("payment", {})
    order_info = payload.get("order", {})

    required_billing = ["first_name", "last_name", "work_email", "company_name", "country", "billing_address"]
    missing = [f for f in required_billing if not str(billing.get(f, "")).strip()]
    if missing:
        return JsonResponse(
            {"ok": False, "error": f"Missing required billing fields: {', '.join(missing)}"},
            status=400,
        )

    try:
        total_amount = Decimal(str(order_info.get("total_amount", "0")))
    except (InvalidOperation, TypeError):
        return JsonResponse({"ok": False, "error": "Invalid order amount."}, status=400)

    method = payment.get("method", "card")

    # --- 1. Save billing information (prepared statements via the ORM) ---
    billing_record = BillingInformation.objects.create(
        user=request.user,
        first_name=billing.get("first_name", "").strip(),
        last_name=billing.get("last_name", "").strip(),
        work_email=billing.get("work_email", "").strip(),
        company_name=billing.get("company_name", "").strip(),
        country=billing.get("country", "").strip(),
        gst_tax_number=billing.get("gst_tax_number", "").strip(),
        billing_address=billing.get("billing_address", "").strip(),
    )

    # --- 2. Create the order (pending) ---
    order = Order.objects.create(
        user=request.user,
        billing_information=billing_record,
        plan_name=order_info.get("plan_name", ""),
        billing_cycle=order_info.get("billing_cycle", ""),
        total_amount=total_amount,
        currency=order_info.get("currency", "INR"),
        status=Order.STATUS_PENDING,
    )

    # --- 3. Charge via the payment gateway stub (card number/CVV never saved) ---
    try:
        result = payment_gateway.charge(
            amount=total_amount,
            currency=order.currency,
            method=method,
            card_number=payment.get("card_number"),
            cvv=payment.get("cvv"),
            upi_id=payment.get("upi_id"),
            bank=payment.get("bank"),
        )
    except payment_gateway.PaymentDeclined as exc:
        order.status = Order.STATUS_FAILED
        order.save(update_fields=["status"])
        return JsonResponse({"ok": False, "error": str(exc)}, status=402)

    # --- 4. Save only non-sensitive payment data ---
    Payment.objects.create(
        order=order,
        payment_id=result["payment_id"],
        transaction_id=result["transaction_id"],
        payment_status=result["status"],
        payment_method=method,
        card_last4=result.get("last4"),
    )

    order.status = Order.STATUS_PAID
    order.save(update_fields=["status"])

    return JsonResponse({
        "ok": True,
        "order_id": order.id,
        "payment_id": result["payment_id"],
        "transaction_id": result["transaction_id"],
    })


# ---------------------------------------------------------------------------
# 3. Shared admin/staff permission check (used by the Admit Console below)
# ---------------------------------------------------------------------------
def _is_admin_user(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


# ---------------------------------------------------------------------------
# 4. ADMIT DASHBOARD  (admit.html) — full CRUD console over MySQL
# ---------------------------------------------------------------------------
@method_decorator(user_passes_test(_is_admin_user, login_url="signin"), name="dispatch")
class AdmitDashboardView(TemplateView):
    template_name = "pages/admit.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        paid_orders = Order.objects.filter(status=Order.STATUS_PAID)
        ctx.update({
            "admin_name": self.request.user.full_name,
            "admin_email": self.request.user.email,
            "today": timezone.localdate(),
            "total_users": User.objects.count(),
            "total_orders": Order.objects.count(),
            "total_revenue": paid_orders.aggregate(total=Sum("total_amount"))["total"] or 0,
            "total_requests": DemoRequest.objects.count(),
            "total_estimates": PriceEstimate.objects.count(),
            "total_admits": AdmitRecord.objects.count(),
            "approved_admits": AdmitRecord.objects.filter(status=AdmitRecord.STATUS_APPROVED).count(),
            "recent_activity": ActivityLog.objects.select_related("user").order_by("-created_at")[:20],
        })
        return ctx


@user_passes_test(_is_admin_user, login_url="signin")
def admit_dashboard_stats_api(request):
    """Lightweight JSON snapshot of the dashboard cards + recent activity, used for auto-refresh."""
    paid_orders = Order.objects.filter(status=Order.STATUS_PAID)
    recent = ActivityLog.objects.select_related("user").order_by("-created_at")[:20]
    return JsonResponse({
        "ok": True,
        "total_users": User.objects.count(),
        "total_orders": Order.objects.count(),
        "total_revenue": float(paid_orders.aggregate(total=Sum("total_amount"))["total"] or 0),
        "total_requests": DemoRequest.objects.count(),
        "total_estimates": PriceEstimate.objects.count(),
        "total_admits": AdmitRecord.objects.count(),
        "approved_admits": AdmitRecord.objects.filter(status=AdmitRecord.STATUS_APPROVED).count(),
        "recent_activity": [
            {
                "user": (log.user.full_name if log.user else "System"),
                "action": log.get_action_display(),
                "module": log.module,
                "description": log.description,
                "created_at": log.created_at.strftime("%b %d, %H:%M"),
            }
            for log in recent
        ],
    })


# ----- Generic list+CRUD JSON API, one endpoint per module -----------------
# Each module maps to (Model, ModelForm, list of searchable fields).
_MODULES = {
    "admit": (AdmitRecord, AdmitRecordForm, ["full_name", "email", "organization", "program"]),
    "orders": (Order, None, ["plan_name", "status", "currency"]),
    "requests": (DemoRequest, DemoRequestForm, ["name", "email", "company_name"]),
    "calculator": (PriceEstimate, None, ["plan_name", "plan_type"]),
    "billing": (BillingInformation, None, ["first_name", "last_name", "work_email", "company_name"]),
    "payments": (Payment, None, ["payment_id", "transaction_id", "payment_status", "payment_method"]),
    "settingsdata": (Setting, SettingForm, ["key", "value", "description"]),
}


def _serialize(obj):
    row = {"id": obj.pk}
    for field in obj._meta.fields:
        value = getattr(obj, field.name)
        row[field.name] = str(value) if value is not None else ""
    return row


@user_passes_test(_is_admin_user, login_url="signin")
def module_list_api(request, module):
    """GET list with search + sort + pagination, used by every admit.html table."""
    if module not in _MODULES:
        return JsonResponse({"ok": False, "error": "Unknown module."}, status=404)
    Model, _, search_fields = _MODULES[module]

    qs = Model.objects.all().order_by("-created_at" if hasattr(Model, "created_at") else "-id")

    q = (request.GET.get("q") or "").strip()
    if q and search_fields:
        cond = Q()
        for f in search_fields:
            cond |= Q(**{f"{f}__icontains": q})
        qs = qs.filter(cond)

    status = (request.GET.get("status") or "").strip()
    if status and hasattr(Model, "status"):
        qs = qs.filter(status=status)

    sort = request.GET.get("sort") or ("-created_at" if hasattr(Model, "created_at") else "-id")
    try:
        qs = qs.order_by(sort)
    except Exception:
        pass

    page_number = request.GET.get("page") or 1
    per_page = min(int(request.GET.get("per_page") or 10), 100)
    paginator = Paginator(qs, per_page)
    page = paginator.get_page(page_number)

    return JsonResponse({
        "ok": True,
        "results": [_serialize(o) for o in page.object_list],
        "page": page.number,
        "num_pages": paginator.num_pages,
        "count": paginator.count,
    })


@user_passes_test(_is_admin_user, login_url="signin")
@require_POST
@csrf_protect
def module_save_api(request, module, pk=None):
    """POST create (pk is None) or update (pk given) a record for a module."""
    if module not in _MODULES:
        return JsonResponse({"ok": False, "error": "Unknown module."}, status=404)
    Model, FormClass, _ = _MODULES[module]
    if FormClass is None:
        return JsonResponse({"ok": False, "error": "This module is read-only via this endpoint."}, status=400)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"ok": False, "error": "Malformed request."}, status=400)

    instance = None
    if pk:
        instance = Model.objects.filter(pk=pk).first()
        if instance is None:
            return JsonResponse({"ok": False, "error": "Record not found."}, status=404)

    form = FormClass(payload, instance=instance)
    if not form.is_valid():
        errors = {field: err_list[0] for field, err_list in form.errors.items()}
        return JsonResponse({"ok": False, "error": "Validation failed.", "fields": errors}, status=400)

    obj = form.save()
    ActivityLog.log(
        request,
        ActivityLog.ACTION_UPDATE if pk else ActivityLog.ACTION_CREATE,
        module,
        f"{'Updated' if pk else 'Created'} {module} record #{obj.pk}.",
        object_id=obj.pk,
    )
    return JsonResponse({"ok": True, "record": _serialize(obj)})


@user_passes_test(_is_admin_user, login_url="signin")
@require_POST
@csrf_protect
def module_delete_api(request, module, pk):
    if module not in _MODULES:
        return JsonResponse({"ok": False, "error": "Unknown module."}, status=404)
    Model, _, _ = _MODULES[module]
    obj = Model.objects.filter(pk=pk).first()
    if obj is None:
        return JsonResponse({"ok": False, "error": "Record not found."}, status=404)
    obj.delete()
    ActivityLog.log(request, ActivityLog.ACTION_DELETE, module, f"Deleted {module} record #{pk}.", object_id=pk)
    return JsonResponse({"ok": True})


@user_passes_test(_is_admin_user, login_url="signin")
def module_export_csv(request, module):
    """Server-side CSV export (Excel opens CSV natively; PDF/XLSX are built client-side in admit.html)."""
    if module not in _MODULES:
        return JsonResponse({"ok": False, "error": "Unknown module."}, status=404)
    Model, _, _ = _MODULES[module]
    qs = Model.objects.all().order_by("-id")

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{module}_export.csv"'
    writer = csv.writer(response)

    field_names = [f.name for f in Model._meta.fields]
    writer.writerow(field_names)
    for obj in qs:
        writer.writerow([getattr(obj, f) for f in field_names])

    ActivityLog.log(request, ActivityLog.ACTION_OTHER, module, f"Exported {module} to CSV.")
    return response


@user_passes_test(_is_admin_user, login_url="signin")
def admit_search_api(request):
    """Global search across every module — powers admit.html's top navbar search."""
    q = (request.GET.get("q") or "").strip()
    results = []
    if q:
        for u in User.objects.filter(Q(full_name__icontains=q) | Q(email__icontains=q))[:5]:
            results.append({"type": "User", "id": u.id, "label": u.full_name, "detail": u.email})
        for o in Order.objects.filter(Q(plan_name__icontains=q) | Q(status__icontains=q))[:5]:
            results.append({"type": "Order", "id": o.id, "label": f"Order #{o.id} — {o.plan_name}", "detail": o.status})
        for d in DemoRequest.objects.filter(
            Q(name__icontains=q) | Q(email__icontains=q) | Q(company_name__icontains=q)
        )[:5]:
            results.append({"type": "Request", "id": d.id, "label": d.name, "detail": d.company_name})
        for c in PriceEstimate.objects.filter(Q(plan_name__icontains=q))[:5]:
            results.append({"type": "Calculator", "id": c.id, "label": c.plan_name, "detail": f"{c.total_amount} {c.currency}"})
        for a in AdmitRecord.objects.filter(
            Q(full_name__icontains=q) | Q(email__icontains=q) | Q(organization__icontains=q)
        )[:5]:
            results.append({"type": "Admit", "id": a.id, "label": a.full_name, "detail": a.status})

    return JsonResponse({"ok": True, "results": results})


@user_passes_test(_is_admin_user, login_url="signin")
def admit_chart_data_api(request):
    """Aggregated series for Chart.js widgets on admit.html."""
    from django.db.models.functions import TruncDate

    # last 14 days, oldest first (Django querysets do not support negative slicing)
    orders_by_day = list(
        Order.objects.annotate(day=TruncDate("created_at"))
        .values("day").order_by("-day").annotate(count=Sum("total_amount"))[:14]
    )[::-1]
    admits_by_status = AdmitRecord.objects.values("status").annotate(count=Count("id")).order_by("status")

    return JsonResponse({
        "ok": True,
        "revenue_by_day": [{"day": str(r["day"]), "amount": float(r["count"] or 0)} for r in orders_by_day],
        "admits_by_status": [{"status": r["status"], "count": r["count"]} for r in admits_by_status],
        "modules": {
            "users": User.objects.count(),
            "orders": Order.objects.count(),
            "requests": DemoRequest.objects.count(),
            "calculator": PriceEstimate.objects.count(),
            "admit": AdmitRecord.objects.count(),
        },
    })

