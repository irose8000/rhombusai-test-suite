import pytest
import datetime
import os
from dotenv import load_dotenv
from playwright.sync_api import Page, expect

project_name = f"Superstore Sales {datetime.datetime.now().strftime('%d.%m.%y %H:%M:%S')}"
file_path = os.path.join(os.path.dirname(__file__), "..", "test-data", "messy.csv")
prompt = "Remove whitespace from \"Customer Name\", \"City\", and \"Product Name\". Then, use mean imputation for empty cells in the Sales column. Round the imputed values to two decimal places. Output the resulting csv file."
output_path = f"../data-validation/transformed_output_{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"

load_dotenv()

def test_option_a(page: Page):
    page.goto("https://rhombusai.com/")
    page.get_by_role("button", name="Close").click()
    page.get_by_text("Rhombus AIType a Prompt,").click()
    page.get_by_role("button", name="Log In").click()
    page.get_by_role("textbox", name="Email address").click()
    #for security purposes, keep email and password in .env file
    page.get_by_role("textbox", name="Email address").fill(os.environ.get("EMAIL"))
    page.get_by_role("textbox", name="Password").click()
    page.get_by_role("textbox", name="Password").fill(os.environ.get("PASSWORD"))
    page.get_by_role("button", name="Log In").click()
    page.goto("https://rhombusai.com/")
    
    #sometimes a pop-up appears right after signing in
    try:
      page.get_by_role("button", name="Close").click(timeout=5000)
    except:
        pass

    page.get_by_role("button", name="New Project").click()
    page.get_by_role("textbox", name="Enter project name").click()
    page.get_by_role("textbox", name="Enter project name").fill(project_name)
    page.get_by_role("button", name="Create").click()
    page.wait_for_url("**/workflow/**")
    page.locator("div.rounded-2xl.bg-muted button:has(.lucide-plus)").click() #scope the plus button to the chat input container, with a unique rounded-2xl bg-muted class

    page.get_by_role("menuitem", name="Add new file").click()

    #upload file
    expect(page.get_by_role("dialog")).to_be_visible(timeout=5000)
    page.locator('input[type="file"]').first.set_input_files(file_path)

    page.get_by_role("button", name="Upload").click()
    page.get_by_role("textbox", name="What would you like to").click() 
    page.get_by_role("textbox", name="What would you like to").fill(prompt)
    page.get_by_role("textbox", name="What would you like to").press("Enter")
    #wait for the chatbot to create the pipeline
    expect(page.get_by_text("Pipeline execution completed successfully")).to_be_visible(timeout=120000) #120 seconds because AI pipelines can be slow.
    # select last node in the generated pipeline
    page.locator("[data-testid^='rf__node-']").last.click()
    page.get_by_role("tab", name="Preview").click() 
    page.get_by_role("button", name="Download").click()
    with page.expect_download() as download_info:
        page.get_by_role("menuitem", name="Download as CSV").click()
    download = download_info.value
    download.save_as(output_path)