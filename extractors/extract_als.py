import xml.etree.ElementTree as ET
import pandas as pd


def extract_als_fields(als_file):

    tree = ET.parse(als_file)
    root = tree.getroot()

    ns = {
        "ss": "urn:schemas-microsoft-com:office:spreadsheet"
    }

    all_fields = []

    for ws in root.findall("ss:Worksheet", ns):

        sheet_name = ws.attrib.get(
            "{urn:schemas-microsoft-com:office:spreadsheet}Name"
        )

        if sheet_name != "Fields":
            continue

        table = ws.find("ss:Table", ns)

        if table is None:
            continue

        rows = table.findall("ss:Row", ns)

        if not rows:
            continue

        headers = []

        current_col = 0

        # ==========================
        # Read Header Row
        # ==========================

        for cell in rows[0].findall("ss:Cell", ns):

            index_attr = cell.attrib.get(
                "{urn:schemas-microsoft-com:office:spreadsheet}Index"
            )

            if index_attr:
                current_col = int(index_attr) - 1

            while len(headers) < current_col:
                headers.append("")

            data = cell.find("ss:Data", ns)

            headers.append(
                data.text if data is not None else ""
            )

            current_col += 1

        print("\nFound worksheet: Fields")

        print("\nColumns Found:")
        print(headers)

        # ==========================
        # Read Data Rows
        # ==========================

        for row in rows[1:]:

            values = [""] * len(headers)

            current_col = 0

            for cell in row.findall("ss:Cell", ns):

                index_attr = cell.attrib.get(
                    "{urn:schemas-microsoft-com:office:spreadsheet}Index"
                )

                if index_attr:
                    current_col = int(index_attr) - 1

                data = cell.find("ss:Data", ns)

                value = ""

                if data is not None:
                    value = str(data.text)

                if current_col < len(values):
                    values[current_col] = value

                current_col += 1

            record = dict(
                zip(headers, values)
            )

            all_fields.append({

                "FormOID": record.get(
                    "FormOID",
                    ""
                ),

                "FieldOID": record.get(
                    "FieldOID",
                    ""
                ),

                "VariableOID": record.get(
                    "VariableOID",
                    ""
                ),

                "DataFormat": record.get(
                    "DataFormat",
                    ""
                ),

                "Dictionary": record.get(
                    "DataDictionaryName",
                    ""
                ),

                "ControlType": record.get(
                    "ControlType",
                    ""
                ),

                "SASLabel": record.get(
                    "SASLabel",
                    ""
                ),

                "IsRequired": record.get(
                    "IsRequired",
                    ""
                )

            })

        break

    result = pd.DataFrame(
        all_fields
    )

    result = result[
        result["FieldOID"]
        .astype(str)
        .str.strip() != ""
    ]

    print("\nFirst 5 ALS Records:")
    print(result.head())

    print(
        f"\nTotal ALS Fields = {len(result)}"
    )

    print("\nALS Columns:")
    print(
        result.columns.tolist()
    )

    print("\nSample VariableOID Values:")
    print(
        result[
            [
                "FieldOID",
                "VariableOID"
            ]
        ].head(20)
    )

    result.to_excel(
        "output/als_fields.xlsx",
        index=False
    )

    print(
        "\nSaved output/als_fields.xlsx"
    )

    return result