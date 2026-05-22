import os.path
import pickle
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Combined scopes for Calendar and Gmail
# calendar: read/write
# gmail.modify: read, update, but not delete
SCOPES = [
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/gmail.modify'
]

class GmailManager:
    def __init__(self, credentials_path='credentials.json', token_path='token.pickle'):
        self.creds = None
        self.service = None
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.authenticate()

    def authenticate(self):
        """Authenticates the user and sets up the Gmail service."""
        if os.path.exists(self.token_path):
            with open(self.token_path, 'rb') as token:
                self.creds = pickle.load(token)
        
        # If there are no (valid) credentials available, let the user log in.
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                try:
                    self.creds.refresh(Request())
                except Exception:
                    # If refresh fails, re-auth
                    self._run_flow()
            else:
                self._run_flow()
            
            # Save the credentials for the next run
            with open(self.token_path, 'wb') as token:
                pickle.dump(self.creds, token)

        try:
            self.service = build('gmail', 'v1', credentials=self.creds)
        except HttpError as error:
            print(f'An error occurred during Gmail service build: {error}')

    def _run_flow(self):
        if not os.path.exists(self.credentials_path):
            raise FileNotFoundError(f"{self.credentials_path} not found. Please provide Google API credentials.")
        flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, SCOPES)
        self.creds = flow.run_local_server(port=0)

    def get_service(self):
        """Returns the Gmail service, refreshing credentials if necessary."""
        if self.creds and self.creds.expired and self.creds.refresh_token:
            try:
                self.creds.refresh(Request())
                with open(self.token_path, 'wb') as token:
                    pickle.dump(self.creds, token)
                self.service = build('gmail', 'v1', credentials=self.creds)
            except Exception as e:
                print(f"Gmail token refresh failed: {e}")
                self.authenticate()
        return self.service

    def get_unread_emails(self, max_results=5):
        """Fetches the latest unread emails from the inbox."""
        service = self.get_service()
        if not service: return []

        try:
            # Query for unread messages in the inbox
            results = service.users().messages().list(
                userId='me', 
                q='is:unread label:INBOX',
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            email_data = []

            for msg in messages:
                msg_detail = service.users().messages().get(userId='me', id=msg['id']).execute()
                headers = msg_detail.get('payload', {}).get('headers', [])
                
                subject = "No Subject"
                sender = "Unknown Sender"
                for header in headers:
                    if header['name'] == 'Subject':
                        subject = header['value']
                    if header['name'] == 'From':
                        sender = header['value']
                
                email_data.append({
                    'id': msg['id'],
                    'subject': subject,
                    'from': sender,
                    'snippet': msg_detail.get('snippet', '')
                })
            
            return email_data
        except HttpError as error:
            print(f'An error occurred in get_unread_emails: {error}')
            return []

    def mark_as_read(self, message_id):
        """Removes the 'UNREAD' label from a specific message."""
        service = self.get_service()
        if not service: return False

        try:
            service.users().messages().batchModify(
                userId='me',
                body={
                    'ids': [message_id],
                    'removeLabelIds': ['UNREAD']
                }
            ).execute()
            return True
        except HttpError as error:
            print(f'An error occurred in mark_as_read: {error}')
            return False
