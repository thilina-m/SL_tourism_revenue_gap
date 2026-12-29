from pathlib import Path  # import Path class from pathlib module for file path handling
import re  # NEW: import re module to pull the 4-digit year from each file name
import pandas as pd  # import pandas library for data manipulation

# Path objects for directories and output CSV file
BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "Data" / "Raw" / "sltda" / "Contry_wise_arrivals"  # Exaact path to the raw data folder
OUT_CSV = BASE_DIR / "Data" / "Staging" / "sl_top10_source_markets.csv"

# get all Excel files in the RAW_DIR, excluding temporary files that start with '~$'
excel_files = sorted(
    p for p in RAW_DIR.glob("*.xlsx")
    if not p.name.startswith("~$")
    and "monthly_sltda" not in p.stem.lower()  # NEW: skip monthly summary file that does not have country-wise layout
)

print("Found files:", [p.name for p in excel_files])

# short and rename with map
month_map = {
    "Jan": ("January", 1),   # Jan -> ('January', 1)
    "Feb": ("February", 2),  
    "Mar": ("March", 3),     
    "Apr": ("April", 4),    
    "May": ("May", 5),      
    "Jun": ("June", 6),      
    "Jul": ("July", 7),      
    "Aug": ("August", 8),    
    "Sep": ("September", 9), 
    "Oct": ("October", 10), 
    "Nov": ("November", 11), 
    "Dec": ("December", 12)  
}

all_data = []  #List for save the data of all yeras

#Loop (year,path) in file direction
for path in excel_files:  # NEW: loop over Path objects instead of missing files dict
    year_match = re.search(r"(20\d{2})", path.stem)  # NEW: find 4-digit year inside file name
    if not year_match:  # NEW: safety check if a file name has no year
        continue  # NEW: skip that file and move to the next one
    year = int(year_match.group(1))  # NEW: convert matched year text to integer

    # Add into pandas dataframe 
    xl = pd.ExcelFile(path)  # NEW: open Excel workbook to inspect sheet names
    sheet_name = next((s for s in xl.sheet_names if "arrival" in s.lower()), xl.sheet_names[0])  # NEW: pick matching arrivals sheet, else first sheet

    # NEW: try header rows 0..5 because some years have title/note rows above headers
    df = None  # NEW: placeholder for the valid dataframe
    present_months = []  # NEW: stores month columns actually found in this file
    for hdr in range(6):  # NEW: test header row positions 0 through 5
        temp = pd.read_excel(path, sheet_name=sheet_name, header=hdr)  # NEW: read sheet using candidate header row
        temp.columns = temp.columns.astype(str).str.strip()  # NEW: remove extra spaces/newlines from column names
        rename_map = {}  # NEW: maps original month column names (e.g. 'January') to 'Jan'
        for col in temp.columns:  # NEW: inspect each column header
            low = col.lower()[:3]  # NEW: take first 3 lowercase letters to match Jan/Feb/etc.
            for short_m in month_map:  # NEW: check against canonical short month keys
                if low == short_m.lower() and short_m not in rename_map.values():  # NEW: avoid duplicate mapping
                    rename_map[col] = short_m  # NEW: record column rename
                    break  # NEW: stop inner loop once matched
        temp = temp.rename(columns=rename_map)  # NEW: standardize month column names
        months_found = [m for m in month_map.keys() if m in temp.columns]  # NEW: keep months present in this file
        if len(months_found) >= 3:  # NEW: treat as valid header row if at least 3 months exist
            df = temp  # NEW: save matched dataframe
            present_months = months_found  # NEW: save matched month list
            break  # NEW: stop searching header rows

    if df is None:  # NEW: if no valid month header was found in rows 0..5
        print("Skipping (no month columns):", path.name)  # NEW: log skipped file in terminal
        continue  # NEW: move to next file

    country_col = next((c for c in df.columns if "country" in c.lower()), df.columns[0])  # NEW: detect country column name dynamically
    df = df.rename(columns={country_col: "Country"})  # NEW: rename detected column to 'Country'

    # Total, Subtotal,  Others rows remove
    df = df[~df['Country'].astype(str).str.contains("Total|Subtotal|Others", na=False, case=False)]

    #Wide to long ,unpivot
    melted = df.melt(
        id_vars=['Country'],           # The column do not change
        value_vars=present_months,  # NEW: unpivot only month columns found in this file (avoids KeyError)
        var_name='Month_Short',        # New month column
        value_name='Arrivals'          # Arrivals column
    )

    # NEW: clean commas/spaces and convert Arrivals to numbers before summing
    melted['Arrivals'] = (
        melted['Arrivals']
        .astype(str)
        .str.replace(",", "", regex=False)
        .str.strip()
    )
    melted['Arrivals'] = pd.to_numeric(melted['Arrivals'], errors="coerce").fillna(0)  # NEW: non-numeric values -> 0

    # year add to column in loop
    melted['Year'] = year

    # use  month_map  add Month name ('January') new 'Month' column 
    melted['Month'] = melted['Month_Short'].map(lambda x: month_map[x][0])

    # use month_map add Month Number (1..12) to 'Month_Number' column 
    melted['Month_Number'] = melted['Month_Short'].map(lambda x: month_map[x][1])

    # Add to list  wanted columns for analize
    print(f"Loaded {year} ({path.name}): {len(melted)} rows")  # NEW: confirm row count per year in terminal
    all_data.append(melted[['Year', 'Month', 'Month_Number', 'Country', 'Arrivals']])

# oll data into one df
final_df = pd.concat(all_data, ignore_index=True)

# NEW: final numeric guard so nlargest() never fails with TypeError on object dtype
final_df['Arrivals'] = pd.to_numeric(final_df['Arrivals'], errors="coerce").fillna(0)

# get top tem index of countries read after data set
top10 = final_df.groupby('Country')['Arrivals'].sum().nlargest(10).index

# final_df - get filterd rows
final_top10 = final_df[final_df['Country'].isin(top10)]

OUT_CSV.parent.mkdir(parents=True, exist_ok=True)  # NEW: create Data/Staging folder automatically if missing

# save without index
final_top10.to_csv(OUT_CSV, index=False)


print("Done! Rows:", len(final_top10))
print("Years in output:", sorted(final_top10['Year'].unique().tolist()))  # NEW: verify which years made it into the CSV