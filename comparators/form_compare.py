import pandas as pd
import re


def normalize_spec_form(form_name):

    form_name = str(
        form_name
    ).strip().upper()

    # Extract leading form code

    match = re.match(
        r'^([A-Z]+[0-9]*)',
        form_name
    )

    if match:

        return match.group(1)

    return form_name


def normalize_als_form(form_name):

    return str(
        form_name
    ).strip().upper()


def compare_forms(
    spec_df,
    als_df
):

    spec_forms = set(

        spec_df["Form"]
        .dropna()
        .apply(
            normalize_spec_form
        )

    )

    als_forms = set(

        als_df["FormOID"]
        .dropna()
        .apply(
            normalize_als_form
        )

    )

    matched_forms = sorted(
        spec_forms.intersection(
            als_forms
        )
    )

    missing_forms = sorted(
        spec_forms - als_forms
    )

    extra_forms = sorted(
        als_forms - spec_forms
    )

    matched_df = pd.DataFrame({

        "FormOID":
        matched_forms,

        "Status":
        "Match"

    })

    missing_df = pd.DataFrame({

        "FormOID":
        missing_forms,

        "Status":
        "Missing in ALS"

    })

    extra_df = pd.DataFrame({

        "FormOID":
        extra_forms,

        "Status":
        "Extra in ALS"

    })

    print("\n" + "=" * 60)
    print("FORM COMPARISON")
    print("=" * 60)

    print(
        f"Matched Forms = {len(matched_df)}"
    )

    print(
        f"Missing Forms = {len(missing_df)}"
    )

    print(
        f"Extra Forms = {len(extra_df)}"
    )

    if len(missing_df) > 0:

        print("\nMissing Forms:")
        print(missing_df)

    if len(extra_df) > 0:

        print("\nExtra Forms:")
        print(extra_df)

    return (

        matched_df,
        missing_df,
        extra_df

    )