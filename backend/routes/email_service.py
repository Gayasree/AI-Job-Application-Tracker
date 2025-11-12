import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import pandas as pd
from datetime import datetime

load_dotenv()

class EmailService:
    def __init__(self):
        self.email_address = os.getenv('EMAIL_ADDRESS')
        self.email_password = os.getenv('EMAIL_PASSWORD')
        self.smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        
    def send_email(self, to_email, subject, body, is_html=False):
        """Send email to a single recipient"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'html' if is_html else 'plain'))
            
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            server.starttls()
            server.login(self.email_address, self.email_password)
            server.send_message(msg)
            server.quit()
            
            return True, "Email sent successfully"
        except Exception as e:
            return False, str(e)
    
    def get_application_confirmation_template(self, applicant_name, company, role, rounds):
        """Generate application confirmation email template"""
        rounds_list = ""
        for round_info in rounds:
            rounds_list += f"• {round_info['name']}: {round_info['date'][:10]}\n"
        
        subject = f"Application Confirmation - {role} at {company}"
        
        body = f"""Dear {applicant_name},

Thank you for applying for the {role} position at {company}!

We have successfully received your application and it is currently under review.

Your scheduled interview rounds:
{rounds_list}

We will keep you updated on the progress of your application. Please make sure to prepare for your upcoming rounds.

Best regards,
Job Application Tracker Team
"""
        return subject, body
    
    def get_status_update_template(self, applicant_name, company, role, status):
        """Generate status update email template"""
        subject = f"Application Status Update - {role} at {company}"
        
        status_messages = {
            'applied': 'Your application has been submitted and is under review.',
            'screening': 'Your application has passed initial screening.',
            'interview': 'You have been selected for the interview process.',
            'selected': 'Congratulations! You have been selected for the position.',
            'rejected': 'Thank you for your interest. Unfortunately, we will not be moving forward with your application at this time.'
        }
        
        status_message = status_messages.get(status.lower(), f'Your application status has been updated to: {status}')
        
        body = f"""Dear {applicant_name},

We wanted to update you on the status of your application for the {role} position at {company}.

Status Update: {status_message}

Thank you for your continued interest in our company.

Best regards,
Job Application Tracker Team
"""
        return subject, body

    def send_bulk_emails_from_csv(self, csv_file_path, email_type='confirmation'):
        """Send emails to all applicants in the CSV file"""
        try:
            df = pd.read_csv(csv_file_path, header=None, skiprows=1)
            results = []
            
            for _, row in df.iterrows():
                try:
                    # CSV data: id,user_id,name,company,role,email,applied_date,rounds,status,created_at
                    applicant_name = row[2]  # name
                    company = row[3]         # company
                    role = row[4]            # role
                    email = row[5]           # email
                    status = row[8]          # status
                    
                    # Parse rounds from the CSV format
                    rounds_str = row[7]      # rounds
                    rounds = []
                    if pd.notna(rounds_str) and rounds_str:
                        round_parts = rounds_str.split('; ')
                        for part in round_parts:
                            if '(' in part and ')' in part:
                                name = part.split('(')[0].strip()
                                date = part.split('(')[1].replace(')', '').strip()
                                rounds.append({'name': name, 'date': date})
                    
                    if email_type == 'confirmation':
                        subject, body = self.get_application_confirmation_template(
                            applicant_name, company, role, rounds
                        )
                    else:  # status_update
                        subject, body = self.get_status_update_template(
                            applicant_name, company, role, status
                        )
                    
                    success, message = self.send_email(email, subject, body)
                    
                    results.append({
                        'email': email,
                        'name': applicant_name,
                        'success': success,
                        'message': message
                    })
                    
                except Exception as e:
                    results.append({
                        'email': row.get('email', 'Unknown'),
                        'name': row.get('name', 'Unknown'),
                        'success': False,
                        'message': str(e)
                    })
            
            return results
            
        except Exception as e:
            return [{'error': f'Failed to process CSV file: {str(e)}'}]