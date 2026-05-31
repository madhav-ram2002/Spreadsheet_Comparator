import pandas as pd

from comparators.metadata_compare import compare_metadata
from comparators.varoid_compare import compare_varoid
from comparators.form_compare import compare_forms


def compare_fields(
    spec_df,
    als_df
):

    spec_df["FieldOID"] = (
        spec_df["FieldOID"]
        .astype(str)
        .str.strip()
    )

    als_df["FieldOID"] = (
        als_df["FieldOID"]
        .astype(str)
        .str.strip()
    )

    spec_fields = set(
        spec_df["FieldOID"]
    )

    als_fields = set(
        als_df["FieldOID"]
    )

    matched_fields = (
        spec_fields.intersection(
            als_fields
        )
    )

    missing_fields = (
        spec_fields - als_fields
    )

    extra_fields = (
        als_fields - spec_fields
    )

    matched_df = pd.DataFrame({

        "FieldOID":
        sorted(
            matched_fields
        )

    })

    missing_df = spec_df[
        spec_df["FieldOID"]
        .isin(
            missing_fields
        )
    ].copy()

    missing_df["Status"] = (
        "Missing in ALS"
    )

    extra_df = pd.DataFrame({

        "FieldOID":
        sorted(
            extra_fields
        ),

        "Status":
        "Extra in ALS"

    })

    metadata_df = compare_metadata(
        spec_df,
        als_df
    )

    varoid_df = compare_varoid(
        spec_df,
        als_df
    )

    (
        matched_forms_df,
        missing_forms_df,
        extra_forms_df

    ) = compare_forms(
        spec_df,
        als_df
    )

    metadata_summary_df = (
        metadata_df
        .groupby("Attribute")
        .size()
        .reset_index(name="Count")
    )

    summary = {

        "spec_count":
        len(spec_fields),

        "als_count":
        len(als_fields),

        "matched_count":
        len(matched_df),

        "missing_count":
        len(missing_df),

        "extra_count":
        len(extra_df),

        "metadata_count":
        len(metadata_df),

        "varoid_count":
        len(varoid_df),

        "form_missing":
        len(missing_forms_df),

        "form_extra":
        len(extra_forms_df)

    }

    return (

        matched_df,
        missing_df,
        extra_df,

        metadata_df,
        metadata_summary_df,

        varoid_df,

        matched_forms_df,
        missing_forms_df,
        extra_forms_df,

        summary

    )