import os
import pandas as pd
import streamlit as st

from extractors.extract_spec import extract_spec_fields
from extractors.extract_als import extract_als_fields

from comparators.compare_fields import compare_fields

from reports.generate_report import generate_report

st.set_page_config(
    page_title="Spreadsheet Comparator",
    page_icon="📊",
    layout="wide"
)

st.title(
    "📊 Spreadsheet Comparator v2.0"
)

st.write(
    """
    Upload a Specification file and an ALS file.
    The application will compare them and generate a reconciliation report.
    """
)

os.makedirs(
    "uploads",
    exist_ok=True
)

os.makedirs(
    "output",
    exist_ok=True
)

col1, col2 = st.columns(2)

with col1:

    spec_file = st.file_uploader(
        "Upload Specification",
        type=["xlsx", "xlsm"]
    )

with col2:

    als_file = st.file_uploader(
        "Upload ALS",
        type=["xls"]
    )

if st.button("🚀 Compare"):

    if spec_file is None:

        st.error(
            "Please upload Specification"
        )

    elif als_file is None:

        st.error(
            "Please upload ALS"
        )

    else:

        spec_path = os.path.join(
            "uploads",
            spec_file.name
        )

        als_path = os.path.join(
            "uploads",
            als_file.name
        )

        with open(
            spec_path,
            "wb"
        ) as f:

            f.write(
                spec_file.getbuffer()
            )

        with open(
            als_path,
            "wb"
        ) as f:

            f.write(
                als_file.getbuffer()
            )

        try:

            st.info(
                "Extracting Specification..."
            )

            spec_df = extract_spec_fields(
                spec_path
            )

            st.info(
                "Extracting ALS..."
            )

            als_df = extract_als_fields(
                als_path
            )

            st.info(
                "Comparing..."
            )

            (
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

            ) = compare_fields(
                spec_df,
                als_df
            )

            report_file = generate_report(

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

            st.success(
                f"""
                ✅ Comparison Complete

                Matched Fields: {summary['matched_count']}
                | Missing Fields: {summary['missing_count']}
                | Metadata Issues: {summary['metadata_count']}
                | VarOID Issues: {summary['varoid_count']}
                """
            )

            if summary["metadata_count"] < 50:

                st.success(
                    "Metadata Quality: Excellent"
                )

            elif summary["metadata_count"] < 150:

                st.warning(
                    "Metadata Quality: Good"
                )

            else:

                st.error(
                    "Metadata Quality: Needs Review"
                )

            # =====================================
            # Metrics
            # =====================================

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Missing Fields",
                summary["missing_count"]
            )

            c2.metric(
                "Metadata Issues",
                summary["metadata_count"]
            )

            c3.metric(
                "VarOID Issues",
                summary["varoid_count"]
            )

            c4.metric(
                "Missing Forms",
                summary["form_missing"]
            )

            # =====================================
            # Charts
            # =====================================

            st.subheader(
                "📊 Metadata Breakdown"
            )

            st.bar_chart(
                metadata_summary_df.set_index(
                    "Attribute"
                )
            )

            chart_df = pd.DataFrame({

                "Category": [

                    "Missing Fields",
                    "Metadata Issues",
                    "VarOID Issues"

                ],

                "Count": [

                    summary["missing_count"],
                    summary["metadata_count"],
                    summary["varoid_count"]

                ]

            })

            st.subheader(
                "📈 Overall Issues"
            )

            st.bar_chart(
                chart_df.set_index(
                    "Category"
                )
            )

            # =====================================
            # Top Problem Fields
            # =====================================

            top_fields = (

                metadata_df
                .groupby(
                    "FieldOID"
                )
                .size()
                .reset_index(
                    name="Issue Count"
                )
                .sort_values(
                    "Issue Count",
                    ascending=False
                )
                .head(10)

            )

            st.subheader(
                "🔥 Top 10 Problem Fields"
            )

            st.dataframe(
                top_fields,
                width="stretch"
            )

            # =====================================
            # Forms
            # =====================================

            if len(
                missing_forms_df
            ) > 0:

                st.subheader(
                    "Missing Forms"
                )

                st.dataframe(
                    missing_forms_df,
                    width="stretch"
                )

            if len(
                extra_forms_df
            ) > 0:

                st.subheader(
                    "Extra Forms"
                )

                st.dataframe(
                    extra_forms_df,
                    width="stretch"
                )

            # =====================================
            # VarOID
            # =====================================

            st.subheader(
                "VarOID Issues"
            )

            st.dataframe(
                varoid_df,
                width="stretch"
            )

            # =====================================
            # Metadata Filter
            # =====================================

            st.subheader(
                "Metadata Issues"
            )

            selected_type = st.selectbox(

                "Filter Metadata Issues",

                [

                    "All",
                    "ControlType",
                    "DataFormat",
                    "Dictionary",
                    "Required"

                ]

            )

            filtered_metadata = metadata_df

            if selected_type != "All":

                filtered_metadata = metadata_df[

                    metadata_df["Attribute"]
                    == selected_type

                ]

            st.dataframe(
                filtered_metadata,
                width="stretch"
            )

            # =====================================
            # Missing Fields
            # =====================================

            st.subheader(
                "Missing Fields"
            )

            st.dataframe(
                missing_df,
                width="stretch"
            )

            # =====================================
            # Download
            # =====================================

            with open(
                report_file,
                "rb"
            ) as file:

                st.download_button(

                    label="📥 Download Report",

                    data=file,

                    file_name="comparison_report.xlsx",

                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

                )

        except Exception as e:

            st.error(
                f"Error: {str(e)}"
            )

            st.exception(e)