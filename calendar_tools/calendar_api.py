import datetime
import os.path
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from config import SCOPES


def get_calendar_service():

    creds = None

    # Load existing token
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    # If no valid credentials, login again
    if not creds or not creds.valid:

        flow = InstalledAppFlow.from_client_secrets_file(
            'credentials/google_credentials.json', SCOPES)

        creds = flow.run_local_server(port=0)

        # Save token
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    service = build('calendar', 'v3', credentials=creds)

    return service


# 🔥 CREATE EVENT FUNCTION (FINAL FIXED)
def create_event(title, start_time, end_time):

    service = get_calendar_service()

    event = {
        'summary': title,
        'start': {
            'dateTime': start_time,
            'timeZone': 'Asia/Kolkata'
        },
        'end': {
            'dateTime': end_time,
            'timeZone': 'Asia/Kolkata'
        },
    }

    created_event = service.events().insert(
        calendarId='primary',
        body=event
    ).execute()

    return "✅ Event Created Successfully"
def delete_event(event_id):
    service = get_calendar_service()
    service.events().delete(
        calendarId='primary',
        eventId=event_id
    ).execute()
    return "Event deleted successfully ✅"