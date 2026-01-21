from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render
from django.http import HttpResponse
from django.conf import settings
from django.db.models import Count
from io import BytesIO
from datetime import datetime
import os
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.styles import getSampleStyleSheet
from django.db.models import Sum, Value,  DecimalField
from django.db.models.functions import Coalesce
from django.db.models import Q
from reportlab.lib.styles import ParagraphStyle
from django.db import models
from reportlab.lib.enums import TA_CENTER
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from .models import Flight, NewRegistration, ManualInvoice, BookingArchive, Agents, AddNewSupplier, Visa, VisaReport, VoucherManualEntry
from .utils import generate_pdf_header
PAGE_WIDTH, PAGE_HEIGHT = landscape(A4) 


@staff_member_required
def agent_list_report_view(request):
    """
     Agent List Report View
    """
    queryset = NewRegistration.objects.all()

    # Filters
    office_type = request.GET.get('office_type')
    created_from = request.GET.get('created_from')
    created_to = request.GET.get('created_to')
    search = request.GET.get('search', '').strip()

    if office_type:
        queryset = queryset.filter(office_type=office_type)
    if created_from:
        queryset = queryset.filter(created_at__gte=created_from)
    if created_to:
        queryset = queryset.filter(created_at__lte=created_to)
    if search:
        queryset = queryset.filter(
            Q(office_name__icontains=search) |
            Q(office_type__icontains=search) |
            Q(registration_type__icontains=search) |
            Q(country__icontains=search) |
            Q(city__icontains=search) |
            Q(email_login__icontains=search) |
            Q(official_email__icontains=search)
        )

    # 📄 Export to PDF
    if 'pdf' in request.GET:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20)
        elements = []

        # Header
        logo_left = os.path.join(settings.BASE_DIR, 'static/images/logo_left.png')
        logo_right = os.path.join(settings.BASE_DIR, 'static/images/logo_right.png')
        elements.extend(generate_pdf_header("Agent List Report", logo_left, logo_right))

        elements.append(Paragraph(f"From {created_from or '---'} To {created_to or '---'}", getSampleStyleSheet()['Normal']))
        elements.append(Spacer(1, 12))

        # Table header
        headers = ['Sr. No', 'Office Name', 'Office Type', 'Registration Type', 'Country',
                   'City', 'Email Login', 'Official Email', 'Created At']
        data = [headers]

        # Table rows
        for idx, obj in enumerate(queryset, start=1):
            data.append([
                str(idx),
                obj.office_name,
                obj.office_type,
                obj.registration_type,
                obj.country,
                obj.city,
                obj.email_login,
                obj.official_email,
                obj.created_at.strftime('%Y-%m-%d')
            ])

        # Wrap long text
        wrapped_data = []
        for row in data:
            wrapped_row = []
            for idx, col in enumerate(row):
                if idx in [1,2,3,4,5,6,7]:
                    wrapped_row.append(Paragraph(str(col), getSampleStyleSheet()['Normal']))
                else:
                    wrapped_row.append(col)
            wrapped_data.append(wrapped_row)

        # Dynamic colWidths
        num_cols = len(headers)
        available_width = doc.width
        col_widths = [available_width / num_cols] * num_cols

        table = Table(wrapped_data, repeatRows=1, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 6.5),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        elements.append(table)

        doc.build(elements)
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf', headers={
            'Content-Disposition': 'inline; filename="agent_list_report.pdf"',
        })

    # Summary count
    count_by_type = queryset.values('office_type').order_by().annotate(count=Count('id'))

    # Render HTML
    return render(request, 'admin/agent_list_report.html', {
        'title': 'Agent List Report',
        'data': queryset,
        'office_type': office_type or '',
        'created_from': created_from or '',
        'created_to': created_to or '',
        'search': search or '',
        'count_by_type': count_by_type,
    })

@staff_member_required
def agent_account_statement_view(request):
    """
    Agent Account Statement View (ManualInvoice + BookingArchive only)
    """
    agents = Agents.objects.all()

    # Filters
    selected_agent = request.GET.get('agent')
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    search = request.GET.get('search', '').strip()

    # Options
    options = {
        'add_sale_invoice': 'add_sale_invoice' in request.GET,
        'only_total': 'only_total' in request.GET,
        'without_discount': 'without_discount' in request.GET,
        'full_statement': 'full_statement' in request.GET,
    }

    # Query invoices
    invoices = ManualInvoice.objects.all()
    if selected_agent:
        invoices = invoices.filter(customer=selected_agent)
    if from_date:
        invoices = invoices.filter(invoice_date__gte=from_date)
    if to_date:
        invoices = invoices.filter(invoice_date__lte=to_date)

    # Build ledger
    ledger = []
    total_amount = 0
    sr_no = 1

    if options['add_sale_invoice']:
        for inv in invoices:
            booking = BookingArchive.objects.filter(invoice_number=inv.passport_no).first()

            fare = inv.equivalent_base_fare or 0
            taxes = inv.tax_amount or 0
            discount = inv.discount_given or 0 if not options['without_discount'] else 0
            psf = inv.pax_s_psf or 0
            total = inv.total_customer_pkr or 0

            row = {
                'sr_no': sr_no,
                'date': inv.invoice_date.strftime('%d-%b-%Y') if inv.invoice_date else '',
                'booking_id': booking.book_id if booking else '',
                'invoice_number': inv.passport_no or '',
                'passenger': booking.passenger_name if booking else '',
                'ticket_no': inv.ticket_no or '',
                'sector': f"{inv.origin or ''}-{inv.destination or ''}",
                'pnr': booking.PNR if booking else '',
                'fare': fare,
                'taxes': taxes,
                'discount': discount,
                'psf': psf,
                'total': total,
            }
            ledger.append(row)
            total_amount += total
            sr_no += 1

    # Filter ledger by search term
    if search:
        ledger = [
            row for row in ledger
            if search.lower() in str(row['booking_id']).lower()
            or search.lower() in str(row['invoice_number']).lower()
            or search.lower() in str(row['passenger']).lower()
            or search.lower() in str(row['ticket_no']).lower()
            or search.lower() in str(row['sector']).lower()
            or search.lower() in str(row['pnr']).lower()
        ]

    # Export PDF
    if 'pdf' in request.GET:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4),
                                rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20)
        elements = []

        # Header
        logo_left = os.path.join(settings.BASE_DIR, 'static/images/logo_left.png')
        logo_right = os.path.join(settings.BASE_DIR, 'static/images/logo_right.png')
        elements.extend(generate_pdf_header("Agent Account Statement", logo_left, logo_right))

        elements.append(Paragraph(f"From {from_date or '---'} To {to_date or '---'}", getSampleStyleSheet()['Normal']))
        elements.append(Spacer(1, 12))

        # Table Data
        data = [['Sr No', 'Date', 'Booking ID', 'Invoice', 'Passenger', 'Ticket No',
                 'Sector', 'PNR', 'Fare', 'Taxes', 'Discount', 'PSF', 'Total']]

        for row in ledger:
            data.append([
                row['sr_no'], row['date'], row['booking_id'], row['invoice_number'],
                row['passenger'], row['ticket_no'], row['sector'], row['pnr'],
                f"{row['fare']:,.2f}", f"{row['taxes']:,.2f}", f"{row['discount']:,.2f}",
                f"{row['psf']:,.2f}", f"{row['total']:,.2f}"
            ])

        data.append(['', '', '', '', '', '', '', '', '', '', '', 'Total', f"{total_amount:,.2f}"])

        # Wrap text in some columns
        wrapped_data = []
        for row in data:
            wrapped_row = []
            for idx, col in enumerate(row):
                if idx in [4, 5, 6, 7]:  # Passenger, Ticket No, Sector, PNR
                    para = Paragraph(str(col), getSampleStyleSheet()['Normal'])
                    wrapped_row.append(para)
                else:
                    wrapped_row.append(col)
            wrapped_data.append(wrapped_row)

        # Dynamic col widths
        num_cols = len(data[0])
        available_width = PAGE_WIDTH - doc.leftMargin - doc.rightMargin
        col_widths = [available_width / num_cols] * num_cols

        table = Table(wrapped_data, repeatRows=1, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 6.5),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('ALIGN', (-5, 1), (-1, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
        ]))
        elements.append(table)

        doc.build(elements)
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf', headers={
            'Content-Disposition': 'inline; filename="agent_account_statement.pdf"',
        })

    return render(request, 'admin/agent_account_statement.html', {
        'agents': agents,
        'selected_agent': selected_agent,
        'from_date': from_date,
        'to_date': to_date,
        'options': options,
        'ledger': ledger,
        'total_amount': total_amount,
        'search': search,
    })

@staff_member_required
def supplier_report_view(request):
    status = request.GET.get('status')
    search = request.GET.get('search', '').strip()

    queryset = AddNewSupplier.objects.all()

    # Apply status filter
    if status:
        queryset = queryset.filter(status=status)

    # Apply search filter across multiple fields
    if search:
        queryset = queryset.filter(
            Q(supplier_name__icontains=search) |
            Q(supplier_category__icontains=search) |
            Q(contact_number__icontains=search) |
            Q(status__icontains=search)
        )

    # Build list with current balance
    suppliers_with_balance = []
    for supplier in queryset:
        balance = ManualInvoice.objects.filter(supplier=supplier).aggregate(
            total=Coalesce(Sum('total_supplier_pkr'), Value(0), output_field=DecimalField())
        )['total']
        suppliers_with_balance.append({
            'supplier': supplier,
            'current_balance': balance,
        })

    # Export to PDF
    if 'pdf' in request.GET:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20)
        elements = []

        # Header with logos
        logo_left = os.path.join(settings.BASE_DIR, 'static/images/logo_left.png')
        logo_right = os.path.join(settings.BASE_DIR, 'static/images/logo_right.png')
        from travel_api.utils import generate_pdf_header  # adjust if needed
        elements.extend(generate_pdf_header("Supplier Report", logo_left, logo_right))

        # Optional filter text
        if status:
            elements.append(Paragraph(f"Status: {status}", getSampleStyleSheet()['Normal']))
        if search:
            elements.append(Paragraph(f"Search: {search}", getSampleStyleSheet()['Normal']))
        elements.append(Spacer(1, 12))

        # Table data
        table_data = [['S.No', 'Supplier Name', 'Type', 'Contact No', 'Current Balance', 'Status']]
        for i, entry in enumerate(suppliers_with_balance, 1):
            supplier = entry['supplier']
            balance = entry['current_balance']
            table_data.append([
                i,
                supplier.supplier_name,
                supplier.supplier_category,
                supplier.contact_number,
                f"{balance:.2f}",
                supplier.status,
            ])

        # Build table
        table = Table(table_data, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        elements.append(table)

        doc.build(elements)
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf', headers={
            'Content-Disposition': 'inline; filename="supplier_report.pdf"',
        })

    # Render HTML
    return render(request, 'admin/supplier_report.html', {
        'data': suppliers_with_balance,
        'selected_status': status or '',
        'search': search,
    })

@staff_member_required
def supplier_account_statement_view(request):
    suppliers = AddNewSupplier.objects.all()
    supplier_id = request.GET.get('supplier')
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')

    options = {
        'add_sale_invoice': 'add_sale_invoice' in request.GET,
        'add_payment_voucher': 'add_payment_voucher' in request.GET,
        'add_credit_note': 'add_credit_note' in request.GET,
        'add_opening_balance': 'add_opening_balance' in request.GET,
        'supplier_all_services': 'supplier_all_services' in request.GET,
        'with_sar': 'with_sar' in request.GET,
    }

    # 📌 Base querysets
    invoices = ManualInvoice.objects.all()
    bookings = BookingArchive.objects.all()
    vouchers = VoucherManualEntry.objects.all()

    # ✅ Search filter
    search_query = request.GET.get('search', '').strip()
    if search_query:
        invoices = invoices.filter(
            Q(document_no__icontains=search_query) |
            Q(customer__icontains=search_query) |
            Q(ticket_no__icontains=search_query) |
            Q(origin__icontains=search_query) |
            Q(destination__icontains=search_query) |
            Q(invoice_date__icontains=search_query)
        )
        bookings = bookings.filter(
            Q(passenger_name__icontains=search_query) |
            Q(invoice_number__icontains=search_query) |
            Q(book_id__icontains=search_query) |
            Q(PNR__icontains=search_query) |
            Q(departure_date__icontains=search_query)
        )
        vouchers = vouchers.filter(
            Q(account_no_or_description__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(payment_method__icontains=search_query) |
            Q(bank_receipt_no__icontains=search_query) |
            Q(voucher_date__icontains=search_query)
        )

    # ✅ Supplier filter
    if supplier_id:
        invoices = invoices.filter(supplier_id=supplier_id)

    # ✅ Date range filters
    if from_date:
        invoices = invoices.filter(invoice_date__gte=from_date)
        bookings = bookings.filter(departure_date__gte=from_date)
        vouchers = vouchers.filter(voucher_date__gte=from_date)
    if to_date:
        invoices = invoices.filter(invoice_date__lte=to_date)
        bookings = bookings.filter(departure_date__lte=to_date)
        vouchers = vouchers.filter(voucher_date__lte=to_date)

    invoice_by_doc_no = {inv.document_no: inv for inv in invoices if inv.document_no}

    # 📊 Totals & ticket data
    totals = {'fare': 0, 'taxes': 0, 'discount': 0, 'psf': 0, 'voucher': 0, 'total': 0}
    ticket_data = []

    for idx, obj in enumerate(bookings, start=1):
        inv = invoice_by_doc_no.get(obj.document_number)
        fare = inv.equivalent_base_fare or 0 if inv else 0
        taxes = inv.tax_amount or 0 if inv else 0
        discount = inv.pax_s_sp or 0 if inv else 0
        psf = inv.pax_s_psf or 0 if inv else 0
        voucher = inv.total_supplier_pkr or 0 if inv else 0
        total = inv.total_customer_pkr or 0 if inv else 0

        totals['fare'] += fare
        totals['taxes'] += taxes
        totals['discount'] += discount
        totals['psf'] += psf
        totals['voucher'] += voucher
        totals['total'] += total

        ticket_data.append({
            'sno': idx,
            'date': obj.departure_date,
            'booking_id': obj.book_id,
            'agent_name': inv.customer if inv else "-",
            'invoice': obj.invoice_number,
            'passenger': obj.passenger_name,
            'ticket_no': inv.ticket_no if inv else "-",
            'sector': f"{inv.origin}-{inv.destination}" if inv else "-",
            'pnr': obj.PNR,
            'fare': fare,
            'taxes': taxes,
            'discount': discount,
            'psf': psf,
            'voucher': voucher,
            'total': total,
        })

    # 📌 Voucher totals
    total_dr = sum(v.debitor or 0 for v in vouchers)
    total_cr = sum(v.creditor or 0 for v in vouchers)

    opening_balance = 0.00
    net_amount = totals['voucher']
    grand_total = totals['total']
    closing_balance = grand_total - total_cr

    # 📄 PDF export
    if 'pdf' in request.GET:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20)
        elements = []
        styles = getSampleStyleSheet()

        logo_left = os.path.join(settings.BASE_DIR, 'static/images/logo_left.png')
        logo_right = os.path.join(settings.BASE_DIR, 'static/images/logo_right.png')
        elements.extend(generate_pdf_header("Supplier Account Statement", logo_left, logo_right))

        supplier_name = suppliers.get(id=supplier_id).supplier_name if supplier_id else "All Suppliers"
        elements.append(Paragraph(f"Supplier: <b>{supplier_name}</b>", styles['Normal']))
        elements.append(Paragraph(f"Period: <b>{from_date or 'N/A'}</b> to <b>{to_date or 'N/A'}</b>", styles['Normal']))
        elements.append(Paragraph(f"Print Date: <b>{datetime.now().strftime('%d-%b-%Y')}</b>", styles['Normal']))
        elements.append(Spacer(1, 12))

        # ✅ Ticket Bookings Table
        headers = [
            'S.No', 'Date', 'Booking ID', 'Agent Name', 'Invoice',
            'Passenger', 'Ticket No', 'Sector', 'PNR',
            'Fare', 'Taxes', 'Discount Given', 'PSF',
            'Total Voucher', 'Total'
        ]
        data = [headers]
        for row in ticket_data:
            data.append([
                str(row['sno']), row['date'].strftime('%d-%b-%Y'), row['booking_id'], row['agent_name'],
                row['invoice'], row['passenger'], row['ticket_no'], row['sector'], row['pnr'],
                f"{row['fare']:,.2f}", f"{row['taxes']:,.2f}", f"{row['discount']:,.2f}",
                f"{row['psf']:,.2f}", f"{row['voucher']:,.2f}", f"{row['total']:,.2f}"
            ])
        data.append(['', '', '', '', '', '', '', '', 'Total',
                     f"{totals['fare']:,.2f}", f"{totals['taxes']:,.2f}",
                     f"{totals['discount']:,.2f}", f"{totals['psf']:,.2f}",
                     f"{totals['voucher']:,.2f}", f"{totals['total']:,.2f}"])

        wrapped = []
        for r in data:
            new = []
            for i, v in enumerate(r):
                if i in [3,4,5,6,7,8]:
                    new.append(Paragraph(str(v), styles['Normal']))
                else:
                    new.append(v)
            wrapped.append(new)

        col_widths = [(doc.width) / len(headers)] * len(headers)
        table = Table(wrapped, repeatRows=1, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 6.5),
            ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
            ('ALIGN', (-6,1), (-1,-1), 'RIGHT'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ]))
        elements.append(Paragraph("<b>Ticket Bookings</b>", styles['Heading4']))
        elements.append(table)
        elements.append(Spacer(1, 12))

        # 💳 Payment Vouchers Table
        if options['add_payment_voucher']:
            p_data = [['Date', 'Voucher Number', 'Cheque No', 'Description', 'Payment Ref', 'DR', 'CR']]
            for v in vouchers:
                p_data.append([
                    v.voucher_date.strftime('%d-%b-%Y'), v.account_no_or_description,
                    v.payment_method or "-", v.description[:30], v.bank_receipt_no or "-",
                    f"{v.debitor or 0:,.2f}", f"{v.creditor or 0:,.2f}"
                ])
            p_data.append(['', '', '', '', 'Total', f"{total_dr:,.2f}", f"{total_cr:,.2f}"])
            p_table = Table(p_data, repeatRows=1)
            p_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
                ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
                ('FONTSIZE', (0,0), (-1,-1), 7),
                ('ALIGN', (-2,1), (-1,-1), 'RIGHT'),
            ]))
            elements.append(Paragraph("<b>Payment Vouchers</b>", styles['Heading4']))
            elements.append(p_table)
            elements.append(Spacer(1, 12))

        # 📊 Summary
        summary = [
            ['Total BF (Sale)', f"{totals['voucher']:,.2f}"],
            ['Total BF (Refund)', '0.00'],
            ['Net', f"{totals['voucher']:,.2f}"],
            ['Total Gross (Sale)', f"{totals['total']:,.2f}"],
            ['Total Gross (Refund)', '0.00'],
            ['Total Gross Net', f"{totals['total']:,.2f}"],
            ['Opening Balance', f"{opening_balance:,.2f}"],
            ['Add Sale Invoices', f"{totals['voucher']:,.2f}"],
            ['Less Refund Invoices', '0.00'],
            ['Less PV', f"{total_cr:,.2f}"],
            ['Other Voucher', '0.00'],
            ['Statement Closing Balance', f"{closing_balance:,.2f}"],
            ['Verified Closing Balance', f"{closing_balance:,.2f}"],
        ]
        s_table = Table(summary)
        s_table.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
        ]))
        elements.append(Paragraph("<b>Summary</b>", styles['Heading4']))
        elements.append(s_table)

        doc.build(elements)
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf',
            headers={'Content-Disposition':'inline; filename="supplier_account_statement.pdf"'})

    # ✅ HTML render
    return render(request, 'admin/supplier_account_statement.html', {
        'suppliers': suppliers,
        'supplier_id': supplier_id,
        'from_date': from_date,
        'to_date': to_date,
        'options': options,
        'invoices': invoices,
        'bookings': bookings,
        'vouchers': vouchers,
        'invoice_by_doc_no': invoice_by_doc_no,
        'ticket_data': ticket_data,
        'totals': totals,
        'total_dr': total_dr,
        'total_cr': total_cr,
        'opening_balance': opening_balance,
        'net_amount': net_amount,
        'grand_total': grand_total,
        'closing_balance': closing_balance,
    })

@staff_member_required
def daily_sale_report_view(request):
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    service_type = request.GET.get('service_type')

    invoices = ManualInvoice.objects.all()

    if from_date:
        invoices = invoices.filter(invoice_date__gte=from_date)
    if to_date:
        invoices = invoices.filter(invoice_date__lte=to_date)
    if service_type:
        invoices = invoices.filter(service_type=service_type)

    search_query = request.GET.get('search', '').strip()

    if search_query:
        invoices = invoices.filter(
            Q(customer__icontains=search_query) |
            Q(document_no__icontains=search_query) |
            Q(pnr__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(insurance_first_name__icontains=search_query) |
            Q(insurance_last_name__icontains=search_query) |
            Q(hotel_first_name__icontains=search_query) |
            Q(hotel_last_name__icontains=search_query) |
            Q(general_first_name__icontains=search_query) |
            Q(general_last_name__icontains=search_query)
        )

    service_headers = {
        'Flight': ['S.No', 'Pax Name', 'Ticket No', 'Company', 'PNR', 'Basic Fare', 'YQ', 'SP', 'YR', 'Other', 'Receivable', 'Payable', 'Profit'],
        'Insurance': ['S.No', 'Pax Name', 'Destination', 'Policy No', 'Receivable', 'Payable', 'Profit'],
        'Hotel': ['S.No', 'Booking ID', 'Leader Name', 'Hotel Name', 'Receivable', 'Payable', 'Profit'],
        'Visa': ['S.No', 'Date', 'Invoice', 'Customer', 'Receivable', 'Payable', 'Profit'],
        'Transfer': ['S.No', 'Pax Name', 'Pickup Location', 'Invoice No', 'Receivable', 'Payable', 'Profit'],
        'Activity': ['S.No', 'Booking ID', 'Date', 'Customer', 'Tour', 'Receivable', 'Payable', 'Profit'],
        'Umrah Visa': ['S.No', 'Booking ID', 'Customer', 'Country', 'Receivable', 'Payable', 'Profit'],
        'General Invoice': ['S.No', 'Pax Name', 'Description', 'Invoice No', 'Receivable', 'Payable', 'Profit'],
    }

    service_types = list(service_headers.keys())
    
    # Prepare service_data for the template
    service_data = {}
    totals = {'grand_rec': 0, 'grand_pay': 0, 'grand_profit': 0}

    for svc_type in service_types:
        if service_type and svc_type != service_type:
            continue

        svc_invoices = invoices.filter(service_type=svc_type)
        rows = []
        total_rec = total_pay = total_profit = 0

        for idx, inv in enumerate(svc_invoices, start=1):
            rec = inv.total_customer_pkr or 0
            pay = inv.total_supplier_pkr or 0
            profit = rec - pay
            total_rec += rec
            total_pay += pay
            total_profit += profit

            if svc_type == 'Flight':
                row = {
                    'sno': idx,
                    'pax_name': f"{inv.first_name or ''} {inv.last_name or ''}",
                    'ticket_no': inv.ticket_no or "-",
                    'company': inv.customer or "-",
                    'pnr': inv.pnr or "-",
                    'basic_fare': f"{inv.equivalent_base_fare or 0:.2f}",
                    'yq': f"{inv.s_gst_percent or 0:.2f}",
                    'sp': f"{inv.s_sp_percent or 0:.2f}",
                    'yr': f"{inv.c_gst_percent or 0:.2f}",
                    'other': "",
                    'receivable': f"{rec:,.2f}",
                    'payable': f"{pay:,.2f}",
                    'profit': f"{profit:,.2f}",
                }
            elif svc_type == 'Insurance':
                row = {
                    'sno': idx,
                    'pax_name': f"{inv.insurance_first_name or ''} {inv.insurance_last_name or ''}",
                    'destination': inv.insurance_destination or "-",
                    'policy_no': inv.document_no or "-",
                    'receivable': f"{rec:,.2f}",
                    'payable': f"{pay:,.2f}",
                    'profit': f"{profit:,.2f}",
                }
            elif svc_type == 'Hotel':
                row = {
                    'sno': idx,
                    'booking_id': inv.document_no or "-",
                    'leader_name': f"{inv.hotel_first_name or ''} {inv.hotel_last_name or ''}",
                    'hotel_name': inv.hotel_name or "-",
                    'receivable': f"{rec:,.2f}",
                    'payable': f"{pay:,.2f}",
                    'profit': f"{profit:,.2f}",
                }
            elif svc_type == 'Visa':
                row = {
                    'sno': idx,
                    'date': inv.invoice_date.strftime('%d-%b-%Y') if inv.invoice_date else "-",
                    'invoice': inv.document_no or "-",
                    'customer': inv.customer or "-",
                    'receivable': f"{rec:,.2f}",
                    'payable': f"{pay:,.2f}",
                    'profit': f"{profit:,.2f}",
                }
            elif svc_type == 'Transfer':
                row = {
                    'sno': idx,
                    'pax_name': f"{inv.transfer_first_name or ''} {inv.transfer_last_name or ''}",
                    'pickup_location': inv.pickup_location or "-",
                    'invoice_no': inv.document_no or "-",
                    'receivable': f"{rec:,.2f}",
                    'payable': f"{pay:,.2f}",
                    'profit': f"{profit:,.2f}",
                }
            elif svc_type == 'Activity':
                row = {
                    'sno': idx,
                    'booking_id': inv.document_no or "-",
                    'date': inv.invoice_date.strftime('%d-%b-%Y') if inv.invoice_date else "-",
                    'customer': inv.customer or "-",
                    'tour': inv.activity_tour_name or "-",
                    'receivable': f"{rec:,.2f}",
                    'payable': f"{pay:,.2f}",
                    'profit': f"{profit:,.2f}",
                }
            elif svc_type == 'Umrah Visa':
                row = {
                    'sno': idx,
                    'booking_id': inv.document_no or "-",
                    'customer': inv.customer or "-",
                    'country': inv.umrah_country or "-",
                    'receivable': f"{rec:,.2f}",
                    'payable': f"{pay:,.2f}",
                    'profit': f"{profit:,.2f}",
                }
            elif svc_type == 'General Invoice':
                row = {
                    'sno': idx,
                    'pax_name': f"{inv.general_first_name or ''} {inv.general_last_name or ''}",
                    'description': inv.general_description or "-",
                    'invoice_no': inv.document_no or "-",
                    'receivable': f"{rec:,.2f}",
                    'payable': f"{pay:,.2f}",
                    'profit': f"{profit:,.2f}",
                }
            rows.append(row)

        service_data[svc_type] = {
            'headers': service_headers[svc_type],
            'rows': rows,
            'totals': {
                'total_rec': total_rec,
                'total_pay': total_pay,
                'total_profit': total_profit,
            }
        }

        totals['grand_rec'] += total_rec
        totals['grand_pay'] += total_pay
        totals['grand_profit'] += total_profit

    if 'pdf' in request.GET:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20)
        elements = []
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(name='CenterBold', alignment=1, fontSize=14, spaceAfter=10, fontName='Helvetica-Bold'))

        # Header (assuming generate_pdf_header is defined elsewhere)
        logo_l = os.path.join(settings.BASE_DIR, 'static/images/logo_left.png')
        logo_r = os.path.join(settings.BASE_DIR, 'static/images/logo_right.png')
        report_title = f"Daily Sale Report ({service_type if service_type else 'All'})"
        elements.extend(generate_pdf_header(report_title, logo_l, logo_r))
        elements.append(Paragraph(f"<b>Report Date:</b> {from_date or 'N/A'} to {to_date or 'N/A'}", styles['Normal']))
        elements.append(Spacer(1, 10))

        grand_rec = grand_pay = grand_profit = 0

        for svc_type, headers in service_headers.items():
            if service_type and svc_type != service_type:
                continue

            elements.append(Paragraph(f"<b>{svc_type} Booking</b>", styles['CenterBold']))
            table_data = [headers]

            svc_invoices = invoices.filter(service_type=svc_type)
            total_rec = total_pay = total_profit = 0

            if svc_invoices.exists():
                for idx, inv in enumerate(svc_invoices, start=1):
                    rec = inv.total_customer_pkr or 0
                    pay = inv.total_supplier_pkr or 0
                    profit = rec - pay
                    total_rec += rec
                    total_pay += pay
                    total_profit += profit

                    if svc_type == 'Flight':
                        row = [
                            idx,
                            f"{inv.first_name} {inv.last_name}",
                            inv.ticket_no or "-",
                            inv.customer or "-",
                            inv.pnr or "-",
                            f"{inv.equivalent_base_fare or 0:.2f}",
                            f"{inv.s_gst_percent or 0:.2f}",
                            f"{inv.s_sp_percent or 0:.2f}",
                            f"{inv.c_gst_percent or 0:.2f}",
                            "",
                            f"{rec:,.2f}",
                            f"{pay:,.2f}",
                            f"{profit:,.2f}",
                        ]
                    elif svc_type == 'Insurance':
                        row = [
                            idx,
                            f"{inv.insurance_first_name or ''} {inv.insurance_last_name or ''}",
                            inv.insurance_destination or "-",
                            inv.document_no or "-",
                            f"{rec:,.2f}",
                            f"{pay:,.2f}",
                            f"{profit:,.2f}",
                        ]
                    elif svc_type == 'Hotel':
                        row = [
                            idx,
                            inv.document_no or "-",
                            f"{inv.hotel_first_name or ''} {inv.hotel_last_name or ''}",
                            inv.hotel_name or "-",
                            f"{rec:,.2f}",
                            f"{pay:,.2f}",
                            f"{profit:,.2f}",
                        ]
                    elif svc_type == 'Visa':
                        row = [
                            idx,
                            inv.invoice_date.strftime('%d-%b-%Y') if inv.invoice_date else "-",
                            inv.document_no or "-",
                            inv.customer or "-",
                            f"{rec:,.2f}",
                            f"{pay:,.2f}",
                            f"{profit:,.2f}",
                        ]
                    elif svc_type == 'Transfer':
                        row = [
                            idx,
                            f"{inv.transfer_first_name or ''} {inv.transfer_last_name or ''}",
                            inv.pickup_location or "-",
                            inv.document_no or "-",
                            f"{rec:,.2f}",
                            f"{pay:,.2f}",
                            f"{profit:,.2f}",
                        ]
                    elif svc_type == 'Activity':
                        row = [
                            idx,
                            inv.document_no or "-",
                            inv.invoice_date.strftime('%d-%b-%Y') if inv.invoice_date else "-",
                            inv.customer or "-",
                            inv.activity_tour_name or "-",
                            f"{rec:,.2f}",
                            f"{pay:,.2f}",
                            f"{profit:,.2f}",
                        ]
                    elif svc_type == 'Umrah Visa':
                        row = [
                            idx,
                            inv.document_no or "-",
                            inv.customer or "-",
                            inv.umrah_country or "-",
                            f"{rec:,.2f}",
                            f"{pay:,.2f}",
                            f"{profit:,.2f}",
                        ]
                    elif svc_type == 'General Invoice':
                        row = [
                            idx,
                            f"{inv.general_first_name or ''} {inv.general_last_name or ''}",
                            inv.general_description or "-",
                            inv.document_no or "-",
                            f"{rec:,.2f}",
                            f"{pay:,.2f}",
                            f"{profit:,.2f}",
                        ]
                    else:
                        row = []
                    table_data.append(row)
            else:
                table_data.append([""] * len(headers))
                table_data.append(["", "No data available"] + [""] * (len(headers) - 2))

            table_data.append([''] * (len(headers)-4) + ['Total', 
                f"{total_rec:,.2f}",
                f"{total_pay:,.2f}",
                f"{total_profit:,.2f}",
            ])

            grand_rec += total_rec
            grand_pay += total_pay
            grand_profit += total_profit

            tbl = Table(table_data, repeatRows=1, hAlign='CENTER')
            tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
                ('FONTSIZE', (0, 0), (-1, -1), 7),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ]))
            elements.append(tbl)
            elements.append(Spacer(1, 12))

        elements.append(Paragraph("<b>Grand Totals</b>", styles['Heading4']))
        gtable = Table([
            ['Total Receivable', f"{grand_rec:,.2f}"],
            ['Total Payable', f"{grand_pay:,.2f}"],
            ['Total Profit', f"{grand_profit:,.2f}"],
        ], colWidths=[200, 100])
        gtable.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('BACKGROUND', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ]))
        elements.append(gtable)

        doc.build(elements)
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf', headers={
            'Content-Disposition': 'inline; filename="daily_sale_report.pdf"',
        })

    return render(request, 'admin/daily_sale_report.html', {
        'from_date': from_date,
        'to_date': to_date,
        'service_type': service_type,
        'search_query': search_query,
        'service_data': service_data,
        'totals': totals,
    })


@staff_member_required
def sale_report_view(request):
    # --- Filters ---
    managers = [
        "Hafiz Rahan", "USAMA SHAUKAT", "Arshad Ali", "Abrar Ilahi",
        "Ali Raza", "ALI Hussain", "Kanwal Azam", "Arooj Tariq",
        "Tooba Arif", "Aiman Afzal", "Saima Saman", "Umer Ashraf", "Muhammad Fiaz"
    ]
    service_types = [st[0] for st in ManualInvoice.SERVICE_TYPE_CHOICES]

    key_account_manager = request.GET.get('key_account_manager')
    sales_types = request.GET.getlist('sales_type')
    customer = request.GET.get('customer')
    supplier = request.GET.get('supplier')
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    search = request.GET.get('search')

    qs = ManualInvoice.objects.all()

    if key_account_manager and key_account_manager != "":
        qs = qs.filter(remarks__icontains=key_account_manager)
    if sales_types and sales_types != [""]:
        qs = qs.filter(service_type__in=sales_types)
    if customer and customer != "" and customer != "all":
        qs = qs.filter(customer__icontains=customer)
    if supplier and supplier != "":
        qs = qs.filter(supplier_id=supplier)
    if from_date:
        qs = qs.filter(invoice_date__gte=from_date)
    if to_date:
        qs = qs.filter(invoice_date__lte=to_date)
    if search:
        qs = qs.filter(
            models.Q(document_no__icontains=search) |
            models.Q(first_name__icontains=search) |
            models.Q(last_name__icontains=search) |
            models.Q(customer__icontains=search) |
            models.Q(service_type__icontains=search)
        )

    # Calculate totals
    total_base = sum((inv.equivalent_base_fare or 0) for inv in qs)
    total_tax = sum((inv.tax_amount or 0) for inv in qs)
    total_rec = sum((inv.total_customer_pkr or 0) for inv in qs)
    total_pay = sum((inv.total_supplier_pkr or 0) for inv in qs)
    total_prof = total_rec - total_pay

    # --- Excel Export ---
    if 'excel' in request.GET:
        wb = Workbook()
        ws = wb.active
        ws.title = "Sale Report"

        # Header Information
        print_date = datetime.now().strftime('%d-%b-%Y')
        company = "Al-Namal Travels"
        service_names = ', '.join(sales_types) if sales_types and sales_types != [""] else "All"
        supplier_name = "All"
        if supplier and supplier != "":
            try:
                supplier_obj = AddNewSupplier.objects.get(id=supplier)
                supplier_name = supplier_obj.supplier_name
            except AddNewSupplier.DoesNotExist:
                supplier_name = "N/A"

        # Write header information
        ws.append(["Print Date:", print_date])
        ws.append(["From Date:", from_date or "N/A"])
        ws.append(["To Date:", to_date or "N/A"])
        ws.append(["Company:", company])
        ws.append(["Supplier:", supplier_name])
        ws.append(["Service Type:", service_names])
        ws.append([])  # Empty row for spacing

        # Table Header
        headers = [
            "S.No", "Date", "Type", "Invoice", "PNR", "Booking ID",
            "Pax Name", "Agent", "Supplier", "BaseFare", "Taxes",
            "Receivable", "Payable", "Profit/Loss"
        ]
        ws.append(headers)

        # Data
        for idx, inv in enumerate(qs.order_by('invoice_date'), start=1):
            rec = inv.total_customer_pkr or 0
            pay = inv.total_supplier_pkr or 0
            prof = rec - pay

            booking = BookingArchive.objects.filter(
                models.Q(document_number=inv.document_no) |
                models.Q(invoice_number=inv.document_no)
            ).first()

            pnr = booking.PNR if booking else ""
            booking_id = booking.book_id if booking else ""

            ws.append([
                idx,
                inv.invoice_date.strftime('%d-%b-%Y'),
                inv.service_type,
                inv.document_no or "",
                pnr,
                booking_id,
                f"{inv.title or ''} {inv.first_name or ''} {inv.last_name or ''}".strip(),
                inv.customer or "",
                inv.supplier.supplier_name if inv.supplier else "",
                inv.equivalent_base_fare or 0,
                inv.tax_amount or 0,
                rec,
                pay,
                prof,
            ])

        # Totals Row
        ws.append([""] * 9 + ["Totals:", "", total_tax, total_rec, total_pay, total_prof])

        # Styling headers and totals
        for cell in ws[8:8]:  # Table header row (now row 8 due to 7 rows of header info + empty row)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')
        for cell in ws[ws.max_row]:  # Totals row
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')

        # Style header information
        for row in ws[1:7]:  # First 6 rows for header info
            for cell in row:
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='left')

        # Adjust column widths
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = max_length + 2
            ws.column_dimensions[column].width = adjusted_width

        # Save to buffer
        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        response = HttpResponse(
            buffer,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="sale_report.xlsx"'
        return response

    # --- PDF Export ---
    if 'pdf' in request.GET:
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=20,
            leftMargin=20,
            topMargin=20,
            bottomMargin=20,
        )
        elements = []
        styles = getSampleStyleSheet()

        # Header logos (assuming generate_pdf_header is defined elsewhere)
        logo_left = os.path.join(settings.BASE_DIR, 'static/images/logo_left.png')
        logo_right = os.path.join(settings.BASE_DIR, 'static/images/logo_right.png')
        elements.extend(generate_pdf_header("Sale Report", logo_left, logo_right))

        # Header Info
        service_names = ', '.join(sales_types) if sales_types and sales_types != [""] else "All"
        supplier_name = "All"
        if supplier and supplier != "":
            try:
                supplier_obj = AddNewSupplier.objects.get(id=supplier)
                supplier_name = supplier_obj.supplier_name
            except AddNewSupplier.DoesNotExist:
                supplier_name = "N/A"

        elements.append(Paragraph(f"Company: <b>Al-Namal Travels</b>", styles['Normal']))
        elements.append(Paragraph(f"Account Manager: <b>{key_account_manager or 'All'}</b>", styles['Normal']))
        elements.append(Paragraph(f"Supplier: <b>{supplier_name}</b>", styles['Normal']))
        elements.append(Paragraph(f"Service Type: <b>{service_names}</b>", styles['Normal']))
        elements.append(Paragraph(f"Period: <b>{from_date or 'N/A'}</b> to <b>{to_date or 'N/A'}</b>", styles['Normal']))
        if search:
            elements.append(Paragraph(f"Search Filter: <b>{search}</b>", styles['Normal']))
        elements.append(Spacer(1, 12))

        # Table Header
        headers = [
            "S.No", "Date", "Type", "Invoice", "PNR", "Booking ID",
            "Pax Name", "Agent", "Supplier", "BaseFare", "Taxes",
            "Receivable", "Payable", "Profit/Loss"
        ]
        data = [headers]

        for idx, inv in enumerate(qs.order_by('invoice_date'), start=1):
            rec = inv.total_customer_pkr or 0
            pay = inv.total_supplier_pkr or 0
            prof = rec - pay

            booking = BookingArchive.objects.filter(
                models.Q(document_number=inv.document_no) |
                models.Q(invoice_number=inv.document_no)
            ).first()

            pnr = booking.PNR if booking else ""
            booking_id = booking.book_id if booking else ""

            data.append([
                idx,
                inv.invoice_date.strftime('%d-%b-%Y'),
                inv.service_type,
                inv.document_no or "",
                pnr,
                booking_id,
                f"{inv.title or ''} {inv.first_name or ''} {inv.last_name or ''}".strip(),
                inv.customer or "",
                inv.supplier.supplier_name if inv.supplier else "",
                f"{inv.equivalent_base_fare or 0:.2f}",
                f"{inv.tax_amount or 0:.2f}",
                f"{rec:.2f}",
                f"{pay:.2f}",
                f"{prof:.2f}",
            ])


        bold_style = styles['Normal']
        bold_style.fontName = 'Helvetica-Bold'
        # Totals Row
        data.append([
            "", "", "", "", "", "", "", "", Paragraph("Totals:", bold_style),
            Paragraph(f"{total_base:.2f}", bold_style),
            Paragraph(f"{total_tax:.2f}", bold_style),
            Paragraph(f"{total_rec:.2f}", bold_style),
            Paragraph(f"{total_pay:.2f}", bold_style),
            Paragraph(f"{total_prof:.2f}", bold_style),
        ])

        # Wrap text columns
        wrapped = []
        for row in data:
            new_row = []
            for i, val in enumerate(row):
                if i in [3, 6, 7, 8] and not isinstance(val, Paragraph):  # text-heavy
                    new_row.append(Paragraph(str(val), styles['Normal']))
                else:
                    new_row.append(val)
            wrapped.append(new_row)

        col_widths = [(doc.width) / len(headers)] * len(headers)
        table = Table(wrapped, repeatRows=1, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 6.5),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('ALIGN', (-5, 1), (-1, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('BACKGROUND', (0, -1), (-1, -1), colors.whitesmoke),
        ]))

        styles['Heading4'].alignment = TA_CENTER
        elements.append(Paragraph("<b>Sale Invoices</b>", styles['Heading4']))
        elements.append(table)
        elements.append(Spacer(1, 12))

        doc.build(elements)
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf',
                            headers={'Content-Disposition': 'inline; filename="sale_report.pdf"'})

    # --- HTML Render ---
    return render(request, 'admin/sale_report.html', {
        'managers': managers,
        'service_types': service_types,
        'from_date': from_date,
        'to_date': to_date,
        'selected_manager': key_account_manager,
        'selected_types': sales_types,
        'agent': customer,
        'supplier': supplier,
        'suppliers': AddNewSupplier.objects.all(),
        'customers': ManualInvoice.objects.values_list('customer', flat=True).distinct(),
        'qs': qs.order_by('invoice_date'),
        'total_tax': total_tax,
        'total_rec': total_rec,
        'total_pay': total_pay,
        'total_prof': total_prof,
        'search': search or "",
    })

@staff_member_required
def refund_report_view(request):
    # --- Filters ---
    managers = [
        "Hafiz Rahan", "USAMA SHAUKAT", "Arshad Ali", "Abrar Ilahi",
        "Ali Raza", "ALI Hussain", "Kanwal Azam", "Arooj Tariq",
        "Tooba Arif", "Aiman Afzal", "Saima Saman", "Umer Ashraf", "Muhammad Fiaz"
    ]
    service_types = ["Flight", "Insurance", "Visa"]

    key_account_manager = request.GET.get('key_account_manager')
    sales_types = request.GET.getlist('sales_type')
    customer = request.GET.get('customer')
    supplier = request.GET.get('supplier')
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    search = request.GET.get('search')

    # Start with BookingArchive where status is Refund
    qs = BookingArchive.objects.filter(status='Refund')

    # Apply filters based on related ManualInvoice fields
    if key_account_manager and key_account_manager != "":
        qs = qs.filter(
            models.Q(document_number__in=ManualInvoice.objects.filter(remarks__icontains=key_account_manager).values('document_no')) |
            models.Q(invoice_number__in=ManualInvoice.objects.filter(remarks__icontains=key_account_manager).values('document_no'))
        )
    if sales_types and sales_types != [""]:
        qs = qs.filter(
            models.Q(document_number__in=ManualInvoice.objects.filter(service_type__in=sales_types).values('document_no')) |
            models.Q(invoice_number__in=ManualInvoice.objects.filter(service_type__in=sales_types).values('document_no'))
        )
    if customer and customer != "" and customer != "all":
        qs = qs.filter(
            models.Q(document_number__in=ManualInvoice.objects.filter(customer__icontains=customer).values('document_no')) |
            models.Q(invoice_number__in=ManualInvoice.objects.filter(customer__icontains=customer).values('document_no'))
        )
    if supplier and supplier != "":
        qs = qs.filter(
            models.Q(document_number__in=ManualInvoice.objects.filter(supplier_id=supplier).values('document_no')) |
            models.Q(invoice_number__in=ManualInvoice.objects.filter(supplier_id=supplier).values('document_no'))
        )
    if from_date:
        qs = qs.filter(departure_date__gte=from_date)
    if to_date:
        qs = qs.filter(departure_date__lte=to_date)
    if search:
        qs = qs.filter(
            models.Q(document_number__icontains=search) |
            models.Q(invoice_number__icontains=search) |
            models.Q(passenger_name__icontains=search) |
            models.Q(PNR__icontains=search)
        )

    # Prepare data with ManualInvoice lookups
    report_data = []
    total_rec = 0
    total_pay = 0
    total_prof = 0
    for ba in qs.order_by('departure_date'):
        inv = ManualInvoice.objects.filter(
            models.Q(document_no=ba.document_number) |
            models.Q(document_no=ba.invoice_number)
        ).first()
        if inv:
            rec = inv.total_customer_pkr or 0
            pay = inv.total_supplier_pkr or 0
            prof = rec - pay
            total_rec += rec
            total_pay += pay
            total_prof += prof
            report_data.append({
                'booking_archive': ba,
                'invoice': inv,
                'receivable': rec,
                'payable': pay,
                'profit_loss': prof
            })

    # --- Excel Export ---
    if 'excel' in request.GET:
        wb = Workbook()
        ws = wb.active
        ws.title = "Refund Report"

        # Header Information
        print_date = datetime.now().strftime('%d-%b-%Y')
        company = "Al-Namal Travels"
        service_names = ', '.join(sales_types) if sales_types and sales_types != [""] else "All"
        supplier_name = "All"
        if supplier and supplier != "":
            try:
                supplier_obj = AddNewSupplier.objects.get(id=supplier)
                supplier_name = supplier_obj.supplier_name
            except AddNewSupplier.DoesNotExist:
                supplier_name = "N/A"

        # Write header information
        ws.append(["Print Date:", print_date])
        ws.append(["From Date:", from_date or "N/A"])
        ws.append(["To Date:", to_date or "N/A"])
        ws.append(["Company:", company])
        ws.append(["Supplier:", supplier_name])
        ws.append(["Service Type:", service_names])
        ws.append([])  # Empty row for spacing

        # Table Header
        headers = [
            "S.No", "Date", "Type", "Booking Nature/Invoice", "Booking ID", "PNR",
            "Pax Name", "Agent", "Supplier", "Payable", "Receivable", "Profit/Loss"
        ]
        ws.append(headers)

        # Data
        for idx, data in enumerate(report_data, start=1):
            ba = data['booking_archive']
            inv = data['invoice']
            ws.append([
                idx,
                ba.departure_date.strftime('%d-%b-%Y'),
                inv.service_type,
                ba.document_number or ba.invoice_number or "",
                ba.book_id or "",
                ba.PNR or "",
                ba.passenger_name or "",
                inv.customer or "",
                inv.supplier.supplier_name if inv.supplier else "",
                data['payable'],
                data['receivable'],
                data['profit_loss'],
            ])

        # Totals Row
        ws.append([""] * 9 + ["Totals:", total_pay, total_rec, total_prof])

        # Styling headers and totals
        for cell in ws[8:8]:  # Table header row
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')
        for cell in ws[ws.max_row]:  # Totals row
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')

        # Style header information
        for row in ws[1:7]:  # First 6 rows for header info
            for cell in row:
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='left')

        # Adjust column widths
        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = max_length + 2
            ws.column_dimensions[column].width = adjusted_width

        # Save to buffer
        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        response = HttpResponse(
            buffer,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="refund_report.xlsx"'
        return response

    # --- PDF Export ---
    if 'pdf' in request.GET:
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=20,
            leftMargin=20,
            topMargin=20,
            bottomMargin=20,
        )
        elements = []
        styles = getSampleStyleSheet()

        # Header logos
        logo_left = os.path.join(settings.BASE_DIR, 'static/images/logo_left.png')
        logo_right = os.path.join(settings.BASE_DIR, 'static/images/logo_right.png')
        elements.extend(generate_pdf_header("Refund Report", logo_left, logo_right))

        # Header Info
        service_names = ', '.join(sales_types) if sales_types and sales_types != [""] else "All"
        supplier_name = "All"
        if supplier and supplier != "":
            try:
                supplier_obj = AddNewSupplier.objects.get(id=supplier)
                supplier_name = supplier_obj.supplier_name
            except AddNewSupplier.DoesNotExist:
                supplier_name = "N/A"

        elements.append(Paragraph(f"Company: <b>Al-Namal Travels</b>", styles['Normal']))
        elements.append(Paragraph(f"Account Manager: <b>{key_account_manager or 'All'}</b>", styles['Normal']))
        elements.append(Paragraph(f"Supplier: <b>{supplier_name}</b>", styles['Normal']))
        elements.append(Paragraph(f"Service Type: <b>{service_names}</b>", styles['Normal']))
        elements.append(Paragraph(f"Period: <b>{from_date or 'N/A'}</b> to <b>{to_date or 'N/A'}</b>", styles['Normal']))
        if search:
            elements.append(Paragraph(f"Search Filter: <b>{search}</b>", styles['Normal']))
        elements.append(Spacer(1, 12))

        # Table Header
        headers = [
            "S.No", "Date", "Type", "Booking Nature/Invoice", "Booking ID", "PNR",
            "Pax Name", "Agent", "Supplier", "Payable", "Receivable", "Profit/Loss"
        ]
        data = [headers]

        for idx, item in enumerate(report_data, start=1):
            ba = item['booking_archive']
            inv = item['invoice']
            data.append([
                idx,
                ba.departure_date.strftime('%d-%b-%Y'),
                inv.service_type,
                ba.document_number or ba.invoice_number or "",
                ba.book_id or "",
                ba.PNR or "",
                ba.passenger_name or "",
                inv.customer or "",
                inv.supplier.supplier_name if inv.supplier else "",
                f"{item['payable']:.2f}",
                f"{item['receivable']:.2f}",
                f"{item['profit_loss']:.2f}",
            ])

        bold_style = styles['Normal']
        bold_style.fontName = 'Helvetica-Bold'
        # Totals Row
        data.append([
            "", "", "", "", "", "", "", "", Paragraph("Totals:", bold_style),
            Paragraph(f"{total_pay:.2f}", bold_style),
            Paragraph(f"{total_rec:.2f}", bold_style),
            Paragraph(f"{total_prof:.2f}", bold_style),
        ])

        # Wrap text columns
        wrapped = []
        for row in data:
            new_row = []
            for i, val in enumerate(row):
                if i in [3, 6, 7, 8] and not isinstance(val, Paragraph):  # text-heavy
                    new_row.append(Paragraph(str(val), styles['Normal']))
                else:
                    new_row.append(val)
            wrapped.append(new_row)

        col_widths = [(doc.width) / len(headers)] * len(headers)
        table = Table(wrapped, repeatRows=1, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 6.5),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('ALIGN', (-3, 1), (-1, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('BACKGROUND', (0, -1), (-1, -1), colors.whitesmoke),
        ]))

        styles['Heading4'].alignment = TA_CENTER
        elements.append(Paragraph("<b>Refund Invoices</b>", styles['Heading4']))
        elements.append(table)
        elements.append(Spacer(1, 12))

        doc.build(elements)
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf',
                            headers={'Content-Disposition': 'inline; filename="refund_report.pdf"'})

    # --- HTML Render ---
    return render(request, 'admin/refund_report.html', {
        'managers': managers,
        'service_types': service_types,
        'from_date': from_date,
        'to_date': to_date,
        'selected_manager': key_account_manager,
        'selected_types': sales_types,
        'agent': customer,
        'supplier': supplier,
        'suppliers': AddNewSupplier.objects.all(),
        'customers': ManualInvoice.objects.values_list('customer', flat=True).distinct(),
        'report_data': report_data,
        'total_rec': total_rec,
        'total_pay': total_pay,
        'total_prof': total_prof,
        'search': search or "",
    })

@staff_member_required
def transactional_report_view(request):
    voucher_types = ["JOURNAL VOUCHER", "PAYMENT VOUCHER", "RECEIPT VOUCHER"]
    voucher_type = request.GET.get('voucher_type')
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    search = request.GET.get('search')

    qs = VoucherManualEntry.objects.all()

    if voucher_type:
        qs = qs.filter(voucher_type=voucher_type)
    if from_date:
        qs = qs.filter(voucher_date__gte=from_date)
    if to_date:
        qs = qs.filter(voucher_date__lte=to_date)
    if search:
        qs = qs.filter(
            models.Q(invoice_no__icontains=search) |
            models.Q(debitor_name__icontains=search) |
            models.Q(creditor_name__icontains=search)
        )

    total_debit = sum((entry.debitor or 0) for entry in qs)
    total_credit = sum((entry.creditor or 0) for entry in qs)

    # --- Excel Export ---
    if 'excel' in request.GET:
        wb = Workbook()
        ws = wb.active
        ws.title = "Transactional Report"

        print_date = datetime.now().strftime('%d-%b-%Y')
        company = "Al-Namal Travels"
        voucher_type_name = voucher_type if voucher_type else "All"

        ws.append(["Print Date:", print_date])
        ws.append(["From Date:", from_date or "N/A"])
        ws.append(["To Date:", to_date or "N/A"])
        ws.append(["Company:", company])
        ws.append(["Voucher Type:", voucher_type_name])
        ws.append([])

        headers = ["S.No", "Date", "Type", "Invoice", "Debitor Name", "Debit Amount", "Creditor Name", "Creditor Amount"]
        ws.append(headers)

        for idx, entry in enumerate(qs.order_by('voucher_date'), start=1):
            ws.append([
                idx,
                entry.voucher_date.strftime('%d-%b-%Y'),
                entry.voucher_type,
                entry.invoice_no or "",
                entry.debitor_name or "",
                entry.debitor or 0,
                entry.creditor_name or "",
                entry.creditor or 0,
            ])

        ws.append([""] * 5 + ["Totals:", total_debit, "", total_credit])

        for cell in ws[7:7]:  # Header row
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')
        for cell in ws[ws.max_row]:  # Totals row
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')

        for row in ws[1:6]:
            for cell in row:
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='left')

        for col in ws.columns:
            max_length = 0
            column = col[0].column_letter
            for cell in col:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = max_length + 2
            ws.column_dimensions[column].width = adjusted_width

        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return HttpResponse(
            buffer,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            headers={'Content-Disposition': 'attachment; filename="transactional_report.xlsx"'}
        )

    # --- PDF Export ---
    if 'pdf' in request.GET:
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=20,
            leftMargin=20,
            topMargin=20,
            bottomMargin=20,
        )
        elements = []
        styles = getSampleStyleSheet()

        logo_left = os.path.join(settings.BASE_DIR, 'static/images/logo_left.png')
        logo_right = os.path.join(settings.BASE_DIR, 'static/images/logo_right.png')
        elements.extend(generate_pdf_header("Transactional Report", logo_left, logo_right))

        voucher_type_name = voucher_type if voucher_type else "All"
        elements.append(Paragraph(f"Company: <b>Al-Namal Travels</b>", styles['Normal']))
        elements.append(Paragraph(f"Voucher Type: <b>{voucher_type_name}</b>", styles['Normal']))
        elements.append(Paragraph(f"Period: <b>{from_date or 'N/A'}</b> to <b>{to_date or 'N/A'}</b>", styles['Normal']))
        if search:
            elements.append(Paragraph(f"Search Filter: <b>{search}</b>", styles['Normal']))
        elements.append(Spacer(1, 12))

        headers = ["S.No", "Date", "Type", "Invoice", "Debitor Name", "Debit Amount", "Creditor Name", "Creditor Amount"]
        data = [headers]

        for idx, entry in enumerate(qs.order_by('voucher_date'), start=1):
            data.append([
                idx,
                entry.voucher_date.strftime('%d-%b-%Y'),
                entry.voucher_type,
                entry.invoice_no or "",
                entry.debitor_name or "",
                f"{entry.debitor or 0:.2f}",
                entry.creditor_name or "",
                f"{entry.creditor or 0:.2f}",
            ])

        bold_style = styles['Normal']
        bold_style.fontName = 'Helvetica-Bold'
        data.append([
            "", "", "", "", "", Paragraph(f"{total_debit:.2f}", bold_style),
            "", Paragraph(f"{total_credit:.2f}", bold_style),
        ])

        wrapped = []
        for row in data:
            new_row = []
            for i, val in enumerate(row):
                if i in [3, 4, 6] and not isinstance(val, Paragraph):
                    new_row.append(Paragraph(str(val), styles['Normal']))
                else:
                    new_row.append(val)
            wrapped.append(new_row)

        col_widths = [(doc.width) / len(headers)] * len(headers)
        table = Table(wrapped, repeatRows=1, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 6.5),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('ALIGN', (5, 1), (-1, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('BACKGROUND', (0, -1), (-1, -1), colors.whitesmoke),
        ]))

        styles['Heading4'].alignment = TA_CENTER
        elements.append(Paragraph("<b>Transactional Report</b>", styles['Heading4']))
        elements.append(table)
        elements.append(Spacer(1, 12))

        doc.build(elements)
        buffer.seek(0)
        return HttpResponse(
            buffer,
            content_type='application/pdf',
            headers={'Content-Disposition': 'inline; filename="transactional_report.pdf"'}
        )

    # --- HTML Render ---
    return render(request, 'admin/transactional_report.html', {
        'voucher_types': voucher_types,
        'from_date': from_date,
        'to_date': to_date,
        'selected_voucher_type': voucher_type,
        'qs': qs.order_by('voucher_date'),
        'total_debit': total_debit,
        'total_credit': total_credit,
        'search': search or "",
    })


@staff_member_required
def visa_report_view(request):
    """
    Visa Report View
    """
    queryset = ManualInvoice.objects.filter(
        service_type__in=['Visa', 'Umrah Visa']
    ).select_related('supplier')

    # Filters
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    agent_office_customer = request.GET.get('agent_office_customer')
    supplier = request.GET.get('supplier')
    booking_status = request.GET.get('booking_status')
    document_status = request.GET.get('document_status')
    visa_country = request.GET.get('visa_country')
    search = request.GET.get('search', '').strip()

    if from_date:
        queryset = queryset.filter(invoice_date__gte=from_date)
    if to_date:
        queryset = queryset.filter(invoice_date__lte=to_date)
    if agent_office_customer:
        queryset = queryset.filter(customer__icontains=agent_office_customer)
    if supplier:
        queryset = queryset.filter(supplier__supplier_name__icontains=supplier)

    if booking_status and booking_status != 'Select All':
        queryset = queryset.filter(
            document_no__in=BookingArchive.objects.filter(
                status=booking_status,
                booking_type__in=['Visa', 'Umrah Visa']
            ).values_list('book_id', flat=True)
        )

    if document_status and document_status != 'Select All':
        queryset = queryset.filter(
            document_no__in=BookingArchive.objects.filter(
                status=document_status,
                booking_type__in=['Visa', 'Umrah Visa']
            ).values_list('book_id', flat=True)
        )

    if visa_country and visa_country != 'Select All':
        queryset = queryset.filter(
            Q(umrah_country__icontains=visa_country) |
            Q(passport_no__in=Visa.objects.filter(
                country_name__icontains=visa_country
            ).values_list('payable_value', flat=True))
        )

    if search:
        queryset = queryset.filter(
            Q(document_no__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(passport_no__icontains=search)
        )

    # Prepare Data
    report_data = []
    for obj in queryset:
        booking = BookingArchive.objects.filter(
            book_id=obj.document_no, booking_type__in=['Visa', 'Umrah Visa']
        ).first()

        visa = Visa.objects.filter(payable_value=obj.passport_no).first()
        visa_report = VisaReport.objects.filter(visa_number=obj.passport_no).first()

        pax_name = f"{obj.pax_type or ''} {obj.first_name or ''} {obj.last_name or ''}".strip()
        visa_country_value = (
            obj.umrah_country if obj.service_type == 'Umrah Visa'
            else (visa.country_name if visa else '-')
        )

        report_data.append({
            'document_no': obj.document_no or '-',
            'customer': obj.customer or '-',
            'supplier_name': obj.supplier.supplier_name if obj.supplier else '-',
            'pax_name': pax_name or '-',
            'passport_no': obj.passport_no or '-',
            'visa_type': visa.get_visa_type_display() if visa and visa.visa_type else '-',
            'visa_status': booking.status if booking else '-',
            'visa_issue_date': visa_report.issued_date.strftime('%Y-%m-%d') if visa_report and visa_report.issued_date else '-',
            'booking_date': obj.invoice_date.strftime('%Y-%m-%d') if obj.invoice_date else '-',
            'book_status': booking.status if booking else '-',
            'visa_country': visa_country_value,
        })

    # Dropdowns
    booking_status_choices = ['Select All', 'PENDING', 'CONFIRMED']
    document_status_choices = ['Select All', 'ISSUED']
    agents = Agents.objects.values('agent_name').distinct()
    suppliers = AddNewSupplier.objects.filter(supplier_category='Visa').values('supplier_name').distinct()
    visa_countries = ['Select All', 'Dubai', 'Saudia', 'VISIT VISA', 'Saudia Arabia']

    # ==============================
    # 📄 Export to PDF
    # ==============================
    if 'pdf' in request.GET:
        try:
            buffer = BytesIO()
            doc = SimpleDocTemplate(
                buffer, pagesize=landscape(A4),
                rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20
            )
            elements = []

            logo_left = os.path.join(settings.BASE_DIR, 'static/images/logo_left.png')
            logo_right = os.path.join(settings.BASE_DIR, 'static/images/logo_right.png')
            elements.extend(generate_pdf_header("Visa Report", logo_left, logo_right))

            elements.append(Paragraph(
                f"From {from_date or '---'} To {to_date or '---'}",
                getSampleStyleSheet()['Normal']
            ))
            elements.append(Spacer(1, 12))

            headers = [
                'Sr. No', 'Booking ID', 'Agent', 'Supplier', 'PAX Type/Name',
                'PSPT No', 'Visa Type', 'Visa Status', 'Visa Issue Date',
                'Booking Date', 'Book Status'
            ]
            data = [headers]

            for idx, item in enumerate(report_data, start=1):
                data.append([
                    str(idx),
                    item['document_no'],
                    item['customer'],
                    item['supplier_name'],
                    item['pax_name'],
                    item['passport_no'],
                    item['visa_type'],
                    item['visa_status'],
                    item['visa_issue_date'],
                    item['booking_date'],
                    item['book_status'],
                ])

            wrapped_data = []
            for row in data:
                wrapped_row = []
                for i, col in enumerate(row):
                    if i > 0:
                        wrapped_row.append(Paragraph(str(col), getSampleStyleSheet()['Normal']))
                    else:
                        wrapped_row.append(str(col))
                wrapped_data.append(wrapped_row)

            num_cols = len(headers)
            col_widths = [doc.width / num_cols] * num_cols
            table = Table(wrapped_data, repeatRows=1, colWidths=col_widths)

            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 6.5),
                ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]))
            elements.append(table)

            doc.build(elements)
            buffer.seek(0)
            return HttpResponse(
                buffer,
                content_type='application/pdf',
                headers={'Content-Disposition': 'inline; filename="visa_report.pdf"'}
            )
        except Exception as e:
            print(f"PDF Generation Error: {e}")
            from django.contrib import messages
            messages.error(request, f"Failed to generate PDF: {str(e)}")
            return render(request, 'admin/visa_report.html', {
                'title': 'Visa Report',
                'data': report_data,
                'from_date': from_date or '',
                'to_date': to_date or '',
                'agent_office_customer': agent_office_customer or '',
                'supplier': supplier or '',
                'booking_status': booking_status or '',
                'document_status': document_status or '',
                'visa_country': visa_country or '',
                'search': search or '',
                'booking_status_choices': booking_status_choices,
                'document_status_choices': document_status_choices,
                'suppliers': [s['supplier_name'] for s in suppliers],
                'agents': [a['agent_name'] for a in agents],
                'visa_countries': visa_countries,
            })

    # ==============================
    # 📊 Export to Excel
    # ==============================
    if 'excel' in request.GET:
        wb = Workbook()
        ws = wb.active
        ws.title = "Visa Report"

        headers = [
            'Sr. No', 'Booking ID', 'Agent', 'Supplier', 'PAX Type/Name',
            'PSPT No', 'Visa Type', 'Visa Status', 'Visa Issue Date',
            'Booking Date', 'Book Status'
        ]
        ws.append(headers)

        for idx, item in enumerate(report_data, start=1):
            ws.append([
                idx,
                item['document_no'],
                item['customer'],
                item['supplier_name'],
                item['pax_name'],
                item['passport_no'],
                item['visa_type'],
                item['visa_status'],
                item['visa_issue_date'],
                item['booking_date'],
                item['book_status'],
            ])

        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=len(headers)):
            for cell in row:
                cell.font = Font(name='Calibri', size=11)
                cell.alignment = Alignment(horizontal='left', vertical='center')

        for col in ws.columns:
            max_length = max(len(str(cell.value)) for cell in col if cell.value)
            ws.column_dimensions[col[0].column_letter].width = max_length + 2

        output = BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="visa_report.xlsx"'
        return response

    # ==============================
    # 🖥 Render HTML
    # ==============================
    return render(request, 'admin/visa_report.html', {
        'title': 'Visa Report',
        'data': report_data,
        'from_date': from_date or '',
        'to_date': to_date or '',
        'agent_office_customer': agent_office_customer or '',
        'supplier': supplier or '',
        'booking_status': booking_status or '',
        'document_status': document_status or '',
        'visa_country': visa_country or '',
        'search': search or '',
        'booking_status_choices': booking_status_choices,
        'document_status_choices': document_status_choices,
        'suppliers': [s['supplier_name'] for s in suppliers],
        'agents': [a['agent_name'] for a in agents],
        'visa_countries': visa_countries,
    })

@staff_member_required
def group_sale_report_view(request):
    """
    Group Sale Report View (Adapted to use Flight model for group sales data)
    """
    from_date = request.GET.get('from_date')
    to_date = request.GET.get('to_date')
    group_type = request.GET.get('group_type')  # Using airlines_selected as proxy for group type
    agent_customer = request.GET.get('agent_customer')
    supplier = request.GET.get('supplier')  # Proxy via airlines_selected
    report_for = request.GET.get('report_for', 'Statement')  # Default to Statement
    search = request.GET.get('search', '')

    # Fetch choices for dropdowns
    group_choices = list(Flight.objects.values_list('airlines_selected', flat=True).distinct())  # Proxy for group type
    suppliers = AddNewSupplier.objects.values('supplier_name').distinct()
    agents = Agents.objects.values('agent_name').distinct()

    # Query Flight model
    flights = Flight.objects.all()

    if from_date:
        flights = flights.filter(from_date__gte=from_date)
    if to_date:
        flights = flights.filter(from_date__lte=to_date)  # Using from_date as departure proxy
    if group_type:
        flights = flights.filter(airlines_selected=group_type)  # Proxy filter
    if agent_customer:
        flights = flights.filter(user__username__icontains=agent_customer)
    if supplier:
        flights = flights.filter(airlines_selected__icontains=supplier)  # Weak proxy
    if search:
        flights = flights.filter(Q(id__icontains=search) | Q(user__username__icontains=search))

    # Prepare report data
    report_data = []
    for flight in flights:
        report_data.append({
            'group_id': flight.id,
            'group_name': flight.airlines_selected,  # Using airline as group name proxy
            'agent': flight.user.username,
            'supplier': flight.airlines_selected,  # Proxy; improve if actual supplier link exists
            'from_location': flight.from_location,
            'to_location': flight.to_location,
            'departure_date': flight.from_date,
            'return_date': flight.to_date,
            'adults': flight.adults,
            'status': flight.status,
            'booking_date': flight.booking_date,
        })

    # 📄 Export to PDF
    if 'pdf' in request.GET:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20)
        elements = []

        # Header
        logo_left = os.path.join(settings.BASE_DIR, 'static/images/logo_left.png')
        logo_right = os.path.join(settings.BASE_DIR, 'static/images/logo_right.png')
        elements.extend(generate_pdf_header(f"Group Sale Report - {report_for}", logo_left, logo_right))

        elements.append(Paragraph(f"From {from_date or '---'} To {to_date or '---'}", getSampleStyleSheet()['Normal']))
        elements.append(Spacer(1, 12))

        # Table header
        headers = ['Sr. No', 'Group ID', 'Group Name', 'Agent', 'Supplier', 'From Location', 'To Location',
                   'Departure Date', 'Return Date', 'Adults', 'Status', 'Booking Date']
        data = [headers]

        # Table rows
        for idx, item in enumerate(report_data, start=1):
            data.append([
                str(idx),
                item['group_id'],
                item['group_name'],
                item['agent'],
                item['supplier'],
                item['from_location'],
                item['to_location'],
                item['departure_date'],
                item['return_date'],
                item['adults'],
                item['status'],
                item['booking_date'].strftime('%Y-%m-%d')
            ])

        # Wrap long text
        wrapped_data = []
        for row in data:
            wrapped_row = [Paragraph(str(col), getSampleStyleSheet()['Normal']) if isinstance(col, str) else col for col in row]
            wrapped_data.append(wrapped_row)

        num_cols = len(headers)
        col_widths = [doc.width / num_cols] * num_cols
        table = Table(wrapped_data, repeatRows=1, colWidths=col_widths)

        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.whitesmoke),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 6.5),
            ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        elements.append(table)

        doc.build(elements)
        buffer.seek(0)
        return HttpResponse(buffer, content_type='application/pdf', headers={
            'Content-Disposition': 'inline; filename="group_sale_report.pdf"',
        })

    # 📊 Export to Excel
    if 'excel' in request.GET:
        wb = Workbook()
        ws = wb.active
        ws.title = "Group Sale Report"

        headers = ['Sr. No', 'Group ID', 'Group Name', 'Agent', 'Supplier', 'From Location', 'To Location',
                   'Departure Date', 'Return Date', 'Adults', 'Status', 'Booking Date']
        ws.append(headers)

        for idx, item in enumerate(report_data, start=1):
            ws.append([
                idx,
                item['group_id'],
                item['group_name'],
                item['agent'],
                item['supplier'],
                item['from_location'],
                item['to_location'],
                item['departure_date'],
                item['return_date'],
                item['adults'],
                item['status'],
                item['booking_date'],
            ])

        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=len(headers)):
            for cell in row:
                cell.font = Font(name='Calibri', size=11)
                cell.alignment = Alignment(horizontal='left', vertical='center')

        for col in ws.columns:
            max_length = max(len(str(cell.value)) for cell in col if cell.value)
            ws.column_dimensions[col[0].column_letter].width = max_length + 2

        output = BytesIO()
        wb.save(output)
        output.seek(0)

        response = HttpResponse(
            output,
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="group_sale_report.xlsx"'
        return response

    # 🖥 Render HTML
    return render(request, 'admin/group_sale_report.html', {
        'title': 'Group Sale Report',
        'data': report_data,
        'from_date': from_date or '',
        'to_date': to_date or '',
        'group_type': group_type or '',
        'agent_customer': agent_customer or '',
        'supplier': supplier or '',
        'report_for': report_for,
        'search': search or '',
        'group_choices': group_choices,
        'suppliers': [s['supplier_name'] for s in suppliers],
        'agents': [a['agent_name'] for a in agents],
    })