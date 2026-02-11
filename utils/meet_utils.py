# meet_utils.py
import datetime
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/calendar.events']

def create_google_meet(meeting_date: str, attendee_email: str) -> str:
    """
    Create a Google Calendar event with a Google Meet link.
    meeting_date: string in 'YYYY-MM-DD' format
    attendee_email: email to invite
    Returns the Google Meet link
    """

    # OAuth flow
    flow = InstalledAppFlow.from_client_secrets_file(r"C:\Users\Administrator\Desktop\Partner_assiatnt_latest\utils\credentials1.json", SCOPES)
    creds = flow.run_local_server(port=0)

    service = build('calendar', 'v3', credentials=creds)

    start_datetime = datetime.datetime.strptime(meeting_date, "%Y-%m-%d")
    end_datetime = start_datetime + datetime.timedelta(minutes=30)

    event = {
        'summary': 'IPP Chatbot Meeting',
        'description': 'Meeting scheduled via Partner Assistant',
        'start': {
            'dateTime': start_datetime.isoformat(),
            'timeZone': 'Asia/Kolkata',  # change to your timezone
        },
        'end': {
            'dateTime': end_datetime.isoformat(),
            'timeZone': 'Asia/Kolkata',
        },
        'attendees': [
            {'email': attendee_email},
        ],
        'conferenceData': {
            'createRequest': {
                'requestId': 'some-random-id-123',
                'conferenceSolutionKey': {'type': 'hangoutsMeet'},
            }
        },
    }

    created_event = service.events().insert(
        calendarId='primary',
        body=event,
        conferenceDataVersion=1
    ).execute()

    meet_link = created_event['conferenceData']['entryPoints'][0]['uri']
    return meet_link
