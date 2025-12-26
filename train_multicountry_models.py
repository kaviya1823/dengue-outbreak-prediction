import pandas as pd
import os
import pickle
from statsmodels.tsa.arima.model import ARIMA

# Load dataset
df = pd.read_csv(
    "data/dengue_multicountry_synthetic.csv",
    parse_dates=["date"]
)

# Create models folder
os.makedirs("models", exist_ok=True)

for (country, region), group in df.groupby(["country", "region"]):

    group = group.sort_values("date")
    series = group["cases"]

    # Minimum data check
    if len(series) < 10:
        continue

    try:
        # 🔒 SAFE FILE NAMES
        safe_country = country.strip().replace(" ", "_")
        safe_region = region.strip().replace(" ", "_")

        model = ARIMA(series, order=(1, 1, 1))
        model_fit = model.fit()

        model_path = f"models/{safe_country}_{safe_region}.pkl"
        with open(model_path, "wb") as f:
            pickle.dump(model_fit, f)

        print(f"✅ Model trained: {model_path}")

    except Exception as e:
        print(f"❌ Error for {country}-{region}: {e}")
