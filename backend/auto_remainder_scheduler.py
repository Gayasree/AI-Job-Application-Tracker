import pandas as pd
from datetime import datetime, timedelta
from routes.email_service import EmailService
from apscheduler.schedulers.background import BackgroundScheduler
import pytz

# Path to your CSV file
CSV_FILE = "routes/applications.csv"

# Initialize email service
email_service = EmailService()

# Function: Check for upcoming rounds and send reminder emails
def send_reminder_emails():
    print("🔍 Checking for upcoming interview rounds...")
    try:
        df = pd.read_csv(CSV_FILE, header=None, skiprows=1)
        today = datetime.now(pytz.UTC).date()
        tomorrow = today + timedelta(days=1)
        
        # Check if there are any future interviews
        has_future_interviews = False

        for _, row in df.iterrows():
            try:
                # CSV data: id,user_id,name,company,role,email,applied_date,rounds,status,created_at
                applicant_name = row[2]  # name
                company = row[3]         # company
                role = row[4]            # role
                email = row[5]           # email
                rounds_str = row[7]      # rounds

                # Parse rounds from CSV (like "Aptitude (2025-11-12T00:00:00+00:00); Technical (...)")
                if pd.notna(rounds_str) and rounds_str:
                    round_parts = rounds_str.split('; ')
                    for part in round_parts:
                        if '(' in part and ')' in part:
                            round_name = part.split('(')[0].strip()
                            round_date_str = part.split('(')[1].replace(')', '').strip()
                            round_date = datetime.fromisoformat(round_date_str).date()

                            # Check if the round is tomorrow
                            if round_date == tomorrow:
                                subject = f"Reminder: Your {round_name} round is tomorrow ({round_date})!"
                                body = f"""Hi {applicant_name},

This is a reminder that your **{round_name}** round for the **{role}** position at **{company}**
is scheduled for **{round_date}**.

Please be prepared and all the best!

– Job Application Tracker AI
"""
                                success, msg = email_service.send_email(email, subject, body)
                                print(f"📧 Sent to {email} ({round_name}) -> {msg}")
                            
                            # Check if there are future interviews
                            elif round_date > today:
                                has_future_interviews = True

            except Exception as e:
                print(f"⚠️ Error processing record: {e}")

        # Stop scheduler if no future interviews
        if not has_future_interviews:
            print("✅ No more future interviews. Stopping scheduler.")
            return "stop_scheduler"
            
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")

# Create and start a scheduler
def start_scheduler():
    scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
    
    def job_wrapper():
        result = send_reminder_emails()
        if result == "stop_scheduler":
            scheduler.shutdown()
            print("🛑 Scheduler stopped - no more interviews.")
    
    # Run every day at 9 AM
    scheduler.add_job(job_wrapper, "cron", hour=9, minute=0)
    scheduler.start()
    print("⏰ Automatic Reminder Scheduler started. Runs daily at 9:00 AM (IST).")

# Run immediately when the script starts
if __name__ == "__main__":
    start_scheduler()

    # Keep the program alive
    while True:
        pass