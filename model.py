import pickle
import os

class DenguePredictor:
    def forecast(self, country, region, steps=6):

        safe_country = country.replace(" ", "_")
        safe_region = region.replace(" ", "_")

        model_path = f"models/{safe_country}_{safe_region}.pkl"

        if not os.path.exists(model_path):
            print("❌ Model not found:", model_path)
            return []

        with open(model_path, "rb") as f:
            model = pickle.load(f)

        forecast = model.forecast(steps=steps)
        return forecast.tolist()
