import pandas as pd
import streamlit as st


def scrape_google_play_reviews(
    app_id="com.whatsapp",
    lang="en",
    country="us",
    count=50,
    output_csv="google_play_reviews.csv",
):
    """Fetch live Google Play Store reviews using `google-play-scraper`."""
    from google_play_scraper import Sort, reviews

    print(f"\nConnecting to Google Play Store for '{app_id}'...")
    result, _ = reviews(
        app_id,
        lang=lang,
        country=country,
        sort=Sort.NEWEST,
        count=count,
    )

    raw_df = pd.DataFrame(result)
    clean_df = raw_df[["reviewId", "userName", "score", "content", "thumbsUpCount", "at"]].copy()
    clean_df["content"] = clean_df["content"].fillna("")
    clean_df["comment_length"] = clean_df["content"].str.len()
    clean_df["sentiment"] = clean_df["score"].apply(
        lambda s: "Positive" if s >= 4 else ("Neutral" if s == 3 else "Negative")
    )
    clean_df["is_negative"] = (clean_df["score"] <= 2).astype(int)

    clean_df.to_csv(output_csv, index=False, encoding="utf-8-sig")
    print(f"[2] Fetched {len(clean_df)} Google Play reviews -> {output_csv}")
    print(clean_df[["userName", "score", "sentiment", "comment_length", "is_negative"]].head(5).to_string(index=False))
    return clean_df


if __name__ == "__main__":
    try:
        scrape_books_catalog(pages=2)
    except Exception as exc:
        print(f"[Warning] Books catalog fetch skipped: {exc}")

    try:
        scrape_google_play_reviews(app_id="com.whatsapp", lang="en", country="us", count=50)
    except Exception as exc:
        print(f"[Warning] Google Play fetch skipped: {exc}")
