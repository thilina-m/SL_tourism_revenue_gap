from pathlib import Path  # Import Path to handle file and folder paths cleanly
import pandas as pd  # Import pandas for Excel reading, cleaning, and CSV export

in_file = Path("Data/Raw/sltda/2015_2026_Monthly_sltda_arrivals.xlsx")  # Raw Excel file path
out_clean = Path("Data/Cleared/sltda_arrivals_cleared.csv")  # Cleaned CSV output path
out_quar = Path("Data/Quarantine/sltda_arrivals_quarantine.csv")  # Quarantined rows CSV output path
out_clean.parent.mkdir(parents=True, exist_ok=True)  # Create cleared output folder if missing
out_quar.parent.mkdir(parents=True, exist_ok=True)  # Create quarantine output folder if missing

months = ["January","February","March","April","May","June","July","August","September","October","November","December"]  # List of 12 month names

df = pd.read_excel(in_file, sheet_name=0).iloc[:12].copy()  # Read first Excel sheet and keep first 12 rows
year_cols = [c for c in df.columns if pd.Series(str(c)).str.contains(r"\b\d{4}\b").iloc[0]]  # Detect all 4-digit year columns
df = df[year_cols].assign(month=months).melt(id_vars="month", var_name="year", value_name="raw")  # Convert wide years into long format

raw_clean = df["raw"].astype(str).str.replace(",", "", regex=False).str.strip()  # Remove commas and extra spaces from values
is_unreleased = raw_clean.isin(["-", "–", "—", "nan", "None", ""])  # Mark unreleased or empty rows

df.loc[is_unreleased].rename(columns={"month": "Month", "year": "Year", "raw": "Raw"}).to_csv(out_quar, index=False, encoding="utf-8-sig")  # Save unreleased rows with Title Case headers

clean_df = df[~is_unreleased].copy()  # Keep only released rows for cleaning
clean_df["year"] = clean_df["year"].astype(str).str.extract(r"(\d{4})", expand=False).astype(int)  # Extract 4-digit year as integer
clean_df["total_arrivals"] = pd.to_numeric(raw_clean[~is_unreleased], errors="coerce").fillna(0).clip(lower=0).astype("int64")  # Convert to non-negative integer
clean_df["month_start"] = pd.to_datetime(clean_df["year"].astype(str) + "-" + clean_df["month"] + "-01", format="%Y-%B-%d")  # Build YYYY-MM-01 date column

clean_df = (
    clean_df.sort_values("month_start")
    .drop_duplicates("month_start", keep="last")[["month_start", "year", "month", "total_arrivals"]]
    .rename(columns={
        "month_start": "Month_Start",
        "year": "Year",
        "month": "Month",
        "total_arrivals": "Total_Arrivals",
    })  # Rename to Title Case headers
)  # End column selection and rename# End column selection
clean_df.to_csv(out_clean, index=False, encoding="utf-8-sig")  # Save cleaned CSV with UTF-8 BOM
print("Done:", len(clean_df), "clean |", is_unreleased.sum(), "quarantined")  # Print summary counts