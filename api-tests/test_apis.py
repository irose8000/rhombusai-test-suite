import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file (including TOKEN)
load_dotenv()

# Auth token manually captured and stored in .env
TOKEN = os.environ.get("TOKEN")

# Base URL for all Rhombus AI API requests
BASE_URL = "https://api.rhombusai.com"

# Existing project to upload into. Using Superstore Sales 21.04.26 18:42:39
PROJECT_ID = 3559


def test_upload_positive():
    # Include token in Authorization header so the API has credentials
    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    # Open the test CSV in binary mode as required for file uploads
    with open("../test-data/messy.csv", "rb") as f:
        response = requests.post(
            f"{BASE_URL}/api/dataset/datasets/upload/{PROJECT_ID}",
            headers=headers,
            # Metadata fields observed during manual upload
            data={
                "title": "messy.csv",
                "description": "",
                "column_header_row": 1  # tells the API which row contains column headers
            },
            # File sent as multipart form data, matching what the browser sends
            files={"file": ("messy.csv", f, "text/csv")}
        )

    # A successful upload should return 200
    assert response.status_code == 200
    
    body = response.json()
    
    # Confirm the dataset was created in the correct project
    assert body["project_id"] == PROJECT_ID
    
    # Confirm the API correctly identified the file as a CSV
    assert body["content_type"] == "text/csv"
    
    # Confirm a dataset ID was assigned, indicating the dataset was created successfully
    assert "id" in body

def test_ID_negative():
    #Fake project ID should produce either a 403 (Forbidden) or 404 (Not Found) response
    # Include token in Authorization header so the API has credentials
    headers = {"Authorization": f"Bearer {TOKEN}"}

    response = requests.get(
        f"{BASE_URL}/api/nodes?project_id=0000",
        headers=headers
    )
    assert response.status_code in (403, 404)


def test_upload_negative():
    """
    csv is larger than 20MB limit, which should produce either a 400 (Bad Request) or 413 (Payload Too Large) response
    """
    # Include token in Authorization header
    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    # Open the large file that exceeds Rhombus AI's 20MB upload limit
    with open("../test-data/api_test_large_file.csv", "rb") as f:
        try:
            response = requests.post(
                f"{BASE_URL}/api/dataset/datasets/upload/{PROJECT_ID}",
                headers=headers,
                # Same metadata fields as the positive test
                data={
                    "title": "api_test_large_file.csv",
                    "description": "",
                    "column_header_row": 1
                },
                files={"file": ("api_test_large_file.csv", f, "text/csv")}
            )
            # A file exceeding the size limit should be rejected
            assert response.status_code in (400, 413)

        except requests.exceptions.ConnectionError:
            # Server forcibly closed the connection due to file size — this is
            # also a valid rejection and counts as the expected negative outcome
            pass
