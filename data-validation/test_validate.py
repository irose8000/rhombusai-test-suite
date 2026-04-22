import pandas as pd
import os
import glob

CLEAN_PATH = os.path.join(os.path.dirname(__file__), "..", "test-data", "clean.csv")

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data-validation")
OUTPUT_PATHS = sorted(glob.glob(os.path.join(OUTPUT_DIR, "transformed_output_*.csv")))

WHITESPACE_COLUMNS = ["Customer Name", "City", "Product Name"]
SALES_COLUMN = "Sales"
EXPECTED_ROW_COUNT = 500

clean_df = pd.read_csv(CLEAN_PATH)


def percent_match(path):
    output_df = pd.read_csv(path)
    match_pct = round(100 * (output_df == clean_df).sum().sum() / output_df.size, 2)
    print(f"Overall match: {match_pct}% cells match clean.csv")


def test_row_count(path):
    output_df = pd.read_csv(path)
    if len(output_df) != EXPECTED_ROW_COUNT:
        print(f"  X Row count: Expected {EXPECTED_ROW_COUNT}, got {len(output_df)}")
    else:
        print(f"  ✓ Row count: {len(output_df)}")

def test_column_names(path):
    output_df = pd.read_csv(path)
    if list(output_df.columns) != list(clean_df.columns):
        print(f"  X Column names: Expected {list(clean_df.columns)}\n    Got: {list(output_df.columns)}")
    else:
        print(f"  ✓ Column names match")

def test_no_nulls_in_sales(path):
    output_df = pd.read_csv(path)
    null_count = output_df[SALES_COLUMN].isnull().sum()
    if null_count != 0:
        print(f"  X Nulls in Sales: Found {null_count} null values")
    else:
        print(f"  ✓ No nulls in Sales")

def test_sales_rounded(path):
    output_df = pd.read_csv(path)
    not_rounded = (output_df[SALES_COLUMN] != output_df[SALES_COLUMN].round(2)).sum()
    if not_rounded != 0:
        print(f"  X Sales rounding: {not_rounded} values not rounded to 2 decimal points")
    else:
        print(f"  ✓ Sales values rounded to 2dp")

def test_sales_values(path):
    output_df = pd.read_csv(path)
    sales_output = output_df[SALES_COLUMN].round(2)
    sales_clean  = clean_df[SALES_COLUMN].round(2)
    mismatches = (sales_output != sales_clean).sum()
    if mismatches != 0:
        print(f"  X Sales values: {mismatches} values do not match clean.csv")
    else:
        print(f"  ✓ Sales values match clean.csv")

def test_whitespace_trimmed(path):
    output_df = pd.read_csv(path)
    for col in WHITESPACE_COLUMNS:
        mismatches = (output_df[col] != clean_df[col]).sum()
        if mismatches != 0:
            print(f"  X Whitespace in {col}: {mismatches} values not trimmed")
        else:
            print(f"  ✓ {col} trimmed")


print("Output Summary:")
for path in OUTPUT_PATHS:
    print(f"\n{path}")
    percent_match(path)
    test_row_count(path)
    test_column_names(path)
    test_no_nulls_in_sales(path)
    test_sales_rounded(path)
    test_sales_values(path)
    test_whitespace_trimmed(path)
    print("=====================================\n")