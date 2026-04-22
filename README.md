The purpose of these small test suites for the RhombusAI web application is to apply regression coverage to the aspects of data-heavy client workflows which are the highest priority, based on their value and their vulnerability/risk. These aspects include creating projects, uploading/downloading csv files, prompting the chatbot Rhombo to clean data, and obtaining desired results within a threshold for non-deterministic results.

This project aims to provide a few reliable, high-utility tests instead of a large quantity of tests.

To do this, I focus on one example case: that of a Superstore who wants to clean their sales data so they can use it to predict future sales. For this client, it's important that Rhombo can quickly and correctly identify the data processing steps that need to be made based on the client's prompt.

Link to video walkthrough:
https://www.loom.com/share/42cfa84ab20e4a5fa6b300ddd45b4bcd

# Setup

1. Create a free account at https://rhombusai.com/ and save your credentials to a `.env` file in the repo root with the following variables:
```
EMAIL=your_email_here
PASSWORD=your_password_here
TOKEN=
```
2. Install the required Python libraries:
```bash
pip install -r requirements.txt
```
3. Install the Playwright browser:
```bash
playwright install chromium
```
4. To populate the `TOKEN` variable, run the following from the `api-tests/` folder:
```bash
pytest obtain_token.py
```
Copy the printed token into your `.env` file under `TOKEN=`.

# Repo Structure

The repo has three main test suites, each with its own execution steps explained below. There is also a test-data folder. The repo is structured this way so that relevant tests can be performed or expanded upon within a specific domain (e.g. API testing) without worrying about the details in other domains (e.g. UI testing.) That being said, there is some overlap between each test suite, namely:

- The outputs from UI Tests are compared against a clean csv in Data Validation
- The first part of the UI Test workflow is reused in `obtain_token.py` to get a token for Authorization headers in API Tests

## Test Data

- Before jumping into the three test suites, a few words about where the data came from and the decisions made for structuring that data
- Source for clean dataset: https://www.kaggle.com/datasets/rohitsahoo/sales-forecasting/code → sampled down to 500 rows randomly for easier handling
- As can be seen from `data_setup.py`: took clean dataset → added controlled mess (whitespace and blank sales entries) for RhombusAI to clean up. This makes it easier to compare outputs directly against the original clean dataset in Data Validation, since the expected correct output is already known.
- Also contains a larger dataset: https://www.kaggle.com/datasets/ssssws/chocolate-sales-dataset-2023-2024?select=sales.csv — no relation to the preceding dataset, used in API Tests to verify that a CSV above 20MB is correctly rejected.

## UI Automation

- Using Python for convenience → Playwright is required because Cypress does not support Python. Playwright has good documentation for pytest: https://playwright.dev/python/docs/intro
- Chose Option A (AI chatbot flow) over Option B (manual transformations) for two reasons: Option A better reflects how real users interact with the application, and Option B's manual transformation steps were too unpredictable to automate reliably
- No blind sleeps — async behaviour is handled explicitly, e.g. `expect(page.get_by_text("Pipeline execution completed successfully")).to_be_visible(timeout=120000)`. This waits up to 2 minutes for the pipeline confirmation message to appear, which accounts for real processing time without introducing arbitrary delays.

**To run:**
```bash
pytest ui-tests/
```

## Data Validation

- In the exercise, Data Validation is Part 3, but it is placed here because the outputs of UI Automation are the direct inputs to these validation checks
- The same prompt was used across runs, and outputs were found to be non-deterministic. This is an expected property of AI-generated responses. This is an interesting area for experimentation: the same prompt was submitted multiple times in automated testing, and each result was compared against the ground truth `clean.csv`

**To run:**
```bash
python test_validate.py 
```

## API Testing

- Two negative tests that validate important failsafes: what to do when the project ID doesn't exist (expected 404 or 403), and what to do when a CSV upload exceeds the acceptable file size (expected rejection). Also one positive test covering the opposite case: a valid project ID with a correctly sized CSV.
- Adhering to a black-box approach, all tests were developed using network calls observed in the browser's DevTools Network tab, the same interface any external observer would have access to.

**To run:**
```bash
pytest api-tests/
```

# Final Notes

The goal is to make this just the beginning of testing. For example:

- Create more messiness beyond whitespace and missing sales values (e.g. duplicate rows, inconsistent date formats, mixed numeric types)
- Expand the prompts given in UI Automation and compare results not only against the ground truth but also against each other in Data Validation, to characterise output variance
- Test edge cases around dataset size — for example, empty CSVs, single-row files, and files just under and just over the size limit — to verify boundary behaviour

RhombusAI has wide-ranging use cases beyond the simple example of Superstore. These tests provide a quality starting point for robust testing to ensure that the web application continues to meet the essential needs of all of its clients, even as it expands the available features.