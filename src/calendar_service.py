"""Google Calendar integration service for Phase 4."""

import os
import pickle
from datetime import datetime, timedelta, date
from pathlib import Path

try:
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False


class CalendarService:
    """Manage Google Calendar integration."""

    SCOPES = ['https://www.googleapis.com/auth/calendar']

    def __init__(self, credentials_file='credentials.json', token_file='token.pickle'):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self.is_connected = False

    def authenticate(self):
        """OAuth 2.0 authentication flow."""
        if not GOOGLE_AVAILABLE:
            return False

        try:
            creds = None

            if os.path.exists(self.token_file):
                with open(self.token_file, 'rb') as token:
                    creds = pickle.load(token)

            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not os.path.exists(self.credentials_file):
                        return False
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, self.SCOPES)
                    creds = flow.run_local_server(port=0)

                with open(self.token_file, 'wb') as token:
                    pickle.dump(creds, token)

            self.service = build('calendar', 'v3', credentials=creds)
            self.is_connected = True
            return True
        except Exception:
            return False

    def list_calendars(self):
        """Get user's calendars."""
        if not self.is_connected:
            return []
        try:
            result = self.service.calendarList().list().execute()
            return result.get('items', [])
        except Exception:
            return []

    def create_event(self, task, calendar_id='primary'):
        """Create calendar event from task."""
        if not self.is_connected:
            return None

        try:
            start_datetime = datetime.combine(task.deadline, datetime.min.time())
            end_datetime = start_datetime + timedelta(minutes=task.estimated_minutes)

            event = {
                'summary': task.title,
                'description': task.description or '',
                'start': {
                    'dateTime': start_datetime.isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': end_datetime.isoformat(),
                    'timeZone': 'UTC',
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'notification', 'minutes': 30},
                    ],
                },
            }

            event = self.service.events().insert(
                calendarId=calendar_id, body=event).execute()
            return event.get('id')
        except Exception:
            return None

    def list_events(self, date_start, date_end, calendar_id='primary'):
        """Get events in date range."""
        if not self.is_connected:
            return []

        try:
            events_result = self.service.events().list(
                calendarId=calendar_id,
                timeMin=(datetime.combine(date_start, datetime.min.time()).isoformat() + 'Z'),
                timeMax=(datetime.combine(date_end, datetime.max.time()).isoformat() + 'Z'),
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            return events_result.get('items', [])
        except Exception:
            return []

    def delete_event(self, event_id, calendar_id='primary'):
        """Delete calendar event."""
        if not self.is_connected:
            return False

        try:
            self.service.events().delete(
                calendarId=calendar_id, eventId=event_id).execute()
            return True
        except Exception:
            return False
