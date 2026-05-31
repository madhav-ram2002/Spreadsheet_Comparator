import pandas as pd

spec_file = "uploads/Aktis_AKY-1189-01_CRF Design Specifications_V2.0_23Dec2025 2.xlsx"

sheet_name = "AE-Adverse Events"

df = pd.read_excel(
    spec_file,
    sheet_name=sheet_name,
    header=None,
    engine="openpyxl"
)

print("\nHEADER ROW (Row 3 in Excel):\n")

for i, value in enumerate(df.iloc[2]):
    print(f"Column {i}: {value}")