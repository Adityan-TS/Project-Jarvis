import datetime
import os.path
import pickle

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.pickle.
SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/gmail.modify'
]

class CalendarManager:
    def __init__(self):
        self.creds = None
        self.service = None
        self.authenticate()

    def authenticate(self):
        """Authenticates the user and sets up the Google Calendar service."""
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                self.creds = pickle.load(token)
        
        # If there are no (valid) credentials available, let the user log in.
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    raise FileNotFoundError("credentials.json not found. Please follow the instructions to set up Google Calendar API.")
                flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                self.creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            with open('token.pickle', 'wb') as token:
                pickle.dump(self.creds, token)

        try:
            self.service = build('calendar', 'v3', credentials=self.creds)
        except HttpError as error:
            print(f'An error occurred: {error}')

    def get_service(self):
        """Refreshes credentials if needed and returns the Google Calendar service."""
        if self.creds and self.creds.expired and self.creds.refresh_token:
            try:
                self.creds.refresh(Request())
                with open('token.pickle', 'wb') as token:
                    pickle.dump(self.creds, token)
                # Re-build service with new creds
                self.service = build('calendar', 'v3', credentials=self.creds)
            except Exception as e:
                print(f"Token refresh failed: {e}")
                # Fallback to re-authentication if refresh fails
                self.authenticate()
        return self.service

    def get_events(self, date_str):
        """
        Gets events for a specific date (YYYY-MM-DD).
        """
        try:
            # Parse date string
            target_date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
            
            # Start of day
            start_of_day = datetime.datetime.combine(target_date, datetime.time.min).isoformat() + 'Z'
            # End of day
            end_of_day = datetime.datetime.combine(target_date, datetime.time.max).isoformat() + 'Z'

            events_result = self.service.events().list(
                calendarId='primary', 
                timeMin=start_of_day, 
                timeMax=end_of_day,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            return events_result.get('items', [])
        except Exception as e:
            print(f"Error fetching events: {e}")
            return []

    def create_event(self, summary, start_datetime, end_datetime=None):
        """Creates a new event on the primary calendar."""
        service = self.get_service()
        if not service: return None

        if not end_datetime:
            # Default to 1 hour event
            end_datetime = start_datetime + datetime.timedelta(hours=1)
            
        # Ensure ISO format without redundant Z if offset is present
        start_iso = start_datetime.isoformat()
        end_iso = end_datetime.isoformat()
        
        if '+' in start_iso: start_iso = start_iso.replace('Z', '')
        if '+' in end_iso: end_iso = end_iso.replace('Z', '')

        event = {
            'summary': summary,
            'start': {
                'dateTime': start_iso,
            },
            'end': {
                'dateTime': end_iso,
            },
        }

        try:
            event = service.events().insert(calendarId='primary', body=event).execute()
            return event
        except HttpError as error:
            print(f'An error occurred in create_event: {error}')
            return None

    def delete_event_by_name(self, summary, start_time=None, end_time=None):
        """Finds and deletes an event by its name within a time range."""
        service = self.get_service()
        if not service: return False

        events = self.get_upcoming_events(start_time=start_time, end_time=end_time, max_results=50)
        for event in events:
            if event['summary'].lower() == summary.lower():
                try:
                    service.events().delete(calendarId='primary', eventId=event['id']).execute()
                    return True
                except HttpError as error:
                    print(f'An error occurred: {error}')
                    return False
        return False

    def find_event_by_name(self, summary):
        """Searches for an event by name in the future."""
        events = self.get_upcoming_events(max_results=50)
        for event in events:
            if summary.lower() in event['summary'].lower():
                return event
        return None
