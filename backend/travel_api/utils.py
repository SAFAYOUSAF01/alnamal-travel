from django.http import HttpResponse
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import datetime
from io import BytesIO
import traceback


def generate_pdf_header(report_title, logo_left_path=None, logo_right_path=None, date_range_text=None):
    """
    Generate a standard header for PDFs with logos, report title, date range, and print date.
    """
    styles = getSampleStyleSheet()
    header_elements = []

    # Define text styles
    heading_style = ParagraphStyle(
        'HeadingCenter',
        parent=styles['Heading1'],
        alignment=1,  # Center
        fontSize=16,
        spaceAfter=6
    )

    centered_text_style = ParagraphStyle(
        'CenterText',
        parent=styles['Normal'],
        alignment=1,  # Center
        fontSize=10,
        spaceAfter=2
    )

    # Load logos if provided
    logo_left = Image(logo_left_path, width=1.2 * inch, height=1 * inch) if logo_left_path else ''
    logo_right = Image(logo_right_path, width=1.2 * inch, height=1 * inch) if logo_right_path else ''

    # Report title paragraph
    title = Paragraph(report_title, heading_style)

    # Header table with logos and title
    header_table = Table(
        [[logo_left, title, logo_right]],
        colWidths=[1.5 * inch, 4 * inch, 1.5 * inch]
    )

    header_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'CENTER'),
        ('ALIGN', (2, 0), (2, 0), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    # Append header table
    header_elements.append(header_table)

    # Add date range text if given
    if date_range_text:
        header_elements.append(Spacer(1, 4))
        header_elements.append(Paragraph(date_range_text, centered_text_style))

    # Add print date
    print_date = datetime.now().strftime('%d-%b-%Y')
    header_elements.append(Spacer(1, 2))
    header_elements.append(Paragraph(f"Print Date: {print_date}", centered_text_style))
    header_elements.append(Spacer(1, 10))

    return header_elements


def generate_pdf_response(buffer: BytesIO, filename: str):
    """
    Returns a proper HttpResponse containing the generated PDF.
    Includes strict error handling and browser-safe headers.
    """
    try:
        # 🔧 Always move the cursor to the beginning before reading
        buffer.seek(0)
        pdf_data = buffer.getvalue()
        buffer.close()

        # 🧩 Sanity check: if nothing was written, raise an error
        if not pdf_data:
            raise ValueError("Empty PDF buffer — no content was generated. Check your report build logic.")

        # ✅ Return inline PDF so Chrome/Edge show it directly in tab
        response = HttpResponse(pdf_data, content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="{filename}"'

        return response

    except Exception as e:
        print("🔥 PDF GENERATION FAILED 🔥")
        print(traceback.format_exc())
        return HttpResponse(f"PDF generation error: {e}")
