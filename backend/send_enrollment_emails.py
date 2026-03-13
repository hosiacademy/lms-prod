#!/usr/bin/env python
"""
Send enrollment confirmation emails to Sam and Richard
For both Learnership and Masterclass enrollments
"""

import os
import sys
import django
import smtplib
import json
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
sys.path.insert(0, '/home/tk/lms-prod/backend')
django.setup()

from django.db import connection
from django.conf import settings
from decouple import config

# SMTP Configuration
SMTP_HOST = 'smtp.gmail.com'
SMTP_PORT = 587
SMTP_USER = 'mazandotakawira@gmail.com'
SMTP_PASSWORD = 'ovfynrpdqxewrpzo'
FROM_EMAIL = 'Hosi Academy <mazandotakawira@gmail.com>'

def send_email(to_email, subject, html_content, text_content):
    """Send email via SMTP"""
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = FROM_EMAIL
        msg['To'] = to_email
        
        # Attach text and HTML versions
        part_text = MIMEText(text_content, 'plain')
        part_html = MIMEText(html_content, 'html')
        msg.attach(part_text)
        msg.attach(part_html)
        
        # Connect and send
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.sendmail(FROM_EMAIL, [to_email], msg.as_string())
        server.quit()
        
        print(f"✓ Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"✗ Email failed to {to_email}: {e}")
        return False

def get_enrollment_data():
    """Get enrollment data for Sam and Richard"""
    with connection.cursor() as cursor:
        cursor.execute('''
            SELECT 
                e.id,
                e.enrollment_type,
                e.enrollment_code,
                e.learner_full_name,
                e.learner_email,
                e.student_id,
                e.total_amount,
                e.currency,
                e.enrolled_at,
                e.enrollment_data,
                instr.first_name || ' ' || instr.last_name as instructor_name,
                instr.email as instructor_email
            FROM enrollments e
            JOIN users instr ON e.instructor_id = instr.id
            WHERE e.student_id IN (89, 90)
            ORDER BY e.student_id, e.id
        ''')
        
        enrollments = []
        for row in cursor.fetchall():
            enrollments.append({
                'id': row[0],
                'type': row[1],
                'code': row[2],
                'name': row[3],
                'email': row[4],
                'student_id': row[5],
                'amount': row[6],
                'currency': row[7],
                'enrolled_at': row[8],
                'data': row[9],
                'instructor_name': row[10],
                'instructor_email': row[11],
            })
        return enrollments

def create_enrollment_email(student_name, enrollment):
    """Create enrollment confirmation email content"""
    
    program_type = enrollment['type'].title()
    code = enrollment['code']
    amount = f"{enrollment['currency']} {enrollment['amount']}"
    enrolled_date = enrollment['enrolled_at'].strftime('%B %d, %Y')
    instructor = enrollment['instructor_name']
    
    # Get program details from enrollment_data (JSON string)
    data = enrollment['data']
    if isinstance(data, str):
        data = json.loads(data)
    
    if enrollment['type'] == 'learnership':
        program_name = "AI Developer / Machine Learning Engineer Learnership"
        start_info = "Start date will be communicated separately"
    else:
        program_name = "AI+ Developer™ - Nairobi, Kenya"
        start_info = "Start date will be communicated separately"
    
    subject = f"🎉 Enrollment Confirmed: {program_name}"
    
    # Logo and branding
    LOGO_URL = "https://www.hosiacademy.africa/logo.png"  # Update with your actual logo URL
    APP_URL = "https://www.hosiacademy.africa/"
    STUDENT_PORTAL = "https://www.hosiacademy.africa/student/dashboard"
    
    text_content = f"""
Dear {student_name},

Your enrollment in the following program has been confirmed:

PROGRAM DETAILS:
================
Title: {program_name}
Instructor: {instructor}
{start_info}

ENROLLMENT DETAILS:
==================
Enrollment Code: {code}
Status: Enrolled
Payment: Confirmed ({amount})

NEXT STEPS:
==========
1. You will receive pre-program materials via email
2. Join our student portal at https://hosiacademy.com
3. Prepare your questions and case studies for interactive sessions

For any queries, contact us at:
Email: academy@hosiacademy.com

Welcome to Hosi Academy!

Best regards,
Hosi Academy Team
"""
    
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #333; background-color: #f4f4f4; margin: 0; padding: 0; }}
        .container {{ max-width: 650px; margin: 30px auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 40px 30px; text-align: center; }}
        .logo {{ max-width: 200px; height: auto; margin-bottom: 20px; background: white; padding: 15px; border-radius: 8px; }}
        .header h1 {{ margin: 15px 0 5px 0; font-size: 28px; font-weight: 600; }}
        .header p {{ margin: 0; opacity: 0.95; font-size: 16px; }}
        .content {{ padding: 40px 35px; background: #ffffff; }}
        .greeting {{ font-size: 18px; color: #333; margin-bottom: 20px; }}
        .section {{ margin-bottom: 30px; }}
        .section-title {{ color: #667eea; font-size: 16px; font-weight: 600; border-bottom: 2px solid #667eea; padding-bottom: 8px; margin-bottom: 15px; }}
        .detail-row {{ margin: 12px 0; font-size: 15px; }}
        .label {{ font-weight: 600; color: #555; display: inline-block; min-width: 140px; }}
        .highlight {{ background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%); padding: 20px; border-left: 5px solid #667eea; border-radius: 8px; margin: 20px 0; }}
        .status-badge {{ display: inline-block; background: #48bb78; color: white; padding: 6px 16px; border-radius: 20px; font-size: 13px; font-weight: 600; margin-left: 10px; }}
        .btn {{ display: inline-block; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white !important; padding: 14px 35px; text-decoration: none; border-radius: 8px; margin-top: 20px; font-weight: 600; font-size: 16px; box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4); transition: transform 0.2s; }}
        .btn:hover {{ transform: translateY(-2px); box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5); }}
        .footer {{ background: #f8f9fa; text-align: center; padding: 30px; border-top: 1px solid #e9ecef; color: #6c757d; font-size: 14px; }}
        .footer a {{ color: #667eea; text-decoration: none; }}
        .social-links {{ margin-top: 15px; }}
        .social-links a {{ display: inline-block; margin: 0 8px; color: #667eea; font-size: 18px; }}
        .divider {{ height: 1px; background: linear-gradient(to right, transparent, #e9ecef, transparent); margin: 25px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <a href="{APP_URL}" target="_blank">
                <img src="{LOGO_URL}" alt="Hosi Academy" class="logo" />
            </a>
            <h1>🎉 Enrollment Confirmed!</h1>
            <p>Welcome to Hosi Academy - Empowering Africa's Future</p>
        </div>
        
        <div class="content">
            <p class="greeting">Dear <strong>{student_name}</strong>,</p>
            <p style="font-size: 16px; line-height: 1.8;">Your enrollment in the following program has been confirmed. We're excited to have you join our learning community!</p>
            
            <div class="section">
                <div class="section-title">📚 PROGRAM DETAILS</div>
                <div class="detail-row"><span class="label">Program:</span> {program_name}</div>
                <div class="detail-row"><span class="label">Instructor:</span> {instructor}</div>
                <div class="detail-row"><span class="label">Start Date:</span> {start_info}</div>
            </div>
            
            <div class="divider"></div>
            
            <div class="section">
                <div class="section-title">📋 ENROLLMENT DETAILS</div>
                <div class="highlight">
                    <div class="detail-row"><span class="label">Enrollment Code:</span> <strong style="color: #667eea; font-size: 16px;">{code}</strong></div>
                    <div class="detail-row"><span class="label">Status:</span> <span class="status-badge">✓ ENROLLED</span></div>
                    <div class="detail-row"><span class="label">Payment:</span> Confirmed ({amount})</div>
                    <div class="detail-row"><span class="label">Enrolled:</span> {enrolled_date}</div>
                </div>
            </div>
            
            <div class="divider"></div>
            
            <div class="section">
                <div class="section-title">🚀 NEXT STEPS</div>
                <ol style="line-height: 2; font-size: 15px;">
                    <li>You will receive pre-program materials via email within 48 hours</li>
                    <li>Access your student portal to view course materials and updates</li>
                    <li>Join our WhatsApp community for real-time announcements</li>
                    <li>Prepare your questions and case studies for interactive sessions</li>
                </ol>
            </div>
            
            <div style="text-align: center;">
                <a href="{STUDENT_PORTAL}" class="btn" target="_blank">🎓 Access Student Portal</a>
                <br/><br/>
                <a href="{APP_URL}" style="color: #667eea; text-decoration: none; font-size: 14px;">🌐 Visit www.hosiacademy.africa</a>
            </div>
            
            <div class="divider"></div>
            
            <div class="section">
                <div class="section-title">📞 NEED HELP?</div>
                <p style="font-size: 15px; line-height: 1.8;">
                    Our support team is here to help! Contact us at:<br/>
                    <strong>Email:</strong> <a href="mailto:academy@hosiacademy.com" style="color: #667eea;">academy@hosiacademy.com</a><br/>
                    <strong>Phone:</strong> +27 11 234 5678<br/>
                    <strong>Hours:</strong> Monday - Friday, 8:00 AM - 5:00 PM (SAST)
                </p>
            </div>
            
            <p style="margin-top: 30px; font-size: 16px;">Welcome to the Hosi Academy family!</p>
            <p>Best regards,<br><strong style="color: #667eea;">The Hosi Academy Team</strong></p>
        </div>
        
        <div class="footer">
            <p><strong>Hosi Academy</strong> - Transforming Lives Through Education</p>
            <p>📍 Africa's Premier Online Learning Platform</p>
            <p style="margin-top: 15px;">
                <a href="{APP_URL}" target="_blank">Website</a> | 
                <a href="{STUDENT_PORTAL}" target="_blank">Student Portal</a> | 
                <a href="mailto:academy@hosiacademy.com">Contact Us</a>
            </p>
            <div class="social-links">
                <a href="#">📘 Facebook</a>
                <a href="#">🐦 Twitter</a>
                <a href="#">💼 LinkedIn</a>
                <a href="#">📷 Instagram</a>
            </div>
            <p style="margin-top: 20px; font-size: 12px; color: #adb5bd;">
                © 2026 Hosi Academy. All rights reserved.<br/>
                This email was sent to {enrollment['email']} regarding your enrollment.
            </p>
        </div>
    </div>
</body>
</html>
"""
    
    return subject, html_content, text_content

def main():
    print("\n" + "="*70)
    print("SENDING ENROLLMENT CONFIRMATION EMAILS")
    print("="*70)
    
    print(f"\nSMTP Host: {SMTP_HOST}:{SMTP_PORT}")
    print(f"From: {FROM_EMAIL}")
    
    # Test SMTP connection first
    print("\nTesting SMTP connection...")
    try:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        print("✓ SMTP connection successful!")
        server.quit()
    except Exception as e:
        print(f"✗ SMTP connection failed: {e}")
        print("\nPlease check your SMTP credentials in .env file")
        return
    
    # Get enrollments
    enrollments = get_enrollment_data()
    print(f"\nFound {len(enrollments)} enrollments to send emails for")
    
    # Group by student
    students = {}
    for enf in enrollments:
        email = enf['email']
        if email not in students:
            students[email] = {
                'name': enf['name'],
                'enrollments': []
            }
        students[email]['enrollments'].append(enf)
    
    # Send emails
    sent_count = 0
    for email, student_data in students.items():
        print(f"\n--- Sending to {student_data['name']} ({email}) ---")
        
        # Send one email per enrollment
        for enrollment in student_data['enrollments']:
            program_type = enrollment['type'].title()
            subject, html, text = create_enrollment_email(student_data['name'], enrollment)
            subject = f"[{program_type}] {subject}"
            
            if send_email(email, subject, html, text):
                sent_count += 1
    
    print("\n" + "="*70)
    print(f"Email sending complete: {sent_count} emails sent")
    print("="*70 + "\n")

if __name__ == '__main__':
    main()
