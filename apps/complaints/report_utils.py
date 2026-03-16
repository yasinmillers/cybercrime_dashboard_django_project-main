import csv
import io
from datetime import datetime, timedelta
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from django.db.models import Count, Q
from .models import Complaint, StatusChange, Notification
from django.utils import timezone


def generate_daily_cybercrime_report(days=7):
    """Generate daily cybercrime report for the specified number of days"""
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=days)
    
    data = []
    current_date = start_date
    
    while current_date <= end_date:
        daily_complaints = Complaint.objects.filter(
            created_at__date=current_date
        ).values('crime_type').annotate(count=Count('id'))
        
        total_daily = sum(item['count'] for item in daily_complaints)
        
        data.append({
            'date': current_date,
            'total': total_daily,
            'breakdown': {item['crime_type']: item['count'] for item in daily_complaints}
        })
        
        current_date += timedelta(days=1)
    
    return data


def generate_investigation_progress_report():
    """Generate investigation progress report"""
    return {
        'total_complaints': Complaint.objects.count(),
        'pending': Complaint.objects.filter(status='pending').count(),
        'investigating': Complaint.objects.filter(status='investigating').count(),
        'resolved': Complaint.objects.filter(status='resolved').count(),
        'by_crime_type': Complaint.objects.values('crime_type').annotate(
            total=Count('id'),
            resolved=Count('id', filter=Q(status='resolved')),
            pending=Count('id', filter=Q(status='pending'))
        ),
        'by_priority': Complaint.objects.values('priority').annotate(
            total=Count('id'),
            resolved=Count('id', filter=Q(status='resolved'))
        ),
        'average_resolution_time': calculate_average_resolution_time()
    }


def generate_evidence_log_report():
    """Generate evidence logs report"""
    return {
        'total_evidence': Complaint.objects.filter(evidence__isnull=False).count(),
        'evidence_details': Complaint.objects.filter(evidence__isnull=False).values(
            'case_id', 'evidence_type', 'evidence_mime_type', 'evidence_size', 
            'hash_verified', 'created_at'
        ).order_by('-created_at'),
        'verified_count': Complaint.objects.filter(hash_verified=True).count(),
        'unverified_count': Complaint.objects.filter(evidence__isnull=False, hash_verified=False).count(),
    }


def generate_case_statistics_report():
    """Generate case statistics report"""
    total_complaints = Complaint.objects.count()
    
    stats = {
        'total': total_complaints,
        'by_status': dict(
            Complaint.objects.values('status').annotate(count=Count('id')).values_list('status', 'count')
        ),
        'by_priority': dict(
            Complaint.objects.values('priority').annotate(count=Count('id')).values_list('priority', 'count')
        ),
        'by_crime_type': dict(
            Complaint.objects.values('crime_type').annotate(count=Count('id')).values_list('crime_type', 'count')
        ),
        'with_evidence': Complaint.objects.filter(evidence__isnull=False).count(),
        'without_evidence': Complaint.objects.filter(evidence__isnull=True).count(),
        'assigned_cases': Complaint.objects.filter(investigator__isnull=False).count(),
        'unassigned_cases': Complaint.objects.filter(investigator__isnull=True).count(),
    }
    
    return stats


def calculate_average_resolution_time():
    """Calculate average time to resolve complaints"""
    resolved = Complaint.objects.filter(status='resolved')
    if not resolved.exists():
        return 0
    
    total_time = 0
    count = 0
    
    for complaint in resolved:
        status_changes = complaint.status_changes.filter(status='resolved')
        if status_changes.exists():
            resolution_date = status_changes.first().changed_at
            time_diff = (resolution_date - complaint.created_at).days
            total_time += time_diff
            count += 1
    
    return round(total_time / count, 1) if count > 0 else 0


def export_to_pdf(report_title, data_dict, filename='report.pdf'):
    """Export report data to PDF"""
    buffer = io.BytesIO()
    
    # Create PDF
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75*inch)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#667eea'),
        spaceAfter=30,
        alignment=1
    )
    elements.append(Paragraph(report_title, title_style))
    elements.append(Paragraph(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}', styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Create table data
    table_data = [['Key', 'Value']]
    
    for key, value in data_dict.items():
        if isinstance(value, (list, dict)):
            continue
        table_data.append([str(key).replace('_', ' ').title(), str(value)])
    
    # Create and style table
    if len(table_data) > 1:
        table = Table(table_data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        elements.append(table)
    
    # Build PDF
    doc.build(elements)
    
    buffer.seek(0)
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def export_to_csv(report_title, data_list, filename='report.csv'):
    """Export report data to CSV"""
    buffer = io.StringIO()
    
    if not data_list:
        data_list = []
    
    # If data is a dict, convert to list
    if isinstance(data_list, dict):
        data_list = [data_list]
    
    if data_list and isinstance(data_list[0], dict):
        writer = csv.DictWriter(buffer, fieldnames=data_list[0].keys())
        writer.writeheader()
        writer.writerows(data_list)
    else:
        writer = csv.writer(buffer)
        writer.writerow([report_title])
        writer.writerow([])
        if data_list:
            writer.writerows(data_list)
    
    response = HttpResponse(buffer.getvalue(), content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def export_to_excel(report_title, data_list, filename='report.xlsx'):
    """Export report data to Excel"""
    wb = Workbook()
    ws = wb.active
    ws.title = 'Report'
    
    # Style setup
    header_fill = PatternFill(start_color='667eea', end_color='667eea', fill_type='solid')
    header_font = Font(bold=True, color='FFFFFF', size=12)
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Add title
    ws['A1'] = report_title
    ws['A1'].font = Font(bold=True, size=14, color='667eea')
    ws['A2'] = f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}'
    ws['A2'].font = Font(italic=True, size=10)
    
    # Add data starting from row 4
    if isinstance(data_list, dict):
        data_list = [data_list]
    
    row = 4
    
    if data_list and isinstance(data_list[0], dict):
        # Add headers
        headers = list(data_list[0].keys())
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.border = border
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Add data rows
        for data_row in data_list:
            row += 1
            for col, (key, value) in enumerate(data_row.items(), 1):
                cell = ws.cell(row=row, column=col)
                cell.value = str(value)
                cell.border = border
                cell.alignment = Alignment(wrap_text=True)
    
    # Adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Save to buffer
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
