from django.urls import path
from . import views
from .admin_views import (
    agent_list_report_view, agent_account_statement_view, supplier_report_view,supplier_account_statement_view,
    daily_sale_report_view, sale_report_view,refund_report_view, transactional_report_view, visa_report_view,
    group_sale_report_view
)

urlpatterns = [
    path('register/', views.register_user, name='register_user'),

    # ✅ Reports
    path('admin/agent-list-report/', agent_list_report_view, name='agent-list-report'),
    path('admin/agent-account-statement/', agent_account_statement_view, name='agent-account-statement'),
    path('admin/supplier-report/', supplier_report_view, name='supplier-report'),
    path('admin/supplier-account-statement/', supplier_account_statement_view, name='supplier-account-statement'),
    path('admin/daily-sale-report/', daily_sale_report_view, name='daily-sale-report'),
    path('admin/sale-report/', sale_report_view, name='sale-report'),
    path('admin/refund-report/', refund_report_view, name='refund-report'),
    path('admin/transactional-report/', transactional_report_view, name='transactional-report'),
    path('admin/visa-report/',(visa_report_view), name='visa-report'),
    path('admin/group-sale-report/', group_sale_report_view, name='group-sale-report'),
]
