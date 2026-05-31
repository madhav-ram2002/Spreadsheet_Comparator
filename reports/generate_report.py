import pandas as pd
from datetime import datetime

from openpyxl.styles import Font
from openpyxl.styles import PatternFill


def generate_report(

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

):

    output_file = (
        "output/comparison_report.xlsx"
    )

    # ==================================
    # Quality Scores
    # ==================================

    field_score = round(

        (
            summary["matched_count"]
            /
            summary["spec_count"]
        ) * 100,

        2

    )

    form_score = 100.0

    metadata_score = round(

        (
            1 -
            (
                summary["metadata_count"]
                /
                summary["matched_count"]
            )
        ) * 100,

        2

    )

    varoid_score = round(

        (
            1 -
            (
                summary["varoid_count"]
                /
                summary["matched_count"]
            )
        ) * 100,

        2

    )

    overall_score = round(

        (
            field_score
            +
            form_score
            +
            metadata_score
            +
            varoid_score
        ) / 4,

        2

    )

    # ==================================
    # Executive Summary
    # ==================================

    executive_df = pd.DataFrame({

        "Metric": [

            "Generated On",
            "Tool Version",

            "Field Match Score %",
            "Form Match Score %",
            "Metadata Quality %",
            "VarOID Quality %",
            "Overall Quality Score %"

        ],

        "Value": [

            datetime.now().strftime(
                "%d-%b-%Y %H:%M"
            ),

            "2.0",

            field_score,
            form_score,
            metadata_score,
            varoid_score,
            overall_score

        ]

    })

    # ==================================
    # VarOID Pattern Summary
    # ==================================

    if (
        len(varoid_df) > 0
        and
        "Pattern" in varoid_df.columns
    ):

        pattern_df = (

            varoid_df
            .groupby(
                "Pattern"
            )
            .size()
            .reset_index(
                name="Count"
            )
            .sort_values(
                "Count",
                ascending=False
            )

        )

    else:

        pattern_df = pd.DataFrame()

    # ==================================
    # Create Report
    # ==================================

    with pd.ExcelWriter(
        output_file,
        engine="openpyxl"
    ) as writer:

        executive_df.to_excel(
            writer,
            sheet_name="Executive Summary",
            index=False
        )

        pd.DataFrame({

            "Metric": [

                "Spec Fields",
                "ALS Fields",

                "Matched Fields",
                "Missing Fields",
                "Extra Fields",

                "Metadata Issues",
                "VarOID Issues",

                "Missing Forms",
                "Extra Forms"

            ],

            "Count": [

                summary["spec_count"],
                summary["als_count"],

                summary["matched_count"],
                summary["missing_count"],
                summary["extra_count"],

                summary["metadata_count"],
                summary["varoid_count"],

                summary["form_missing"],
                summary["form_extra"]

            ]

        }).to_excel(

            writer,
            sheet_name="Summary",
            index=False

        )

        metadata_summary_df.to_excel(
            writer,
            sheet_name="Metadata Summary",
            index=False
        )

        pattern_df.to_excel(
            writer,
            sheet_name="VarOID Patterns",
            index=False
        )

        matched_df.to_excel(
            writer,
            sheet_name="Matched Fields",
            index=False
        )

        missing_df.to_excel(
            writer,
            sheet_name="Missing Fields",
            index=False
        )

        extra_df.to_excel(
            writer,
            sheet_name="Extra Fields",
            index=False
        )

        metadata_df.to_excel(
            writer,
            sheet_name="Metadata Mismatches",
            index=False
        )

        varoid_df.to_excel(
            writer,
            sheet_name="VarOID Mismatch",
            index=False
        )

        matched_forms_df.to_excel(
            writer,
            sheet_name="Matched Forms",
            index=False
        )

        missing_forms_df.to_excel(
            writer,
            sheet_name="Missing Forms",
            index=False
        )

        extra_forms_df.to_excel(
            writer,
            sheet_name="Extra Forms",
            index=False
        )

        # ==================================
        # Excel Formatting
        # ==================================

        workbook = writer.book

        for sheet in workbook.worksheets:

            sheet.freeze_panes = "A2"

            for cell in sheet[1]:

                cell.font = Font(
                    bold=True
                )

                cell.fill = PatternFill(
                    fill_type="solid",
                    fgColor="D9EAD3"
                )

            for column in sheet.columns:

                max_length = 0

                column_letter = column[0].column_letter

                for cell in column:

                    try:

                        if cell.value:

                            max_length = max(
                                max_length,
                                len(
                                    str(
                                        cell.value
                                    )
                                )
                            )

                    except:
                        pass

                sheet.column_dimensions[
                    column_letter
                ].width = max_length + 3

    return output_file