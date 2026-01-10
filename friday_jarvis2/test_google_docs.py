"""
Standalone Google Docs test - doesn't import heavy dependencies from tools.py
Tests the Google Docs API functionality directly.
"""
from dotenv import load_dotenv
import os
import logging
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

load_dotenv()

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

def test_create_google_doc():
    """
    Test creating a Google Doc with "test" as content.
    """
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Test parameters
    title = "Test Note"
    initial_content = "test"
    
    print("=" * 60)
    print("Testing Google Docs API - Create Document")
    print("=" * 60)
    print(f"Title: {title}")
    print(f"Content: {initial_content}")
    print("=" * 60)
    print()
    
    try:
        # Check if service account file exists
        service_account_path = os.path.join(os.path.dirname(__file__), "service_account.json")
        if not os.path.exists(service_account_path):
            print("❌ ERROR: service_account.json file not found!")
            print(f"Expected location: {service_account_path}")
            print("Please ensure the service account JSON file is in the project directory.")
            return False
        
        print("Initializing Google Docs service...")
        docs_service, drive_service = get_docs_service()
        
        # Shared folder ID where documents will be created
        SHARED_FOLDER_ID = "1wxckosRcLSEJZVeBEVlYscnkrAuMI73B"
        
        print("Creating new document...")
        # Create a new document
        document = docs_service.documents().create(body={'title': title}).execute()
        document_id = document.get('documentId')
        
        print(f"Document created with ID: {document_id}")
        
        print(f"Moving document to shared folder: {SHARED_FOLDER_ID}")
        # Move the document to the shared folder using Drive API
        # Use supportsAllDrives=True for shared drives support
        drive_service.files().update(
            fileId=document_id,
            addParents=SHARED_FOLDER_ID,
            removeParents=None,
            supportsAllDrives=True,
            fields='id, parents'
        ).execute()
        print("Document moved to shared folder successfully!")
        
        if initial_content:
            print("Adding content to document...")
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
            print("Content added successfully!")
        
        doc_url = f"https://docs.google.com/document/d/{document_id}"
        
        print()
        print("=" * 60)
        print("✅ SUCCESS!")
        print("=" * 60)
        print(f"Document '{title}' created successfully!")
        print(f"Document ID: {document_id}")
        print(f"Document URL: {doc_url}")
        print("=" * 60)
        
        # Verify the document was created and has content
        print()
        print("Verifying document content...")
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
        print(f"Document contains: '{content}'")
        
        if content == initial_content:
            print("✅ Content verification passed!")
        else:
            print(f"⚠️  Content mismatch: expected '{initial_content}', got '{content}'")
        
        return True
        
    except HttpError as e:
        print()
        print("=" * 60)
        print("❌ HTTP ERROR")
        print("=" * 60)
        print(f"HTTP error: {e}")
        if e.resp.status == 403:
            print("\n⚠️  PERMISSION DENIED - The service account needs proper IAM roles")
            print("\nTo fix this, follow these steps:")
            print("\n1. Go to Google Cloud Console:")
            print("   https://console.cloud.google.com/iam-admin/iam?project=defom-ai")
            print("\n2. Find your service account:")
            print("   defom-ai-google-docs-api@defom-ai.iam.gserviceaccount.com")
            print("\n3. Click the pencil icon to edit roles")
            print("\n4. Add one of these roles:")
            print("   - 'Editor' (recommended - gives full access to create/manage resources)")
            print("   - OR 'Service Account User' + 'Storage Admin'")
            print("   - OR create a custom role with these permissions:")
            print("     * drive.files.create")
            print("     * drive.files.get")
            print("     * documents.create")
            print("     * documents.update")
            print("\n5. Save and wait a few minutes for changes to propagate")
            print("\n6. Run this test again")
            print("\nNOTE: Documents created will be in the service account's Drive.")
            print("To access them, share a folder with the service account email.")
        elif e.resp.status == 404:
            print("Document or resource not found.")
        print("=" * 60)
        return False
        
    except FileNotFoundError as e:
        print()
        print("=" * 60)
        print("❌ FILE NOT FOUND ERROR")
        print("=" * 60)
        print(f"Error: {str(e)}")
        print("=" * 60)
        return False
        
    except Exception as e:
        print()
        print("=" * 60)
        print("❌ ERROR")
        print("=" * 60)
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print()
    print("Google Docs API Test Script")
    print("This test creates a Google Doc with 'test' as content")
    print("Make sure service_account.json is in the project directory")
    print()
    
    success = test_create_google_doc()
    
    print()
    if success:
        print("✅ Test completed successfully!")
        exit(0)
    else:
        print("❌ Test failed!")
        exit(1)

