import pandas as pd


def create_competitor_summary(reviews_df: pd.DataFrame) -> pd.DataFrame:

    # Required columns for competitor analysis
    required_columns = [
        "app_name",
        "score",
        "is_critical",
    ]

    # Check whether all required columns exist
    missing_columns = [
        column
        for column in required_columns
        if column not in reviews_df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Create a separate DataFrame for analysis
    summary_source = reviews_df[required_columns].copy()

    # Convert columns to numeric values
    summary_source["score"] = pd.to_numeric(
        summary_source["score"],
        errors="coerce",
    )

    summary_source["is_critical"] = pd.to_numeric(
        summary_source["is_critical"],
        errors="coerce",
    )

    # Remove rows with missing required values
    summary_source = summary_source.dropna(
        subset=required_columns
    )

    if summary_source.empty:
        raise ValueError(
            "No valid reviews are available for competitor analysis."
        )

    # Calculate performance metrics for each application
    competitor_summary = (
        summary_source
        .groupby("app_name", as_index=False)
        .agg(
            average_rating=("score", "mean"),
            review_count=("app_name", "size"),
            critical_reviews=("is_critical", "sum"),
            critical_review_rate=("is_critical", "mean"),
        )
    )

    # Convert critical review rate to a percentage
    competitor_summary["critical_review_rate"] *= 100

    return competitor_summary