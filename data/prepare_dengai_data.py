import pandas as pd

# Load DengAI raw files
features = pd.read_csv("data/dengue_features_train.csv")
labels = pd.read_csv("data/dengue_labels_train.csv")

# Merge features and labels
df = features.merge(
    labels,
    on=["city", "year", "weekofyear"],
    how="inner"
)

# Create date column
df["date"] = pd.to_datetime(
    df["year"].astype(str) + "-" + df["weekofyear"].astype(str) + "-1",
    format="%Y-%W-%w"
)

# Select required columns
df = df[[
    "date",
    "city",
    "total_cases",
    "reanalysis_air_temp_k",
    "reanalysis_precip_amt_kg_per_m2",
    "reanalysis_relative_humidity_percent"
]]

# Rename columns to project format
df.columns = [
    "date",
    "region",
    "cases",
    "temperature",
    "rainfall",
    "humidity"
]

# Remove missing values
df = df.dropna()

# Save cleaned dataset
df.to_csv("data/dengue.csv", index=False)

print("✅ dengue.csv created successfully")
