# Admin/views/export_views.py
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from datetime import datetime, timedelta
import csv
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO
from django.db.models import Count, Q  # Add Q import
from ..models import User, Pet, Adoption_Applicaiton, AuditLog, Adoption_Review
from ..utils import log_audit

def export_pet_pdf(request):
    """Export pet inventory to PDF"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Only admin can export reports
    if user.role.role_id != 3:
        return redirect('admin_dashboard')
    
    # Get all pets
    pets = Pet.objects.select_related('user').prefetch_related('traits').all()
    
    # Create PDF
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    
    # Set up PDF
    width, height = letter
    
    # Title
    pdf.setTitle("Pet Inventory Report")
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(1 * inch, height - 1 * inch, "Pet Adoption System - Pet Inventory Report")
    
    # Subtitle
    pdf.setFont("Helvetica", 12)
    pdf.drawString(1 * inch, height - 1.25 * inch, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    pdf.drawString(1 * inch, height - 1.5 * inch, f"Total Pets: {pets.count()}")
    
    # Table data
    data = [['ID', 'Name', 'Species', 'Breed', 'Age', 'Status', 'Registered Date', 'Registered By']]
    
    for pet in pets:
        data.append([
            str(pet.pet_id),
            pet.pet_name,
            pet.pet_species,
            pet.pet_breed,
            str(pet.pet_age),
            pet.pet_status.title(),
            pet.registered_at.strftime("%Y-%m-%d") if pet.registered_at else "N/A",
            pet.user.username if pet.user else "Unknown"
        ])
    
    # Create table
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    # Draw table
    table.wrapOn(pdf, width - 2 * inch, height)
    table.drawOn(pdf, 1 * inch, height - 3 * inch)
    
    # Summary
    pdf.setFont("Helvetica", 10)
    pdf.drawString(1 * inch, 1 * inch, f"Available Pets: {pets.filter(pet_status='available').count()}")
    pdf.drawString(4 * inch, 1 * inch, f"Adopted Pets: {pets.filter(pet_status='adopted').count()}")
    
    # Save PDF
    pdf.showPage()
    pdf.save()
    
    # Get PDF value
    buffer.seek(0)
    
    # Log this action
    log_audit(user, "Export PDF", f"Exported pet inventory PDF with {pets.count()} records", request)
    
    # Create response
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="pet_inventory_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    
    return response

# Add to export_views.py after export_pet_pdf function

def export_adoption_pdf(request):
    """Export adoption report to PDF"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Only admin can export reports
    if user.role.role_id != 3:
        return redirect('admin_dashboard')
    
    # Get filter parameters
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    # Start with all adoption applications
    applications = Adoption_Applicaiton.objects.select_related('user', 'pet').all()
    
    # Apply filters
    if date_from:
        applications = applications.filter(application_date__gte=date_from)
    if date_to:
        applications = applications.filter(application_date__lte=date_to)
    
    # Create PDF
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    
    # Set up PDF
    width, height = letter
    
    # Title
    pdf.setTitle("Adoption Report")
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(1 * inch, height - 1 * inch, "Pet Adoption System - Adoption Applications Report")
    
    # Subtitle
    pdf.setFont("Helvetica", 12)
    pdf.drawString(1 * inch, height - 1.25 * inch, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Filter info
    y_pos = height - 1.5 * inch
    pdf.drawString(1 * inch, y_pos, f"Total Applications: {applications.count()}")
    
    if date_from or date_to:
        y_pos -= 0.25 * inch
        filter_text = "Filters: "
        if date_from:
            filter_text += f"From {date_from} "
        if date_to:
            filter_text += f"To {date_to}"
        pdf.drawString(1 * inch, y_pos, filter_text)
    
    # Table data
    data = [['ID', 'Applicant', 'Pet', 'Status', 'Applied Date', 'Last Updated']]
    
    for app in applications:
        data.append([
            str(app.application_id),
            app.user.username if app.user else "Unknown",
            app.pet.pet_name if app.pet else "Unknown",
            app.application_status.title(),
            app.application_date.strftime("%Y-%m-%d") if app.application_date else "N/A",
            app.updated_at.strftime("%Y-%m-%d") if app.updated_at else "N/A"
        ])
    
    # Create table
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
    ]))
    
    # Draw table
    table.wrapOn(pdf, width - 2 * inch, height)
    table.drawOn(pdf, 0.5 * inch, height - 3 * inch)
    
    # Summary statistics
    pdf.setFont("Helvetica", 10)
    summary_y = 1 * inch
    
    status_counts = applications.values('application_status').annotate(count=Count('application_status'))
    for stat in status_counts:
        pdf.drawString(1 * inch, summary_y, f"{stat['application_status'].title()}: {stat['count']}")
        summary_y -= 0.2 * inch
    
    # Save PDF
    pdf.showPage()
    pdf.save()
    
    # Get PDF value
    buffer.seek(0)
    
    # Log this action
    log_audit(user, "Export PDF", f"Exported adoption report PDF with {applications.count()} records", request)
    
    # Create response
    response = HttpResponse(buffer, content_type='application/pdf')
    filename = f"adoption_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response


def export_audit_pdf(request):
    """Export audit trail to PDF"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Only admin can export reports
    if user.role.role_id != 3:
        return redirect('admin_dashboard')
    
    # Get filter parameters
    action_filter = request.GET.get('action')
    user_filter = request.GET.get('user')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    # Start with all audit logs
    logs = AuditLog.objects.select_related('user').all()
    
    # Apply filters
    if action_filter:
        logs = logs.filter(action__icontains=action_filter)
    if user_filter:
        logs = logs.filter(
            Q(user__username__icontains=user_filter) |
            Q(user__first_name__icontains=user_filter) |
            Q(user__last_name__icontains=user_filter)
        )
    if date_from:
        logs = logs.filter(timestamp__gte=date_from)
    if date_to:
        logs = logs.filter(timestamp__lte=date_to)
    
    # Create PDF
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    
    # Set up PDF
    width, height = letter
    
    # Title
    pdf.setTitle("Audit Trail Report")
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(1 * inch, height - 1 * inch, "Pet Adoption System - Audit Trail Report")
    
    # Subtitle
    pdf.setFont("Helvetica", 12)
    pdf.drawString(1 * inch, height - 1.25 * inch, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    pdf.drawString(1 * inch, height - 1.5 * inch, f"Total Logs: {logs.count()}")
    
    # Filter info
    y_pos = height - 1.75 * inch
    if action_filter or user_filter or date_from or date_to:
        pdf.drawString(1 * inch, y_pos, "Filters Applied:")
        y_pos -= 0.2 * inch
        
        if action_filter:
            pdf.drawString(1.2 * inch, y_pos, f"Action contains: {action_filter}")
            y_pos -= 0.2 * inch
        if user_filter:
            pdf.drawString(1.2 * inch, y_pos, f"User contains: {user_filter}")
            y_pos -= 0.2 * inch
        if date_from:
            pdf.drawString(1.2 * inch, y_pos, f"From: {date_from}")
            y_pos -= 0.2 * inch
        if date_to:
            pdf.drawString(1.2 * inch, y_pos, f"To: {date_to}")
            y_pos -= 0.2 * inch
    
    # Table data - use smaller font for more data
    data = [['ID', 'User', 'Action', 'Details', 'Timestamp', 'IP Address']]
    
    for log in logs[:100]:  # Limit to 100 records for PDF readability
        details = log.details[:50] + "..." if len(log.details) > 50 else log.details
        data.append([
            str(log.id),
            log.user.username if log.user else "System",
            log.action[:30],
            details,
            log.timestamp.strftime("%Y-%m-%d %H:%M"),
            log.ip_address or "N/A"
        ])
    
    # Create table
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 8),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 7),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    
    # Draw table
    table.wrapOn(pdf, width - 1 * inch, height)
    table.drawOn(pdf, 0.5 * inch, height - (y_pos - 0.5 * inch))
    
    # Note if more records exist
    if logs.count() > 100:
        pdf.setFont("Helvetica", 8)
        pdf.drawString(1 * inch, 0.5 * inch, 
                      f"Note: Showing first 100 of {logs.count()} records. Use CSV export for complete dataset.")
    
    # Save PDF
    pdf.showPage()
    pdf.save()
    
    # Get PDF value
    buffer.seek(0)
    
    # Log this action
    log_audit(user, "Export PDF", f"Exported audit trail PDF with {logs.count()} records", request)
    
    # Create response
    response = HttpResponse(buffer, content_type='application/pdf')
    filename = f"audit_trail_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response


def export_adoption_report(request):
    """Export adoption report to CSV"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Only admin can export reports
    if user.role.role_id != 3:
        return redirect('admin_dashboard')
    
    # Get all adoption applications
    applications = Adoption_Applicaiton.objects.select_related('user', 'pet').all()
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="adoption_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
    
    writer = csv.writer(response)
    # Write header
    writer.writerow(['Application ID', 'Applicant Username', 'Applicant Email', 'Pet Name', 
                    'Pet Species', 'Pet Breed', 'Application Status', 'Application Date', 
                    'Last Updated', 'Notes'])
    
    # Write data
    for app in applications:
        writer.writerow([
            app.application_id,
            app.user.username if app.user else '',
            app.user.email if app.user else '',
            app.pet.pet_name if app.pet else '',
            app.pet.pet_species if app.pet else '',
            app.pet.pet_breed if app.pet else '',
            app.application_status,
            app.application_date.strftime("%Y-%m-%d") if app.application_date else '',
            app.updated_at.strftime("%Y-%m-%d %H:%M:%S") if app.updated_at else '',
            app.notes or ''
        ])
    
    # Log this action
    log_audit(user, "Export CSV", f"Exported adoption report CSV with {applications.count()} records", request)
    
    return response


def export_logs(request):
    """Export audit logs to CSV"""
    user_id = request.session.get('user_id')
    
    if not user_id:
        return redirect('login')
    
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('login')
    
    # Only admin can export reports
    if user.role.role_id != 3:
        return redirect('admin_dashboard')
    
    # Get all audit logs
    logs = AuditLog.objects.select_related('user').all()
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="audit_logs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
    
    writer = csv.writer(response)
    # Write header
    writer.writerow(['Log ID', 'User ID', 'Username', 'User Full Name', 'Action', 
                    'Details', 'Timestamp', 'IP Address'])
    
    # Write data
    for log in logs:
        writer.writerow([
            log.id,
            log.user.id if log.user else '',
            log.user.username if log.user else 'System',
            f"{log.user.first_name} {log.user.last_name}" if log.user and log.user.first_name else '',
            log.action,
            log.details,
            log.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            log.ip_address or ''
        ])
    
    # Log this action
    log_audit(user, "Export CSV", f"Exported audit logs CSV with {logs.count()} records", request)
    
    return response