import streamlit as st
import pandas as pd

st.title("Dengue Risk Monitoring Dashboard")

df = pd.read_csv("data/dengue.csv", parse_dates=["date"])
region = st.selectbox("Select Region", df["region"].unique())

sub = df[df["region"] == region]
st.line_chart(sub.set_index("date")["cases"])

rainfall = st.slider("Rainfall (mm)", 0, 500, 200)
risk = rainfall * 0.6 + sub["cases"].iloc[-1] * 0.4

if risk > 300:
    st.error("🚨 High Dengue Risk Expected")
else:
    st.success("✅ Dengue Risk Normal")
