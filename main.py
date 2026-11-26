
import streamlit as st

from apppulse.google_play import search_apps


# --------------------------------------------------
# 1. Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="AppPulse",
    page_icon="📱",
    layout="wide"
)

st.title("📱 AppPulse")
st.subheader("Mobile App Review Intelligence & Competitor Analysis")

st.write(
    "Search Google Play to find mobile applications "
    "and select the application you want to analyze."
)


# --------------------------------------------------
# 2. Initialize Session State
# --------------------------------------------------

if "search_results" not in st.session_state:
    st.session_state["search_results"] = []


# --------------------------------------------------
# 3. Search Input
# --------------------------------------------------

query = st.text_input(
    "Application Name",
    placeholder="Example: WhatsApp, Telegram, Talabat..."
)


# --------------------------------------------------
# 4. Search Button
# --------------------------------------------------

if st.button("🔍 Search Google Play", type="primary"):

    if not query.strip():

        st.warning("Please enter an application name.")

    else:

        try:

            with st.spinner("Searching Google Play..."):

                results = search_apps(
                    query=query,
                    lang="en",
                    country="us",
                    limit=10
                )

            st.session_state["search_results"] = results

            # Reset previous selection after a new search
            st.session_state.pop("selected_app_index", None)

            if results:
                st.success(
                    f"Found {len(results)} valid applications."
                )
            else:
                st.info("No valid applications were found.")

        except ValueError as error:

            st.warning(str(error))

        except Exception as error:

            st.error("Unable to complete the search.")

            with st.expander("Technical details"):
                st.code(f"{type(error).__name__}: {error}")


# --------------------------------------------------
# 5. Display Search Results
# --------------------------------------------------

results = st.session_state["search_results"]


if results:

    st.divider()

    st.subheader("Search Results")

    def format_app_option(index):

        app = results[index]

        title = app.get("title") or "Unknown Application"

        developer = app.get("developer") or "Unknown Developer"

        score = app.get("score")

        rating = (
            f"{score:.2f}/5"
            if isinstance(score, (int, float))
            else "No rating"
        )

        return f"{title} | {developer} | ⭐ {rating}"


    selected_index = st.selectbox(
        "Choose the correct application",

        options=list(range(len(results))),

        format_func=format_app_option,

        key="selected_app_index"
    )


    # --------------------------------------------------
    # 6. Display Selected Application
    # --------------------------------------------------

    selected_app = results[selected_index]

    st.divider()

    st.subheader("Selected Application")

    col1, col2 = st.columns([1, 3])

    with col1:

        icon_url = selected_app.get("icon")

        if icon_url:
            st.image(icon_url, width=110)

    with col2:

        st.markdown(f"### {selected_app.get('title')}")

        st.write(
            f"Developer: {selected_app.get('developer', 'Unknown')}"
        )

        st.write(
            f"Category: {selected_app.get('genre', 'Unknown')}"
        )


    metric1, metric2, metric3 = st.columns(3)

    score = selected_app.get("score")

    rating = (
        f"{score:.2f}/5"
        if isinstance(score, (int, float))
        else "N/A"
    )

    metric1.metric("Google Play Rating", rating)

    metric2.metric(
        "Installs",
        selected_app.get("installs", "N/A")
    )

    metric3.metric(
        "Price",
        selected_app.get("price", "N/A")
    )


    st.write("Application ID")

    st.code(selected_app["appId"])

    st.success(
        "Application selected successfully. "
        "Its App ID will be used to collect reviews."
    )
