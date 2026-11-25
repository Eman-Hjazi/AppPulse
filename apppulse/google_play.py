
from typing import Any, Dict, List

from google_play_scraper import search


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
