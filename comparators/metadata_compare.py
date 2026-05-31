import pandas as pd
import re


def normalize(value):

    value = str(value).strip()

    mappings = {

        "Checkbox": "checkbox",
        "CheckBox": "checkbox",

        "Long Text": "longtext",
        "LongText": "longtext",

        "Radio Button": "radiobutton",
        "RadioButton": "radiobutton",

        "Date Time": "datetime",
        "DateTime": "datetime",

        "TRUE": "true",
        "FALSE": "false",

        "Yes": "true",
        "No": "false"

    }

    if value in mappings:
        return mappings[value]

    value = value.replace("$", "")
    value = value.replace(" ", "")

    return value.lower()


def normalize_dictionary(value):

    value = str(value)

    if value.lower() == "nan":
        return ""

    value = value.replace(
        "\r",
        "\n"
    )

    lines = [

        x.strip()
        for x in value.split("\n")
        if x.strip()

    ]

    if not lines:
        return ""

    first_line = lines[0]

    first_line = re.sub(
        r"DDN\s*:\s*",
        "",
        first_line,
        flags=re.IGNORECASE
    )

    first_line = re.sub(
        r"\s+",
        " ",
        first_line
    )

    return first_line.strip().lower()


def compare_metadata(
    spec_df,
    als_df
):

    mismatches = []

    common_fields = set(
        spec_df["FieldOID"]
    ).intersection(
        set(
            als_df["FieldOID"]
        )
    )

    for field in sorted(
        common_fields
    ):

        spec_row = spec_df[
            spec_df["FieldOID"] == field
        ].iloc[0]

        als_row = als_df[
            als_df["FieldOID"] == field
        ].iloc[0]

        # ======================
        # DataFormat
        # ======================

        spec_val = normalize(
            spec_row.get(
                "DataFormat",
                ""
            )
        )

        als_val = normalize(
            als_row.get(
                "DataFormat",
                ""
            )
        )

        if spec_val != als_val:

            mismatches.append({

                "FieldOID": field,

                "Attribute":
                "DataFormat",

                "Spec Value":
                spec_row.get(
                    "DataFormat",
                    ""
                ),

                "ALS Value":
                als_row.get(
                    "DataFormat",
                    ""
                )

            })

        # ======================
        # ControlType
        # ======================

        spec_val = normalize(
            spec_row.get(
                "ControlType",
                ""
            )
        )

        als_val = normalize(
            als_row.get(
                "ControlType",
                ""
            )
        )

        if spec_val != als_val:

            mismatches.append({

                "FieldOID": field,

                "Attribute":
                "ControlType",

                "Spec Value":
                spec_row.get(
                    "ControlType",
                    ""
                ),

                "ALS Value":
                als_row.get(
                    "ControlType",
                    ""
                )

            })

        # ======================
        # Dictionary
        # ======================

        spec_val = normalize_dictionary(
            spec_row.get(
                "Dictionary",
                ""
            )
        )

        als_val = normalize_dictionary(
            als_row.get(
                "Dictionary",
                ""
            )
        )

        if spec_val != als_val:

            mismatches.append({

                "FieldOID": field,

                "Attribute":
                "Dictionary",

                "Spec Value":
                spec_row.get(
                    "Dictionary",
                    ""
                ),

                "ALS Value":
                als_row.get(
                    "Dictionary",
                    ""
                )

            })

        # ======================
        # Required
        # ======================

        spec_val = normalize(
            spec_row.get(
                "Required",
                ""
            )
        )

        als_val = normalize(
            als_row.get(
                "IsRequired",
                ""
            )
        )

        if spec_val != als_val:

            mismatches.append({

                "FieldOID": field,

                "Attribute":
                "Required",

                "Spec Value":
                spec_row.get(
                    "Required",
                    ""
                ),

                "ALS Value":
                als_row.get(
                    "IsRequired",
                    ""
                )

            })

    result = pd.DataFrame(
        mismatches
    )

    print("\n" + "=" * 60)
    print("METADATA COMPARISON")
    print("=" * 60)

    print(
        f"Metadata Issues Found = {len(result)}"
    )

    return result