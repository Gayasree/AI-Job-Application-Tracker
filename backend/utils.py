from apscheduler.schedulers.background import BackgroundScheduler
from database import db
from datetime import datetime, timezone

# Initialize background scheduler
scheduler = BackgroundScheduler()
scheduler.start()

def send_email_to_user(user_id, body):
    """
    Mock function to send an email to a user.
    In production, integrate with SMTP or email service.
    """
    user = db.users.find_one({"_id": user_id})
    if not user:
        print(f"User with ID {user_id} not found!")
        return False

    # For now, just print email content
    print(f"Email to {user['email']}: {body}")
    return True

def schedule_reminder(user_id, company, round_name, when):
    """
    Schedule an interview reminder for the user.
    If the scheduled time is in the past, the email is sent immediately.
    """
    try:
        # Ensure we have a datetime object
        if isinstance(when, str):
            when = datetime.fromisoformat(when.replace('Z', '+00:00'))
        
        # Ensure timezone-aware comparison
        now = datetime.now(timezone.utc)
        
        # Handle both timezone-aware and naive datetimes
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        
        print(f"  DEBUG: now={now}, when={when}, tzinfo(now)={now.tzinfo}, tzinfo(when)={when.tzinfo}")
        
        if when < now:
            send_email_to_user(user_id, f"Reminder: {company} - {round_name} soon.")
            return

        job_id = f"{user_id}-{company}-{round_name}-{when.timestamp()}"

        def job_func():
            send_email_to_user(user_id, f"Reminder: Interview '{round_name}' at {company} is tomorrow.")

        # Add job to scheduler
        scheduler.add_job(job_func, 'date', run_date=when, id=job_id)
    except Exception as e:
        print(f"  ⚠ Error in schedule_reminder: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
