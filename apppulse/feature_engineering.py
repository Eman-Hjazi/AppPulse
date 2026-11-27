
import pandas as pd
import re

def add_comment_length(
    reviews_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Add the number of characters in each cleaned review.
    """

    # 1. Create a copy of the original DataFrame
    featured_df = reviews_df.copy()

    # 2. Calculate the length of each cleaned review
    featured_df["comment_length"] = (
        featured_df["content_clean"]
        .fillna("")
        .str.len()
    )

    # 3. Return the DataFrame with the new feature
    return featured_df



def add_exclamation_count(
    reviews_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Count exclamation marks in each cleaned review.
    """

    # 1. Create a copy of the DataFrame
    featured_df = reviews_df.copy()

    # 2. Count exclamation marks in each review
    featured_df["exclamation_count"] = (
        featured_df["content_clean"]
        .fillna("")
        .str.count("!")
    )

    # 3. Return the DataFrame with the new feature
    return featured_df



CRITICAL_KEYWORDS = [
    "crash",
    "crashes",
    "crashed",
    "crashing",
    "freeze",
    "freezes",
    "frozen",
    "freezing",
    "bug",
    "bugs",
    "error",
    "errors",
    "fail",
    "failed",
    "failure",
    "not working",
    "does not work",
    "doesn't work",
    "stuck",
    "lag",
    "lagging",
    "login issue",
    "cannot login",
    "can't login",
    "black screen",
    "disconnect",
    "disconnected",
]


def add_critical_keyword_count(
    reviews_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Count critical technical keywords in each review.
    """

    # 1. Create a copy of the original DataFrame
    featured_df = reviews_df.copy()

    # 2. Build a pattern from the critical keywords
    keyword_pattern = (
        r"\b(?:"
        + "|".join(
            re.escape(keyword)
            for keyword in CRITICAL_KEYWORDS
        )
        + r")\b"
    )

    # 3. Count critical keywords in each cleaned review
    featured_df["critical_keyword_count"] = (
        featured_df["content_clean"]
        .fillna("")
        .str.lower()
        .str.count(keyword_pattern)
    )

    # 4. Return the DataFrame
    return featured_df


def add_review_hour(
    reviews_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Extract the posting hour from each review timestamp.
    """

    # 1. Create a copy of the original DataFrame
    featured_df = reviews_df.copy()

    # 2. Convert the review timestamp to datetime
    review_dates = pd.to_datetime(
        featured_df["at"],
        errors="coerce",
    )

    # 3. Extract the hour
    featured_df["review_hour"] = review_dates.dt.hour

    # 4. Return the DataFrame
    return featured_df



def add_critical_label(
    reviews_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Label reviews as critical or non-critical.
    """

    # 1. Create a copy of the original DataFrame
    featured_df = reviews_df.copy()

    # 2. Convert scores to numeric values
    scores = pd.to_numeric(
        featured_df["score"],
        errors="coerce",
    )

    # 3. Validate review scores
    if scores.isna().any():
        raise ValueError(
            "Some reviews have missing or invalid scores."
        )

    # 4. Create the target variable
    featured_df["is_critical"] = (
        scores <= 2
    ).astype(int)

    # 5. Return the DataFrame
    return featured_df
