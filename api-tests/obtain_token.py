# Grab a fresh auth token from Rhombus AI and save it to .env. Run this manually whenever the token expires before re-running the API tests.
import pytest
import os
from dotenv import load_dotenv
from playwright.sync_api import Page

load_dotenv()

def test_obtain_token(page: Page):
    page.goto("https://rhombusai.com/")
    try:
        page.get_by_role("button", name="Close").click(timeout=5000)
    except:
        pass
    page.get_by_role("button", name="Log In").click()
    page.get_by_role("textbox", name="Email address").fill(os.environ.get("EMAIL"))
    page.get_by_role("textbox", name="Password").fill(os.environ.get("PASSWORD"))
    page.get_by_role("button", name="Log In").click()

    token = None
    def handle_request(request):
        nonlocal token
        if "api.rhombusai.com" in request.url and token is None:
            auth_header = request.headers.get("authorization", "")
            if auth_header.startswith("Bearer "):
                token = auth_header.replace("Bearer ", "")

    page.on("request", handle_request)
    page.goto("https://rhombusai.com/")
    page.wait_for_timeout(3000)

    if token:
        with open("../.env", "a") as f:
            f.write(f"\nTOKEN={token}")
        print("Token saved successfully.")
    else:
        print("No token captured. Check if login succeeded.")