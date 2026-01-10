import logging
from livekit.agents import function_tool, RunContext
import requests
from langchain_community.tools import DuckDuckGoSearchRun
import os
import smtplib
from email.mime.multipart import MIMEMultipart  
from email.mime.text import MIMEText
from typing import Optional, List
from mem0 import AsyncMemoryClient
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import json

@function_tool()
async def get_weather(
    context: RunContext,  # type: ignore
    city: str) -> str:
    """
    Get the current weather for a given city.
    """
    try:
        response = requests.get(
            f"https://wttr.in/{city}?format=3")
        if response.status_code == 200:
            logging.info(f"Weather for {city}: {response.text.strip()}")
            return response.text.strip()   
        else:
            logging.error(f"Failed to get weather for {city}: {response.status_code}")
            return f"Could not retrieve weather for {city}."
    except Exception as e:
        logging.error(f"Error retrieving weather for {city}: {e}")
        return f"An error occurred while retrieving weather for {city}." 

@function_tool()
async def search_web(
    context: RunContext,  # type: ignore
    query: str) -> str:
    """
    Search the web using DuckDuckGo.
    """
    try:
        results = DuckDuckGoSearchRun().run(tool_input=query)
        logging.info(f"Search results for '{query}': {results}")
        return results
    except Exception as e:
        logging.error(f"Error searching the web for '{query}': {e}")
        return f"An error occurred while searching the web for '{query}'."    

@function_tool()    
async def send_email(
    context: RunContext,  # type: ignore
    to_email: str,
    subject: str,
    message: str,
    cc_email: Optional[str] = None
) -> str:
    """
    Send an email through Gmail.
    
    Args:
        to_email: Recipient email address
        subject: Email subject line
        message: Email body content
        cc_email: Optional CC email address
    """
    try:
        # Gmail SMTP configuration
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        
        # Get credentials from environment variables
        gmail_user = os.getenv("GMAIL_USER")
        gmail_password = os.getenv("GMAIL_APP_PASSWORD")  # Use App Password, not regular password
        
        if not gmail_user or not gmail_password:
            error_msg = "Email sending failed: Gmail credentials not configured. Please set GMAIL_USER and GMAIL_APP_PASSWORD environment variables."
            logging.error(error_msg)
            logging.error(f"GMAIL_USER is set: {bool(gmail_user)}, GMAIL_APP_PASSWORD is set: {bool(gmail_password)}")
            return error_msg
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add CC if provided
        recipients = [to_email]
        if cc_email:
            msg['Cc'] = cc_email
            recipients.append(cc_email)
        
        # Attach message body
        msg.attach(MIMEText(message, 'plain'))
        
        # Connect to Gmail SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.set_debuglevel(0)  # Set to 1 for debugging
        server.starttls()  # Enable TLS encryption
        server.login(gmail_user, gmail_password)
        
        # Send email - sendmail returns a dict of failed recipients
        text = msg.as_string()
        failed_recipients = server.sendmail(gmail_user, recipients, text)
        
        # Check if any recipients failed
        if failed_recipients:
            server.quit()
            error_msg = f"Email sending failed for some recipients: {failed_recipients}"
            logging.error(error_msg)
            return error_msg
        
        server.quit()
        
        # Verify email was sent (log for debugging)
        logging.info(f"Email sent successfully to {to_email} (recipients: {recipients})")
        logging.info(f"Email details - From: {gmail_user}, Subject: {subject}")
        
        return f"Email sent successfully to {to_email}. Please check your inbox (and spam folder if needed)."
        
    except smtplib.SMTPAuthenticationError as e:
        error_msg = "Email sending failed: Authentication error. Please check your Gmail credentials and ensure you're using an App Password (not your regular password)."
        logging.error(f"Gmail authentication failed: {e}")
        return error_msg
    except smtplib.SMTPRecipientsRefused as e:
        error_msg = f"Email sending failed: Recipient(s) refused - {str(e)}"
        logging.error(error_msg)
        return error_msg
    except smtplib.SMTPSenderRefused as e:
        error_msg = f"Email sending failed: Sender refused - {str(e)}"
        logging.error(error_msg)
        return error_msg
    except smtplib.SMTPDataError as e:
        error_msg = f"Email sending failed: Data error - {str(e)}"
        logging.error(error_msg)
        return error_msg
    except smtplib.SMTPException as e:
        error_msg = f"Email sending failed: SMTP error - {str(e)}"
        logging.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"An error occurred while sending email: {str(e)}"
        logging.error(f"Unexpected error sending email: {e}", exc_info=True)
        return error_msg

def create_search_memory_tool(mem0_client: AsyncMemoryClient, user_name: str):
    """
    Create a memory search tool that can be used during conversations.
    The agent can call this to search for relevant memories about the user.
    """
    @function_tool()
    async def search_memory(
        context: RunContext,  # type: ignore
        query: str) -> str:
        """
        Search for memories about the user. Use this when you need to recall information 
        about the user's preferences, past conversations, or any stored information.
        
        Examples of when to use this:
        - User asks "What's my favorite color?" → search with "user's favorite color"
        - User asks "What do I like?" → search with "user's preferences"
        - User asks "What did I tell you before?" → search with "user's past information"
        
        Args:
            query: What to search for in memories (e.g., "user's favorite color", "user's preferences", "user likes")
        """
        try:
            results = await mem0_client.search(
                query,
                user_id=user_name,
                filters={"user_id": user_name},
                limit=5  # Get top 5 most relevant memories
            )
            
            # Handle response format
            if isinstance(results, dict) and "results" in results:
                memories_list = results["results"]
            elif isinstance(results, list):
                memories_list = results
            else:
                memories_list = []
            
            if not memories_list:
                return "No relevant memories found for this query."
            
            # Format memories for the agent
            memory_texts = []
            for result in memories_list:
                memory = result.get("memory", "")
                if memory:
                    memory_texts.append(memory)
            
            result_text = "\n".join(memory_texts)
            logging.info(f"Memory search for '{query}': Found {len(memories_list)} memories")
            return f"Relevant memories: {result_text}"
            
        except Exception as e:
            logging.error(f"Error searching memories for '{query}': {e}")
            return f"An error occurred while searching memories: {str(e)}"
    
    return search_memory

# Google Docs API helper functions
def get_docs_service():
    """
    Initialize and return Google Docs API service using service account credentials.
    """
    try:
        service_account_path = os.path.join(os.path.dirname(__file__), "service_account.json")
        
        if not os.path.exists(service_account_path):
            raise FileNotFoundError(f"Service account file not found at {service_account_path}")
        
        credentials = service_account.Credentials.from_service_account_file(
            service_account_path,
            scopes=[
                'https://www.googleapis.com/auth/documents',
                'https://www.googleapis.com/auth/drive'  # Changed from drive.file to drive for creating new docs
            ]
        )
        
        docs_service = build('docs', 'v1', credentials=credentials)
        drive_service = build('drive', 'v3', credentials=credentials)
        
        return docs_service, drive_service
    except Exception as e:
        logging.error(f"Error initializing Google Docs service: {e}")
        raise

@function_tool()
async def create_google_doc(
    context: RunContext,  # type: ignore
    title: str,
    initial_content: Optional[str] = ""
) -> str:
    """
    Create a new Google Doc with the specified title and optional initial content.
    
    Args:
        title: The title of the document to create
        initial_content: Optional initial text content for the document
    """
    try:
        docs_service, drive_service = get_docs_service()
        
        # Shared folder ID where documents will be created
        SHARED_FOLDER_ID = "1wxckosRcLSEJZVeBEVlYscnkrAuMI73B"
        
        # Create a new document
        document = docs_service.documents().create(body={'title': title}).execute()
        document_id = document.get('documentId')
        
        # Move the document to the shared folder using Drive API
        # Use supportsAllDrives=True for shared drives support
        drive_service.files().update(
            fileId=document_id,
            addParents=SHARED_FOLDER_ID,
            removeParents=None,  # Keep in original location too, or set to remove
            supportsAllDrives=True,
            fields='id, parents'
        ).execute()
        
        if initial_content:
            # Insert initial content if provided
            requests = [
                {
                    'insertText': {
                        'location': {
                            'index': 1,
                        },
                        'text': initial_content
                    }
                }
            ]
            docs_service.documents().batchUpdate(
                documentId=document_id,
                body={'requests': requests}
            ).execute()
        
        doc_url = f"https://docs.google.com/document/d/{document_id}"
        logging.info(f"Created Google Doc '{title}' with ID: {document_id} in shared folder")
        return f"Successfully created Google Doc '{title}'. Document ID: {document_id}, URL: {doc_url}"
        
    except HttpError as e:
        error_msg = f"HTTP error creating Google Doc: {e}"
        logging.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Error creating Google Doc: {str(e)}"
        logging.error(error_msg)
        return error_msg

@function_tool()
async def read_google_doc(
    context: RunContext,  # type: ignore
    document_id: str
) -> str:
    """
    Read the content of a Google Doc by its document ID.
    
    Args:
        document_id: The Google Docs document ID (found in the document URL)
    """
    try:
        docs_service, _ = get_docs_service()
        
        # Get the document
        document = docs_service.documents().get(documentId=document_id).execute()
        doc_content = document.get('body').get('content', [])
        
        # Extract text from document
        text_content = []
        for element in doc_content:
            if 'paragraph' in element:
                paragraph = element.get('paragraph', {})
                elements = paragraph.get('elements', [])
                for elem in elements:
                    if 'textRun' in elem:
                        text_content.append(elem.get('textRun', {}).get('content', ''))
        
        content = ''.join(text_content).strip()
        title = document.get('title', 'Untitled')
        
        if not content:
            return f"Document '{title}' is empty."
        
        logging.info(f"Read Google Doc '{title}' ({document_id})")
        return f"Document '{title}':\n\n{content}"
        
    except HttpError as e:
        if e.resp.status == 404:
            error_msg = f"Document not found. Please check the document ID."
        else:
            error_msg = f"HTTP error reading Google Doc: {e}"
        logging.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Error reading Google Doc: {str(e)}"
        logging.error(error_msg)
        return error_msg

@function_tool()
async def append_to_google_doc(
    context: RunContext,  # type: ignore
    document_id: str,
    content: str
) -> str:
    """
    Append text content to the end of a Google Doc.
    
    Args:
        document_id: The Google Docs document ID (found in the document URL)
        content: The text content to append
    """
    try:
        docs_service, _ = get_docs_service()
        
        # Get the document to find the end index
        document = docs_service.documents().get(documentId=document_id).execute()
        doc_content = document.get('body').get('content', [])
        
        # Find the last index
        end_index = 1
        if doc_content:
            last_element = doc_content[-1]
            if 'paragraph' in last_element:
                paragraph = last_element.get('paragraph', {})
                elements = paragraph.get('elements', [])
                if elements:
                    last_elem = elements[-1]
                    if 'endIndex' in last_elem:
                        end_index = last_elem.get('endIndex')
                    elif 'startIndex' in last_elem:
                        end_index = last_elem.get('startIndex')
        
        # Insert content at the end
        requests = [
            {
                'insertText': {
                    'location': {
                        'index': end_index - 1,
                    },
                    'text': f"\n{content}" if end_index > 1 else content
                }
            }
        ]
        
        docs_service.documents().batchUpdate(
            documentId=document_id,
            body={'requests': requests}
        ).execute()
        
        title = document.get('title', 'Untitled')
        logging.info(f"Appended content to Google Doc '{title}' ({document_id})")
        return f"Successfully appended content to document '{title}'."
        
    except HttpError as e:
        if e.resp.status == 404:
            error_msg = f"Document not found. Please check the document ID."
        else:
            error_msg = f"HTTP error appending to Google Doc: {e}"
        logging.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Error appending to Google Doc: {str(e)}"
        logging.error(error_msg)
        return error_msg

@function_tool()
async def search_google_docs(
    context: RunContext,  # type: ignore
    query: Optional[str] = "",
    max_results: int = 10
) -> str:
    """
    Search for Google Docs by name. Returns a list of matching documents with their IDs and URLs.
    
    Args:
        query: Search query to find documents by name (optional, returns recent docs if empty)
        max_results: Maximum number of results to return (default: 10)
    """
    try:
        _, drive_service = get_docs_service()
        
        # Search for Google Docs files
        # Use supportsAllDrives=True for shared drives support
        if query:
            search_query = f"name contains '{query}' and mimeType = 'application/vnd.google-apps.document' and trashed = false"
        else:
            search_query = "mimeType = 'application/vnd.google-apps.document' and trashed = false"
        
        results = drive_service.files().list(
            q=search_query,
            pageSize=max_results,
            fields="files(id, name, modifiedTime, webViewLink)",
            orderBy="modifiedTime desc",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True
        ).execute()
        
        files = results.get('files', [])
        
        if not files:
            return f"No Google Docs found matching '{query}'" if query else "No Google Docs found."
        
        # Format results
        doc_list = []
        for file in files:
            doc_id = file.get('id')
            doc_name = file.get('name')
            doc_url = file.get('webViewLink', f"https://docs.google.com/document/d/{doc_id}")
            modified = file.get('modifiedTime', 'Unknown')
            doc_list.append(f"- {doc_name} (ID: {doc_id}, Modified: {modified}, URL: {doc_url})")
        
        result_text = "\n".join(doc_list)
        logging.info(f"Found {len(files)} Google Docs matching '{query}'" if query else f"Found {len(files)} Google Docs")
        return f"Found {len(files)} Google Doc(s):\n\n{result_text}"
        
    except HttpError as e:
        error_msg = f"HTTP error searching Google Docs: {e}"
        logging.error(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Error searching Google Docs: {str(e)}"
        logging.error(error_msg)
        return error_msg