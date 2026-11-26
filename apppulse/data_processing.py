from typing import Any, Dict, List

import pandas as pd


def create_reviews_dataframe(
    reviews_data: List[Dict[str, Any]],
    app_name: str,
) -> pd.DataFrame:
    """
    Convert application reviews into a DataFrame
    and add the application name.
    """

    # 1. Convert reviews into a DataFrame
    reviews_df = pd.DataFrame(reviews_data)

    # 2. Add the application name
    reviews_df["app_name"] = app_name

    # 3. Return the prepared DataFrame
    return reviews_df


def clean_reviews_dataframe(
    reviews_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Normalize review text while preserving the original data.
    """

    # 1. Create a copy of the original DataFrame
    cleaned_df = reviews_df.copy()

    # 2. Normalize the review text
    cleaned_df["content_clean"] = (
        cleaned_df["content"]
        .str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    # 3. Return the cleaned DataFrame
    return cleaned_df
