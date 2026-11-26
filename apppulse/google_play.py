
from typing import Any, Dict, List

from google_play_scraper import Sort, reviews, search

def search_apps(
    query: str,
    lang: str = "en",
    country: str = "us",
    limit: int = 10,
) -> List[Dict[str, Any]]:
    """
    Search Google Play and return valid application results.
    """

    # 1. Validate the search query
    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty.")

    # 2. Validate the number of results
    if not 1 <= limit <= 30:
        raise ValueError("Limit must be between 1 and 30.")

    # 3. Fetch applications from Google Play
    raw_results = search(
        query,
        lang=lang,
        country=country,
        n_hits=limit,
    )

    # 4. Keep only applications with valid app IDs
    valid_results = []
    seen_ids = set()

    for app in raw_results:
        app_id = app.get("appId")

        if not app_id or app_id in seen_ids:
            continue

        seen_ids.add(app_id)
        valid_results.append(app)

    # 5. Return the valid results
    return valid_results



def fetch_reviews(
    app_id: str,
    lang: str = "en",
    country: str = "us",
    count: int = 100,
) -> List[Dict[str, Any]]:
    """
    Fetch the latest reviews for a Google Play application.
    """

    # 1. Validate the application ID
    app_id = app_id.strip()

    if not app_id:
        raise ValueError("Application ID cannot be empty.")

    # 2. Validate the requested number of reviews
    if count < 1:
        raise ValueError("Review count must be at least 1.")

    # 3. Fetch the latest reviews from Google Play
    review_data, _ = reviews(
        app_id,
        lang=lang,
        country=country,
        sort=Sort.NEWEST,
        count=count,
    )

    # 4. Return the collected reviews
    return review_data