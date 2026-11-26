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
