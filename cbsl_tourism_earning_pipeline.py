from pathlib import Path  # import Path to handle file and folder paths cleanly
import pandas as pd #import pandas for Excel reading, cleaning, and CSV export

in_file = Path("Data/Raw/cbsl/Monthly_tourism_earnings_2015-2026.xlsx")  
out_clean = Path("Data/Cleared/cbsl_earnings_cleared.csv")  
out_quar = Path("Data/Quarantine/cbsl_earnings_quarantine.csv")  
out_clean.parent.mkdir(parents=True, exist_ok=True)  # havent that folders make and save
out_quar.parent.mkdir(parents=True, exist_ok=True)  

df = pd.read_excel(in_file, sheet_name="Sheet1").iloc[:12].copy()  # Read only jan to dec rows from first sheet of Excel file
df.rename(columns={df.columns[0]: "month"}, inplace=True)  #Standardize first column name to "month" for consistency
df["month"] = df["month"].astype(str).str.strip()  # remove extra spaces from month names for consistency
year_cols = [c for c in df.columns if c != "month" and str(c).strip().isdigit()]  # Select 15-2026 colimns
long_df = df.melt(id_vars="month", value_vars=year_cols, var_name="year", value_name="raw")  # Wide years -> Long (month, year, raw)

raw_clean = long_df["raw"].astype(str).str.replace(",", "", regex=False).str.strip()  # Remove commas and clean
bad = long_df["raw"].isna() | raw_clean.isin(["-", "–", "—", "n.a.", "N/A", "nan", "None", ""])  #Fined unreleased rows

long_df.loc[bad].rename(columns={"month": "Month", "year": "Year", "raw": "Raw"}).to_csv(out_quar, index=False, encoding="utf-8-sig")  # Save quarantine csv  

clean_df = long_df[~bad].copy()  #Determine valid rows
clean_df["year"] = clean_df["year"].astype(int)  # Year column into integer
clean_df["earnings_usd_mn"] = pd.to_numeric(raw_clean[~bad], errors="coerce").fillna(0.0).clip(lower=0.0)  # Convert into numeric with protect the decimal values
clean_df["month_start"] = pd.to_datetime(clean_df["year"].astype(str) + "-" + clean_df["month"] + "-01", format="%Y-%B-%d")  # To YYYY-MM-01 
clean_df = (
    clean_df.sort_values("month_start")
    .drop_duplicates("month_start", keep="last")[["month_start", "year", "month", "earnings_usd_mn"]]
    .rename(columns={
        "month_start": "Month_Start",
        "year": "Year",
        "month": "Month",
        "earnings_usd_mn": "Earnings_USD_Mn",
    })) # Sort by date and get column

clean_df.to_csv(out_clean, index=False, encoding="utf-8-sig")  
print("Done:", len(clean_df), "clean |", int(bad.sum()), "quarantined")  