from utils.meet_utils import create_google_meet

# Example: schedule a meeting for tomorrow
from datetime import date, timedelta
meeting_date = (date.today() + timedelta(days=1)).strftime("%Y-%m-%d")
attendee_email = "rahul9827193441@gmail.com"

link = create_google_meet(meeting_date, attendee_email)
print("Google Meet link:", link)
