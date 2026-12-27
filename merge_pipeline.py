from pathlib import Path  # Handle file paths
import pandas as pd  # Read, merge, and save CSVs

sltda = pd.read_csv("Data/Cleared/sltda_arrivals_cleared.csv", parse_dates=["Month_Start"])  # Load SLTDA arrivals
cbsl = pd.read_csv("Data/Cleared/cbsl_earnings_cleared.csv", parse_dates=["Month_Start"])  # Load CBSL earnings

merged = pd.merge(sltda, cbsl[["Month_Start", "Earnings_USD_Mn"]], on="Month_Start", how="outer").sort_values("Month_Start")  # Merge on Month_Start

out_file = Path("Data/Staging/sl_tourism_merged.csv")  # Output path
out_file.parent.mkdir(parents=True, exist_ok=True)  # Create folder if missing
merged.to_csv(out_file, index=False, encoding="utf-8-sig")  # Save merged CSV

print("Merged rows:", len(merged))  # Print total rows