import pandas as pd
import re


def normalize_varoid(value):

    value = str(value).strip().upper()

    if value in [
        "",
        "NAN",
        "NONE"
    ]:
        return ""

    if value in [
        "DAT_DMY",
        "LDAT_DMY",
        "DAT_Y",
        "DAT_M",
        "DAT_D"
    ]:
        return "DATE"

    if value in [
        "TIM",
        "TM",
        "DTTM"
    ]:
        return "TIME"

    return value


def is_label_field(field_oid):

    field_oid = str(
        field_oid
    ).upper()

    for keyword in [

        "_LBL",
        "LBL_",
        "LABEL",
        "HEADER"

    ]:

        if keyword in field_oid:
            return True

    return False


def normalize_pattern(value):

    value = str(value).upper()

    value = re.sub(
        r"\d+$",
        "*",
        value
    )

    return value


def compare_varoid(
    spec_df,
    als_df
):

    print("\n" + "=" * 60)
    print("USING VAROID NORMALIZATION V3")
    print("=" * 60)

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

        if is_label_field(
            field
        ):
            continue

        spec_row = spec_df[
            spec_df["FieldOID"] == field
        ].iloc[0]

        als_row = als_df[
            als_df["FieldOID"] == field
        ].iloc[0]

        spec_varoid = normalize_varoid(

            spec_row.get(
                "VarOID",
                ""
            )

        )

        als_varoid = normalize_varoid(

            als_row.get(
                "VariableOID",
                ""
            )

        )

        if (
            spec_varoid == ""
            or
            als_varoid == ""
        ):
            continue

        if spec_varoid != als_varoid:

            mismatches.append({

                "FieldOID": field,

                "Spec VarOID":
                spec_varoid,

                "ALS VariableOID":
                als_varoid,

                "Pattern":
                f"{normalize_pattern(spec_varoid)} -> {normalize_pattern(als_varoid)}"

            })

    result = pd.DataFrame(
        mismatches
    )

    if len(result) > 0:

        pattern_summary = (

            result
            .groupby("Pattern")
            .size()
            .reset_index(
                name="Count"
            )
            .sort_values(
                "Count",
                ascending=False
            )

        )

        print(
            f"\nVarOID Issues Found = {len(result)}"
        )

        print(
            "\nTop Patterns:"
        )

        print(
            pattern_summary.head(20)
        )

        pattern_summary.to_excel(
            "output/varoid_patterns.xlsx",
            index=False
        )

    result.to_excel(
        "output/varoid_mismatches.xlsx",
        index=False
    )

    print(
        "\nSaved output/varoid_mismatches.xlsx"
    )

    return result