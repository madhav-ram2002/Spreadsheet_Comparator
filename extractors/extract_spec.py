import pandas as pd


def extract_spec_fields(spec_file):

    all_fields = []

    excel_file = pd.ExcelFile(
        spec_file,
        engine="openpyxl"
    )

    skip_sheets = [
        "Title & Signature",
        "Revision History",
        "VisitMap",
        "Form Rules",
        "MT Dropdowns"
    ]

    for sheet in excel_file.sheet_names:

        if sheet in skip_sheets:
            continue

        try:

            df = pd.read_excel(
                spec_file,
                sheet_name=sheet,
                header=None,
                engine="openpyxl"
            )

            header_row = 2

            if len(df) <= header_row:
                continue

            headers = (
                df.iloc[header_row]
                .astype(str)
                .str.strip()
            )

            df.columns = headers

            df = df.iloc[header_row + 1:]

            if "Field OID" not in df.columns:
                continue

            print(f"Processing: {sheet}")

            for _, row in df.iterrows():

                field_oid = str(
                    row.get(
                        "Field OID",
                        ""
                    )
                ).strip()

                if field_oid == "" or field_oid == "nan":
                    continue

                all_fields.append({

                    "Form": sheet,

                    "VarOID": str(
                        row.get(
                            "Var OID",
                            ""
                        )
                    ).strip(),

                    "FieldOID": field_oid,

                    "ControlType": str(
                        row.get(
                            "Control Type",
                            ""
                        )
                    ).strip(),

                    "DataFormat": str(
                        row.get(
                            "Data Format",
                            ""
                        )
                    ).strip(),

                    "Dictionary": str(
                        row.get(
                            "Data Dictionary",
                            ""
                        )
                    ).strip(),

                    "Required": str(
                        row.get(
                            "Required",
                            ""
                        )
                    ).strip()

                })

        except Exception as e:

            print(
                f"Skipped {sheet}: {e}"
            )

    result = pd.DataFrame(
        all_fields
    )

    result.to_excel(
        "output/spec_fields.xlsx",
        index=False
    )

    return result