from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("signin/", views.SignInView.as_view(), name="signin"),
    path("signup/", views.SignUpView.as_view(), name="signup"),
    path("logout/", views.logout_view, name="logout"),
    path("calculator/", views.CalculatorView.as_view(), name="calculator"),
    path("compare/", views.CompareView.as_view(), name="compare"),
    path("request-demo/", views.RequestDemoView.as_view(), name="request"),
    path("order-summary/", views.OrderSummaryView.as_view(), name="order_summary"),
    path("checkout/", views.checkout_view, name="checkout"),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
    path("pricing/", views.PricingView.as_view(), name="pricing"),
    # Old admin.html has been merged into admit.html — keep the old URL working via redirect.
    path("admin-panel/", RedirectView.as_view(pattern_name="admit_dashboard", permanent=True)),
    path("admin-panel/search/", RedirectView.as_view(pattern_name="admit_search", permanent=True)),

    # --- Admit dashboard (admit.html) ---
    path("admit/", views.AdmitDashboardView.as_view(), name="admit_dashboard"),
    path("admit/stats/", views.admit_dashboard_stats_api, name="admit_dashboard_stats"),
    path("admit/search/", views.admit_search_api, name="admit_search"),
    path("admit/charts/", views.admit_chart_data_api, name="admit_charts"),
    path("admit/api/<str:module>/", views.module_list_api, name="module_list"),
    path("admit/api/<str:module>/create/", views.module_save_api, name="module_create"),
    path("admit/api/<str:module>/<int:pk>/update/", views.module_save_api, name="module_update"),
    path("admit/api/<str:module>/<int:pk>/delete/", views.module_delete_api, name="module_delete"),
    path("admit/api/<str:module>/export/", views.module_export_csv, name="module_export"),
]
