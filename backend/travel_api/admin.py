from django.contrib import admin
from django.contrib.admin import AdminSite
from django.urls import reverse, path
from django.contrib.auth.models import Group
from django.utils.html import format_html
from django.utils.timezone import localtime
from django.http import HttpResponseRedirect
from .models import NewRegistration, PasswordAPI
from django.contrib.auth.admin import UserAdmin
from .admin_views import agent_list_report_view, agent_account_statement_view, supplier_report_view, supplier_account_statement_view, daily_sale_report_view, sale_report_view, refund_report_view, transactional_report_view,visa_report_view,group_sale_report_view

from .models import (
    # 🔒 Authentication & Core
    CustomUser, Destination, Flight, Review, Inquiry,

    # ✈️ Reservations & Bookings
    HotelBooking, UmrahBooking, PNRImport, VisaRequest, TravelInsurance, BookingArchive,

    # 💰 Collections & Requests
    Collection, CallCenterRequest, UmrahRequest, FlightGroup, DatabaseBackup, AdminTask, ChatMessage,

    # 💳 Payment & Vouchers
    MakePayment, CorporatePayment, AgentPayment, Receipt, UnpaidVoucher, PaidVoucher,

    # 🎯 Promotions
    AddFlashNews, FlightGroups, Circular, Promotions, FlyDubaiPromotions,

    # 🛂 Visa
    Countries, VisaType, Requirements, TermsCondition,

    # 🕋 Umrah
    Hotel, Transfer, VisaSupplier, TransferSupplier, HotelRoomType, UmrahHotelRates,

    # 📝 New Registration
    NewAgencyRegistration, NewCorporateRegistration,

    # ⚡ B2B Settings
    AddNewSupplier,AgentCategories, AgentGroup, Agents, BankDetails, Currency, AddRole,
    AddPages, Pricing, AddAirlines, PasswordAPI, SuppliersRules, ResolvedRequests,

    # 🏦 Finance & Suppliers
    AgentList, AgentAccountStatement, SupplierList, AccountStatement,

    # 🧾 Sale Reports
    DailySaleReport, SaleReport, RefundReport, TransactionalReport,
    VisaReport, GroupFlightManifest, AirLinePLB, AgentErrorFinding, SupplierErrorFinding,
    UmrahManifestView, UmrahMomentReport,

    # 📄 Vouchers & Accounts
    AllVouchers, VoucherManualEntry, ManualInvoice, ManualCredit, InvoiceLogs,
    ChartofAccount, JournalLedger, TrialBalance, BalanceSheet, ProfitLoss,
    OpeningBalance, AssetsStatement, ExpenseStatement,

    # 🏛️ Bank Book & Office
    BankCash, AddChequeBook, AgencyData, Documents, UserLevel, Users, HomeViewSetting,

    # 🧩 Extras
    FlightSegment
)


# --- Admin Customizations ---

class BookingArchiveAdmin(admin.ModelAdmin):
    list_display = (
        'booking_type', 'passenger_name', 'PNR', 'document_number',
        'invoice_number', 'book_id', 'document', 'status',
        'hx_buster', 'cancellation_days', 'gds', 'flight_manifest',
        'departure_date', 'flight_code', 'flight_number', 'cancel_pending_flight_groups_button'
    )
    list_filter = ('booking_type', 'status', 'gds', 'hx_buster', 'flight_manifest', 'departure_date')
    search_fields = ('passenger_name', 'PNR', 'document_number', 'invoice_number', 'book_id', 'document')

    fieldsets = (
        ('HX Buster', {'fields': ('cancellation_days', 'gds')}),
        ('Booking Info', {'fields': (
            'booking_type', 'passenger_name', 'PNR', 'document_number',
            'invoice_number', 'book_id', 'document', 'status',
            'from_date', 'to_date'
        )}),
        ('Flight Manifest', {'fields': ('departure_date', 'flight_code', 'flight_number')}),
    )

    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == "booking_type":
            kwargs["choices"] = [
                ("", "- Select Booking Type -"),
                ("Flight", "Flight"),
                ("Flight Group", "Flight Group"),
                ("Insurance", "Insurance"),
                ("Visa", "Visa"),
                ("Hotel", "Hotel"),
                ("Transfer", "Transfer"),
                ("Umrah Visa", "Umrah Visa"),
                ("Umrah", "Umrah"),
                ("Ticket", "Ticket"),
                ("Invoice", "Invoice")
            ]
        elif db_field.name == "gds":
            kwargs["choices"] = [
                ("", "- Select GDS -"),
                ("SABRE", "SABRE"),
                ("TRAVELPORT", "TRAVELPORT"),
                ("HITIT", "HITIT"),
            ]
        return super().formfield_for_choice_field(db_field, request, **kwargs)

    def cancel_pending_flight_groups_button(self, obj):
        return format_html(
            '<a class="button" href="{}">Cancel</a>',
            f"cancel_flight_groups/{obj.pk}"
        )
    cancel_pending_flight_groups_button.short_description = "Cancel Pending Flight Groups"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('cancel_flight_groups/<int:pk>/', self.admin_site.admin_view(self.cancel_flight_group)),
        ]
        return custom_urls + urls

    def cancel_flight_group(self, request, pk):
        obj = BookingArchive.objects.get(pk=pk)
        obj.status = "Cancelled"
        obj.save()
        self.message_user(request, f"Cancelled booking: {obj.passenger_name}")
        return HttpResponseRedirect("../../")

    def get_departure_date_in_local_time(self, obj):
        departure_time = localtime(obj.departure_date)
        return departure_time.strftime("%Y-%m-%d %H:%M:%S")
    get_departure_date_in_local_time.short_description = "Departure Date (Local Time)"

class CollectionAdmin(admin.ModelAdmin):
    list_display = ('date_time', 'office', 'view_statement', 'view_deposit_slip', 'status_by_bank', 'bank', 'amount', 'bank_receipt')
    search_fields = ('office', 'status_by_bank', 'bank', 'bank_receipt')

    def formfield_for_dbfield(self, db_field, **kwargs):
        from django.forms import ClearableFileInput
        formfield = super().formfield_for_dbfield(db_field, **kwargs)
        if db_field.name in ['view_statement', 'view_deposit_slip', 'bank_receipt']:
            formfield.widget = ClearableFileInput(attrs={'accept': 'image/*'})
        return formfield

class CallCenterRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'date_time', 'agent', 'name', 'get_user_name', 'booking_id', 'call_center_staff', 'status', 'request_type', 'description')
    search_fields = ('name', 'booking_id', 'status', 'request_type')

    def get_user_name(self, obj):
        return obj.agent.username if obj.agent else "-"
    get_user_name.short_description = 'User Name'

class UmrahRequestAdmin(admin.ModelAdmin):
    list_display = ('date', 'booking_type', 'booking_id_supplier', 'office_name', 'request_status', 'quotation_id')
class AlnamalAdminSite(AdminSite):
    site_header = "Alnamal Travel Agency Portal Admin"
    site_title = "Alnamal Admin Portal"
    index_title = "Manage Data"

    def get_app_list(self, request):
        model_registry = {model._meta.object_name: model for model in self._registry.keys()}

        structure = [
            {"name": "🔒 Authentication", "models": ["CustomUser", "Group"]},
            {"name": "✈️ Reservations", "models": ["Flight", "HotelBooking", "UmrahBooking", "PNRImport", "VisaRequest", "TravelInsurance"]},
            {"name": "📚 Bookings", "models": ["BookingArchive"]},
            {"name": "💰 Collections", "models": ["Collection"]},
            {"name": "📞 Call Center Requests", "models": ["CallCenterRequest"]},
            {"name": "🕋 Umrah Requests", "models": ["UmrahRequest"]},
            {"name": "🧑‍✈️ Flight Groups", "models": ["FlightGroup"]},
            {"name": "💾 Database Backup", "models": ["DatabaseBackup"]},
            {"name": "⚙️ Administration", "models": []},

            # ✅ Payment Sections
            {"name": "💳 Payment", "models": [
                "MakePayment", "CorporatePayment", "AgentPayment", "Receipt", "Collection"
            ]},
            {"name": "💰 Payment Vouchers", "models": [
                "UnpaidVoucher", "PaidVoucher"
            ]},

            # ✅ Promotions
            {"name": "🎯 Promotions", "models": [
                "AddFlashNews", "FlightGroups", "Circular", "Promotions", "FlyDubaiPromotions"
            ]},

            # ✅ Visa
            {"name": "🛂 Visa", "models": [
                "Countries", "VisaType", "Requirements", "TermsCondition"
            ]},

            # ✅ Umrah
            {"name": "🕋 Umrah", "models": [
                "Hotel", "Transfer", "VisaSupplier", "TransferSupplier", "HotelRoomType", "UmrahHotelRates"
            ]},

            # ✅ New Registration
            {"name": "📝 New Registration", "models": [
                "NewAgencyRegistration", "NewCorporateRegistration"
            ]},

            # ✅ B2B Settings
            {"name": "⚡ B2B Settings", "models": [
                "AddNewSupplier,AgentCategories", "AgentGroup", "Agents", "BankDetails", "Currency",
                "AddRole", "AddPages", "Pricing", "AddAirlines", "PasswordAPI",
                "SuppliersRules", "ResolvedRequests"
            ]},

            # ✅ Finance & Reports
            {"name": "🏦 Finance Agent", "models": ["AgentList", "AgentAccountStatement"]},
            {"name": "👤 Suppliers", "models": ["SupplierList", "AccountStatement"]},

            # ✅ Custom Finance Reports
            {"name": "📊 Custom Reports Finance", "models": [
                {
                    "name": "Agent List Report",
                    "object_name": "AgentListReport",
                    "admin_url": "/admin/agent-list-report/",
                    "perms": {"view": True}
                },
                {
                    "name": "Agent Account Statement",
                    "object_name": "AgentAccountStatement",
                    "admin_url": "/admin/agent-account-statement/",
                    "perms": {"view": True}
                }
            ]},

            # ✅ Supplier Reports
            {"name": "Supplier", "models": [
                {
                    "name": "Supplier Report",
                    "object_name": "SupplierReport",
                    "admin_url": "/admin/supplier-report/",
                    "perms": {"view": True}
                },
                {
                    "name": "Supplier Account Statement",
                    "object_name": "SupplierAccountStatement",
                    "admin_url": "/admin/supplier-account-statement/",
                    "perms": {"view": True}
                }
            ]},

            # ✅ Sale Reports
            {"name": "🧾 Sale", "models": [
                {
                    "name": "Daily Sale Report",
                    "object_name": "DailySaleReport",
                    "admin_url": "/admin/daily-sale-report/",
                    "perms": {"view": True}
                },
                {
                    "name": "Sale Report",
                    "object_name": "SaleReport",
                    "admin_url": "/admin/sale-report/",
                    "perms": {"view": True}
                },
                {
                    "name": "Refund Report",
                    "object_name": "RefundReport",
                    "admin_url": "/admin/refund-report/",
                    "perms": {"view": True}
                },
                {
                    "name": "Transactional Report",
                    "object_name": "TransactionalReport",
                    "admin_url": "/admin/transactional-report/",
                    "perms": {"view": True}
                },
                {
                    "name": "Visa Report",
                    "object_name": "VisaReport",
                    "admin_url": "/admin/visa-report/",
                    "perms": {"view": True}
                },
                {
                    "name": "Group Sale Report",
                    "object_name": "Flight",  
                    "admin_url": "/admin/group-sale-report/",
                    "perms": {"view": True}
                },

            ]},

            # ✅ Vouchers & Accounts
            {"name": "📄 Vouchers", "models": ["AllVouchers", "VoucherManualEntry", "ManualInvoice", "ManualCredit", "InvoiceLogs"]},
            {"name": "📘 Accounts", "models": [
                "ChartofAccount", "JournalLedger", "TrialBalance", "BalanceSheet",
                "ProfitLoss", "OpeningBalance", "AssetsStatement", "ExpenseStatement"
            ]},

            {"name": "🏛️ Bank Book", "models": ["BankCash", "AddChequeBook"]},
            {"name": "🏢 Office Profiles", "models": ["AgencyData", "Documents", "UserLevel", "Users", "HomeViewSetting"]},
            {"name": "💬 Chat Messages", "models": ["ChatMessage"]},
        ]

        custom_apps = []
        for section in structure:
            models = []
            for model in section["models"]:
                if isinstance(model, dict):
                    # Custom view entry
                    models.append(model)
                else:
                    model_class = model_registry.get(model)
                    if model_class:
                        app_label = model_class._meta.app_label
                        perms = self._registry[model_class].get_model_perms(request)
                        if True in perms.values():
                            models.append({
                                "name": model,
                                "object_name": model_class._meta.object_name,
                                "admin_url": reverse(f"admin:{app_label}_{model_class._meta.model_name}_changelist"),
                                "add_url": reverse(f"admin:{app_label}_{model_class._meta.model_name}_add") if perms.get("add") else None,
                                "perms": perms,
                            })
            if models:
                custom_apps.append({
                    "name": section["name"],
                    "models": models,
                })

        return custom_apps

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('agent-list-report/', self.admin_view(agent_list_report_view), name='agent-list-report'),
            path('agent-account-statement/', self.admin_view(agent_account_statement_view), name='agent-account-statement'),
            path('supplier-report/', self.admin_view(supplier_report_view), name='supplier-report'),
            path('supplier-account-statement/', self.admin_view(supplier_account_statement_view), name='supplier-account-statement'),
            path('daily-sale-report/', self.admin_view(daily_sale_report_view), name='daily-sale-report'), 
            path('sale-report/', self.admin_view(sale_report_view), name='sale-report'),
            path('refund-report/', self.admin_view(refund_report_view), name='refund-report'), 
            path('transactional-report/', self.admin_view(transactional_report_view), name='transactional-report'),
            path("visa-report/", self.admin_view(visa_report_view), name="visa_report"),
            path('group-sale-report/', self.admin_view(group_sale_report_view), name='group-sale-report'),
        ]
        return custom_urls + urls

@admin.register(PasswordAPI)
class PasswordAPIAdmin(admin.ModelAdmin):
    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    list_display = ['service_name']     

# --- Register Models ---

custom_admin_site = AlnamalAdminSite(name='alnamal_admin')

# Authentication
custom_admin_site.register(CustomUser)
# Reservations
custom_admin_site.register(HotelBooking)
custom_admin_site.register(UmrahBooking)
custom_admin_site.register(PNRImport)
custom_admin_site.register(VisaRequest)
custom_admin_site.register(TravelInsurance)

# Bookings
custom_admin_site.register(BookingArchive, BookingArchiveAdmin)

# Collections
custom_admin_site.register(Collection, CollectionAdmin)

# Requests
custom_admin_site.register(CallCenterRequest, CallCenterRequestAdmin)
custom_admin_site.register(UmrahRequest, UmrahRequestAdmin)

# Others
custom_admin_site.register(FlightGroup)
custom_admin_site.register(DatabaseBackup)
custom_admin_site.register(AdminTask)
custom_admin_site.register(ChatMessage)


# 💳 Payment
custom_admin_site.register(CorporatePayment)
custom_admin_site.register(AgentPayment)
custom_admin_site.register(Receipt)
custom_admin_site.register(UnpaidVoucher)
custom_admin_site.register(PaidVoucher)


# 🎯 Promotions
custom_admin_site.register(AddFlashNews)
custom_admin_site.register(FlightGroups)
custom_admin_site.register(Circular)
custom_admin_site.register(Promotions)
custom_admin_site.register(FlyDubaiPromotions)


# 🛂 Visa
custom_admin_site.register(Countries)
custom_admin_site.register(VisaType)
custom_admin_site.register(Requirements)
custom_admin_site.register(TermsCondition)


# 🕋 Umrah
custom_admin_site.register(Hotel)
custom_admin_site.register(Transfer)
custom_admin_site.register(VisaSupplier)
custom_admin_site.register(TransferSupplier)
custom_admin_site.register(HotelRoomType)
custom_admin_site.register(UmrahHotelRates)


# 📝 New Registration
custom_admin_site.register(NewAgencyRegistration)
custom_admin_site.register(NewCorporateRegistration)


# ⚡ B2B Settings
custom_admin_site.register(AddNewSupplier)
custom_admin_site.register(AgentCategories)
custom_admin_site.register(AgentGroup)
custom_admin_site.register(Agents)
custom_admin_site.register(BankDetails)
custom_admin_site.register(Currency)
custom_admin_site.register(AddRole)
custom_admin_site.register(AddPages)
custom_admin_site.register(Pricing)
custom_admin_site.register(AddAirlines)
custom_admin_site.register(PasswordAPI)
custom_admin_site.register(SuppliersRules)
custom_admin_site.register(ResolvedRequests)


# 🏦 Finance & Reports
custom_admin_site.register(AgentList)
custom_admin_site.register(AgentAccountStatement)
custom_admin_site.register(SupplierList)
custom_admin_site.register(AccountStatement)
custom_admin_site.register(DailySaleReport)
custom_admin_site.register(SaleReport)
custom_admin_site.register(RefundReport)
custom_admin_site.register(TransactionalReport)
custom_admin_site.register(VisaReport)
custom_admin_site.register(GroupFlightManifest)
custom_admin_site.register(AirLinePLB)
custom_admin_site.register(AgentErrorFinding)
custom_admin_site.register(SupplierErrorFinding)
custom_admin_site.register(UmrahManifestView)
custom_admin_site.register(UmrahMomentReport)


# 📄 Vouchers & Accounts
custom_admin_site.register(AllVouchers)
custom_admin_site.register(VoucherManualEntry)
custom_admin_site.register(ManualCredit)
custom_admin_site.register(InvoiceLogs)
custom_admin_site.register(ChartofAccount)
custom_admin_site.register(JournalLedger)
custom_admin_site.register(TrialBalance)
custom_admin_site.register(BalanceSheet)
custom_admin_site.register(ProfitLoss)
custom_admin_site.register(OpeningBalance)
custom_admin_site.register(AssetsStatement)
custom_admin_site.register(ExpenseStatement)


# 🏛️ Bank Book
custom_admin_site.register(BankCash)
custom_admin_site.register(AddChequeBook)


# 🏢 Office Profiles
custom_admin_site.register(AgencyData)
custom_admin_site.register(Documents)
custom_admin_site.register(UserLevel)
custom_admin_site.register(Users)
custom_admin_site.register(HomeViewSetting)


# 🌍 Misc
custom_admin_site.register(Destination)
custom_admin_site.register(Review)
custom_admin_site.register(Inquiry)

from django import forms
from django.utils.safestring import mark_safe

class ManualInvoiceAdminForm(forms.ModelForm):
    class Meta:
        model = ManualInvoice
        fields = '__all__'


@admin.register(ManualInvoice, site=custom_admin_site)
class ManualInvoiceAdmin(admin.ModelAdmin):
    form = ManualInvoiceAdminForm

    list_display = [
        'service_type', 'customer', 'supplier', 'invoice_date',
        'get_document_or_pnr', 'total_customer_pkr', 'total_supplier_pkr'
    ]
    search_fields = [
        'customer__name', 'supplier__name', 'pnr', 'ticket_no',
        'visa_passport_no', 'general_passport_no'
    ]
    list_filter = ['service_type', 'invoice_date']
    readonly_fields = ('total_customer_pkr', 'total_supplier_pkr', 'calc_totals_display')

    def get_document_or_pnr(self, obj):
        return obj.pnr if obj.service_type == 'Flight' else '-'
    get_document_or_pnr.short_description = 'Document No / PNR'

    def calc_totals_display(self, obj=None):
        html = '''
        <div id="calc-totals" style="
            margin: 30px 0 20px;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            font-size: 16px;
            line-height: 1.8;
            text-align: center;
        ">
            <div style="font-weight: bold; margin-bottom: 8px;">
                TOTAL:
            </div>
            <div style="display: flex; justify-content: center; align-items: center; gap: 20px;">
                <span style="min-width: 80px; text-align: left; font-weight: 600;">CUSTOMER</span>
                <span style="min-width: 20px; text-align: center;">=</span>
                <span id="calc-customer" style="min-width: 80px; text-align: right; color: #1a73e8; font-weight: 600;">
                    PKR 0.00
                </span>
            </div>
            <div style="display: flex; justify-content: center; align-items: center; gap: 20px;">
                <span style="min-width: 80px; text-align: left; font-weight: 600;">SUPPLIER</span>
                <span style="min-width: 20px; text-align: center;">=</span>
                <span id="calc-supplier" style="min-width: 80px; text-align: right; color: #d93025; font-weight: 600;">
                    PKR 0.00
                </span>
            </div>
        </div>
        '''

        script = mark_safe(
            '<script>'
            'if (typeof window.recalcTotals === "function") {'
            '    setTimeout(window.recalcTotals, 100);'
            '}'
            '</script>'
        )

        return format_html(html) + script
    calc_totals_display.short_description = ''

    fieldsets = (
        ('General Information', {
            'fields': (
                'service_type', 'customer', 'supplier',
                'pnr','invoice_date', 'remarks'
            )
        }),

        ('PAX', {
            'classes': ('pax-section',),
            'fields': (
                'pax_type', 'title', 'first_name', 'last_name', 'date_of_birth',
                'passport_no', 'ticket_no',

                'insurance_pax_type', 'insurance_title', 'insurance_first_name',
                'insurance_f_name', 'insurance_last_name',

                'hotel_pax_type', 'hotel_title', 'hotel_first_name', 'hotel_last_name',

                'transfer_pax_type', 'transfer_title', 'transfer_first_name',
                'transfer_f_name', 'transfer_last_name',

                'activity_pax_type', 'activity_title', 'activity_first_name',
                'activity_f_name', 'activity_last_name',

                'general_pax_type', 'general_title', 'general_first_name',
                'general_f_name', 'general_last_name', 'general_passport_no',
            )
        }),

        ('SEGMENT', {
            'classes': ('segment-section',),
            'fields': (
                'ticket_class', 'airline_code', 'flight_number',
                'origin', 'destination', 'flight_date', 'seat_or_baggage_info',
            )
        }),

        ('FARE', {
            'classes': ('fare-section',),
            'fields': (
                'equivalent_base_fare',
                's_psf_percent', 's_gst_percent', 's_sp_percent', 's_wht_percent',
                'c_psf_percent', 'c_gst_percent', 'c_sp_percent', 'c_wht_percent',
                'pax_equivalent_base_fare', 'pax_s_psf', 'pax_s_gst', 'pax_s_sp', 'pax_s_wht',
                'pax_c_psf', 'pax_c_gst', 'pax_c_sp', 'pax_c_wht',
                'tax_name', 'tax_amount',
            )
        }),

        ('Visa', {
            'classes': ('visa-section',),
            'fields': (
                'visa_country', 'visa_description', 'visa_passenger_type',
                'visa_payable', 'visa_receivable', 'visa_complete_name',
                'visa_nationality', 'visa_passport_no',
            )
        }),
        ('Insurance', {
            'classes': ('insurance-section',),
            'fields': (
                'insurance_destination', 'insurance_country', 'insurance_duration',
                'insurance_plan_type', 'insurance_travel_date', 'insurance_payable',
                'insurance_receivable', 'insurance_advance_tax',
            )
        }),
        ('Hotel', {
            'classes': ('hotel-section',),
            'fields': (
                'total_rooms', 'hotel_name', 'room_type', 'board_type',
                'nationality', 'check_in', 'check_out',
                'curr_type', 'curr_pay', 'curr_rec', 'pkr_pay', 'pkr_rec',
            )
        }),
        ('Transfer', {
            'classes': ('transfer-section',),
            'fields': (
                'pickup_location', 'dropoff_location', 'pickup_date', 'dropoff_date',
                'transfer_curr_type', 'transfer_curr_pay', 'transfer_curr_rec',
                'transfer_pkr_pay', 'transfer_pkr_rec',
            )
        }),
        ('Activity', {
            'classes': ('activity-section',),
            'fields': (
                'activity_destination_city', 'activity_tour_name', 'activity_date',
                'activity_curr_type', 'activity_curr_pay', 'activity_curr_rec',
                'activity_pkr_pay', 'activity_pkr_rec',
            )
        }),
        ('General Invoice', {
            'classes': ('general-section',),
            'fields': (
                'general_receivable', 'general_payable', 'general_description',
            )
        }),
        ('Umrah Visa', {
            'classes': ('umrah-section',),
            'fields': ('umrah_country',)
        }),

        ('Totals (Auto-Calculated)', {
            'fields': ('calc_totals_display',),
            'description': '<small style="color:#666;">Live calculator updates as you type.</small>'
        }),
    )

    class Media:
        js = (
            'admin/js/vendor/jquery/jquery.min.js',
            'admin/js/manual_invoice.js',
            'admin/js/manual_invoice_calc.js',
        )
        css = {'all': ('admin/css/manual_invoice.css',)}

class FlightAdminForm(forms.ModelForm):
    class Meta:
        model = Flight
        fields = '__all__'
        widgets = {
            'from_date': forms.DateInput(attrs={'type': 'date'}),
            'to_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super(FlightAdminForm, self).__init__(*args, **kwargs)
        trip_type = self.initial.get('trip_type') or getattr(self.instance, 'trip_type', None)

        # Define field groups based on trip type
        field_groups = {
            'Round Trip': [
                'from_location', 'to_location', 'from_date', 'to_date', 'travel_class',
            ],
            'One Way': [
                'from_location', 'to_location', 'from_date', 'travel_class',
            ],
            'Multiple Destination': [
                'from_location', 'to_location', 'from_date', 'travel_class',
            ],
        }

        # Hide all fields by default
        for field_name in self.fields:
            self.fields[field_name].widget.attrs['style'] = 'display: none;'

        # Show relevant fields based on trip type
        if trip_type in field_groups:
            for field in field_groups[trip_type]:
                if field in self.fields:
                    self.fields[field].widget.attrs.pop('style', None)

@admin.register(Flight, site=custom_admin_site)
class FlightAdmin(admin.ModelAdmin):
    form = FlightAdminForm
    list_display = ['user', 'trip_type', 'from_location', 'status', 'booking_date']
    list_filter = ['trip_type', 'status', 'booking_date']

    class Media:
        js = (
            'admin/js/vendor/jquery/jquery.js',  # Ensure jQuery loads first
            'admin/js/flight_booking.js',  # Custom JS for dynamic updates
        )

@admin.register(FlightSegment, site=custom_admin_site)
class FlightSegmentAdmin(admin.ModelAdmin):
    list_display = ['flight', 'from_location', 'to_location', 'from_date']
    list_filter = ['flight__trip_type', 'from_date']

from django.http import HttpResponseRedirect
from django.urls import reverse

class AgentListAdmin(admin.ModelAdmin):
    list_display = ['office_name', 'office_type', 'registration_type', 'country', 'city', 'email_login', 'official_email', 'created_at']
    list_filter = ['office_type', 'created_at']
    search_fields = ['office_name', 'office_type', 'country', 'city']
    readonly_fields = [f.name for f in NewRegistration._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def add_view(self, request, form_url='', extra_context=None):
        """Redirect /add/ to changelist view since adding is not allowed"""
        return HttpResponseRedirect(reverse('admin:travel_api_agentlist_changelist'))
    
from .models import MakePayment

@admin.register(MakePayment, site=custom_admin_site)
class MakePaymentAdmin(admin.ModelAdmin):
    list_display = ('payment_type', 'amount', 'supplier', 'company', 'created_at')
    list_filter = ('payment_type',)

    class Media:
        js = ('admin/js/make_payment_toggle.js',)

class NewAgencyRegistrationForm(forms.ModelForm):
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Repeat Password', widget=forms.PasswordInput)

    class Meta:
        model = NewAgencyRegistration
        fields = [
            'agent_group', 'authorized_by', 'office_type', 'key_account_manager', 'payment_type',
            'office_name', 'official_company_name', 'office_id',
            'title', 'first_name', 'last_name', 'email', 'phone',
            'registration_number', 'tax_number', 'country', 'city', 'zip_code',
            'address', 'company_url', 'official_email', 'office_number',
            'emergency_phone_number', 'skype_id'
        ]

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match.")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data["password1"]
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user

from .forms import NewAgencyRegistrationForm

@admin.register(AgentGroup)
class AgentGroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'currency', 'paymode')
    search_fields = ('name',)


@admin.register(NewAgencyRegistration)
class NewAgencyRegistrationAdmin(UserAdmin):
    form = NewAgencyRegistrationForm
    add_form = NewAgencyRegistrationForm

    list_display = ('office_name', 'official_company_name', 'email', 'customer_name', 'is_active')
    search_fields = ('email', 'office_name', 'official_company_name', 'customer_name')
    ordering = ('office_name',)
    readonly_fields = ('customer_name',)

    # === ADD FORM: Only business + password ===
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'agent_group', 'authorized_by', 'office_type', 'key_account_manager', 'payment_type',
                'office_name', 'official_company_name', 'office_id',
                'title', 'first_name', 'last_name', 'email', 'phone',
                'registration_number', 'tax_number', 'country', 'city', 'zip_code', 'address',
                'company_url', 'official_email', 'office_number', 'emergency_phone_number', 'skype_id',
                'password1', 'password2',
            ),
        }),
    )

    # === CHANGE FORM: Business fields first, Auth at the END ===
    def get_fieldsets(self, request, obj=None):
        fieldsets = (
            ('Agency Information', {
                'fields': (
                    'agent_group', 'authorized_by', 'office_type', 'key_account_manager', 'payment_type',
                    'office_name', 'official_company_name', 'office_id',
                    'registration_number', 'tax_number', 'country', 'city', 'zip_code',
                    'address', 'company_url', 'office_number',
                )
            }),
            ('Contact Person', {
                'fields': ('title', 'first_name', 'last_name', 'email', 'phone', 'official_email')
            }),
            ('Communication', {
                'fields': ('emergency_phone_number', 'skype_id')
            }),
            ('System Generated', {
                'fields': ('customer_name',),
                'description': 'Auto-generated. Do not edit.'
            }),
        )

        # === Only superusers see auth fields, at the very bottom ===
        if request.user.is_superuser:
            fieldsets += (
                ('Authentication & Permissions', {
                    'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
                    'classes': ('collapse',),  # Collapsed by default
                }),
            )
        return fieldsets

    # === Hide last_login, password from change form ===
    def get_readonly_fields(self, request, obj=None):
        readonly = super().get_readonly_fields(request, obj)
        if obj:  # editing
            readonly += ('last_login',)
        readonly += ('customer_name',)
        return readonly

    # === Remove password from change form (only in add) ===
    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if obj:  # editing
            if 'password' in form.base_fields:
                del form.base_fields['password']
        return form

    # === Agent restrictions ===
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs if request.user.is_superuser else qs.filter(pk=request.user.pk)

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser or (obj and obj.pk == request.user.pk)

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser