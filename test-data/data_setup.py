import pandas as pd
import random

# Set a seed so the same "random" rows are selected every time
random.seed(42)

# Load and sample the original dataset
df = pd.read_csv("superstore_original.csv")

# Take a 500-row sample from the full dataset. 
# Pandas operation also requires setting random state = random seed (above)
# clean baseline = ground truth for Part 3 validation
# drop original indices
df = df.sample(500, random_state=42).reset_index(drop=True)

# Introduce missing values in sales for mean imputation
rows_to_blank = random.sample(range(len(df)), k=40)
df.loc[rows_to_blank, "Sales"] = None

#Implement imputation and save the result in the clean csv to check against RhombusAI's output
# Calculate mean from remaining non-blank values 
sales_mean = df["Sales"].mean()

# Fill blanks with that mean
df["Sales"] = df["Sales"].fillna(round(sales_mean, 2))

# Save clean csv with imputed values in place
df.to_csv("clean.csv", index=False)

# Reintroduce the blanks for the messy csv to be inputted in RhombusAI
df.loc[rows_to_blank, "Sales"] = None

# Introduce leading and trailing whitespace
# Apply to multiple text columns to make the test more thorough
text_columns = ["Customer Name", "City", "Product Name"]

for col in text_columns:
    rows_to_pad = random.sample(range(len(df)), k=80)
    df.loc[rows_to_pad, col] = "  " + df.loc[rows_to_pad, col] + "  "


# Save the messy version, i.e. input for RhombusAI. The pipeline output should match the clean csv
df.to_csv('messy.csv', index=False)