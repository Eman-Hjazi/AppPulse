import pandas as pd
import streamlit as st
from apppulse.gemini_report import generate_executive_report
from apppulse.google_play import search_apps, fetch_reviews
from markdown_it import MarkdownIt
from apppulse.data_processing import (
    create_reviews_dataframe,
    clean_reviews_dataframe,
)

from apppulse.feature_engineering import (
    add_comment_length,
    add_exclamation_count,
    add_critical_keyword_count,
    add_review_hour,
    add_critical_label,
)

from apppulse.modeling import benchmark_models

from apppulse.analytics import create_competitor_summary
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


# Store the selected primary application
if "primary_app" not in st.session_state:
    st.session_state["primary_app"] = None

# Store competitor search results
if "competitor_search_results" not in st.session_state:
    st.session_state["competitor_search_results"] = []

# Store selected competitor applications
if "competitor_apps" not in st.session_state:
    st.session_state["competitor_apps"] = []

# Store the primary application's review count
if "primary_review_count" not in st.session_state:
    st.session_state["primary_review_count"] = 100

# Store the collected and cleaned reviews
if "collected_reviews_df" not in st.session_state:
    st.session_state["collected_reviews_df"] = None

# Store errors encountered during collection
if "collection_errors" not in st.session_state:
    st.session_state["collection_errors"] = []

# Store the configuration used for the last collection
if "collection_config" not in st.session_state:
    st.session_state["collection_config"] = None

# Store model benchmarking results
if "model_benchmark_results" not in st.session_state:
    st.session_state["model_benchmark_results"] = None

# Store the generated executive report
if "executive_report" not in st.session_state:
    st.session_state["executive_report"] = None
# --------------------------------------------------
# 3. Two-Column Application Selection
# --------------------------------------------------

primary_col, competitor_col = st.columns(2, gap="large")


# ==================================================
# LEFT COLUMN: PRIMARY APPLICATION
# ==================================================

with primary_col:

    st.subheader("01. Primary Application")

    query = st.text_input(
        "Search for your application",
        placeholder="Example: WhatsApp, Telegram, Talabat...",
        key="primary_query",
    )

    if st.button(
        "🔍 Search Primary App",
        type="primary",
        key="search_primary_button",
        width="stretch",
    ):

        if not query.strip():

            st.warning("Please enter an application name.")

        else:

            try:
                with st.spinner("Searching Google Play..."):

                    results = search_apps(
                        query=query,
                        lang="en",
                        country="us",
                        limit=10,
                    )

                st.session_state["search_results"] = results

                st.session_state.pop(
                    "selected_app_index",
                    None,
                )

                if results:
                    st.success(
                        f"Found {len(results)} applications."
                    )
                else:
                    st.info("No applications found.")

            except Exception as error:

                st.error("Unable to complete the search.")

                with st.expander("Technical details"):
                    st.code(f"{type(error).__name__}: {error}")


    # Display primary search results

    results = st.session_state["search_results"]

    if results:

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
            "Choose your primary application",
            options=list(range(len(results))),
            format_func=format_app_option,
            key="selected_app_index",
        )

        selected_app = results[selected_index]

        selected_app_id = selected_app.get("appId")

        primary_changed = (
            st.session_state["primary_app"] is None
            or st.session_state["primary_app"]["app_id"]
            != selected_app_id
        )

        if primary_changed:

            st.session_state["primary_review_count"] = 100

            st.session_state["competitor_apps"] = []

            st.session_state["competitor_search_results"] = []

            st.session_state.pop(
                "selected_competitor_index",
                None,
            )

        # Store the selected application's information

        st.session_state["primary_app"] = {
            "app_id": selected_app_id,
            "title": selected_app.get("title") or "Unknown Application",
            "developer": selected_app.get("developer") or "Unknown Developer",
            "icon": selected_app.get("icon"),
            "score": selected_app.get("score"),
            "genre": selected_app.get("genre"),
            "installs": selected_app.get("installs"),
            "review_count": st.session_state["primary_review_count"],
        }


    # Display selected primary application

    primary_app = st.session_state["primary_app"]

    if primary_app:

        with st.container(border=True):

            image_col, info_col = st.columns([1, 3])

            with image_col:

                if primary_app.get("icon"):
                    st.image(
                        primary_app["icon"],
                        width=90,
                    )

            with info_col:

                st.markdown(f"**{primary_app['title']}**")

                st.caption(primary_app["developer"])

                st.caption(
                    f"Category: {primary_app.get('genre') or 'Unknown'}"
                )

                st.caption(
                    f"Rating: {primary_app.get('score') or 'N/A'} / 5"
                )

                st.caption(
                    f"Installs: {primary_app.get('installs') or 'N/A'}"
                )

            st.caption("Application ID")

            st.code(primary_app["app_id"])

            primary_review_count = st.number_input(
                "Number of reviews",
                min_value=1,
                step=10,
                key="primary_review_count",
            )

            primary_app["review_count"] = primary_review_count

    else:

        st.info("Search and select your primary application.")


# ==================================================
# RIGHT COLUMN: COMPETITOR SEARCH
# ==================================================

with competitor_col:

    st.subheader("02. Competitor Search")

    competitor_query = st.text_input(
        "Search for competitor applications",
        placeholder="Example: Wolt, Uber Eats, DoorDash...",
        key="competitor_query",
    )

    if st.button(
        "🔍 Search Competitors",
        key="search_competitors_button",
        width="stretch",
    ):

        if not competitor_query.strip():

            st.warning("Please enter a competitor name.")

        else:

            try:
                with st.spinner("Searching Google Play..."):

                    competitor_results = search_apps(
                        query=competitor_query,
                        lang="en",
                        country="us",
                        limit=10,
                    )

                st.session_state["competitor_search_results"] = (
                    competitor_results
                )

                st.session_state.pop(
                    "selected_competitor_index",
                    None,
                )

                if competitor_results:
                    st.success(
                        f"Found {len(competitor_results)} applications."
                    )
                else:
                    st.info("No competitors found.")

            except Exception as error:

                st.error("Unable to search for competitors.")

                with st.expander("Technical details"):
                    st.code(f"{type(error).__name__}: {error}")


    # Display competitor search results

    competitor_results = st.session_state[
        "competitor_search_results"
    ]

    if competitor_results:

        def format_competitor_option(index):

            app = competitor_results[index]

            title = app.get("title") or "Unknown Application"
            developer = app.get("developer") or "Unknown Developer"

            score = app.get("score")

            rating = (
                f"{score:.2f}/5"
                if isinstance(score, (int, float))
                else "No rating"
            )

            return f"{title} | {developer} | ⭐ {rating}"


        selected_competitor_index = st.selectbox(
            "Choose a competitor",
            options=list(range(len(competitor_results))),
            format_func=format_competitor_option,
            key="selected_competitor_index",
        )

        selected_competitor = competitor_results[
            selected_competitor_index
        ]

        # Preview selected competitor

        with st.container(border=True):

            image_col, info_col = st.columns([1, 3])

            with image_col:

                if selected_competitor.get("icon"):
                    st.image(
                        selected_competitor["icon"],
                        width=80,
                    )

            with info_col:

                st.markdown(
                    f"**{selected_competitor.get('title')}**"
                )

                st.caption(
                    selected_competitor.get("developer", "Unknown Developer")
                )

                st.caption(
                    f"Rating: {selected_competitor.get('score', 'N/A')}"
                )

            st.caption("Application ID")

            st.code(selected_competitor.get("appId", "N/A"))


        if st.button(
            "➕ Add Competitor",
            key="add_competitor_button",
            width="stretch",
        ):

            competitor_app_id = selected_competitor.get("appId")

            if st.session_state["primary_app"] is None:

                st.warning("Please select a primary application first.")

            elif not competitor_app_id:

                st.warning("This application has no valid App ID.")

            elif competitor_app_id == st.session_state[
                "primary_app"
            ]["app_id"]:

                st.warning(
                    "The primary application cannot be a competitor."
                )

            elif any(
                app["app_id"] == competitor_app_id
                for app in st.session_state["competitor_apps"]
            ):

                st.warning("This competitor is already selected.")

            elif len(st.session_state["competitor_apps"]) >= 4:

                st.warning("You can select a maximum of 4 competitors.")

            else:

                st.session_state["competitor_apps"].append(
                    {
                        "app_id": competitor_app_id,
                        "title": selected_competitor.get("title"),
                        "developer": selected_competitor.get("developer"),
                        "icon": selected_competitor.get("icon"),
                        "score": selected_competitor.get("score"),
                        "genre": selected_competitor.get("genre"),
                        "review_count": 100,
                    }
                )

                st.success("Competitor added successfully.")

    else:

        st.info("Search for an application to add it as a competitor.")


# ==================================================
# 4. SELECTED COMPETITORS
# ==================================================

st.divider()

st.subheader("03. Selected Competitors")

competitors = st.session_state["competitor_apps"]

if competitors:

    competitor_columns = st.columns(2, gap="medium")

    for index, competitor in enumerate(competitors):

        with competitor_columns[index % 2]:

            with st.container(border=True):

                app_id = competitor["app_id"]

                # Initialize this competitor's review count

                review_widget_key = (
                    f"competitor_review_count_{app_id}"
                )

                if review_widget_key not in st.session_state:

                    st.session_state[review_widget_key] = (
                        competitor["review_count"]
                    )

                header_col, remove_col = st.columns([4, 1])

                with header_col:

                    st.markdown(f"**{competitor['title']}**")

                with remove_col:

                    remove_clicked = st.button(
                        "✕",
                        key=f"remove_competitor_{app_id}",
                        help="Remove this competitor",
                    )

                if remove_clicked:

                    st.session_state["competitor_apps"] = [
                        app
                        for app in st.session_state["competitor_apps"]
                        if app["app_id"] != app_id
                    ]

                    st.session_state.pop(
                        review_widget_key,
                        None,
                    )

                    st.rerun()


                image_col, info_col = st.columns([1, 3])

                with image_col:

                    if competitor.get("icon"):

                        st.image(
                            competitor["icon"],
                            width=65,
                        )

                    else:

                        st.write("📱")

                with info_col:

                    st.caption(competitor["developer"])

                    st.caption(f"App ID: {app_id}")


                competitor_review_count = st.number_input(
                    "Number of reviews",
                    min_value=1,
                    step=10,
                    key=review_widget_key,
                )

                competitor["review_count"] = competitor_review_count


    st.divider()

    # Collection summary

    total_reviews = (
        st.session_state["primary_app"]["review_count"]
        + sum(
            app["review_count"]
            for app in st.session_state["competitor_apps"]
        )
        if st.session_state["primary_app"]
        else 0
    )

    summary_col1, summary_col2 = st.columns(2)

    summary_col1.metric(
        "Selected Competitors",
        f"{len(competitors)} / 4",
    )

    summary_col2.metric(
        "Total Requested Reviews",
        total_reviews,
    )

else:

    st.info("No competitors selected yet.")


# --------------------------------------------------
# 5. Selection Validation
# --------------------------------------------------

if len(st.session_state["competitor_apps"]) < 2:

    st.warning(
        "Please select at least 2 competitors to continue."
    )


# ==================================================
# 6. REVIEW COLLECTION
# ==================================================

st.divider()
st.subheader("04. Review Collection")

primary_app = st.session_state["primary_app"]

selected_competitors = st.session_state["competitor_apps"]

# Check whether collection requirements are satisfied

can_collect = (
    primary_app is not None
    and 2 <= len(selected_competitors) <= 4
)


# Build a snapshot of the current collection settings

current_collection_config = None

if can_collect:

    current_collection_config = tuple(
        [
            (
                primary_app["app_id"],
                primary_app["review_count"],
            )
        ]
        + [
            (
                app["app_id"],
                app["review_count"],
            )
            for app in selected_competitors
        ]
    )


# Clear old results when application selections or counts change

if (
    st.session_state["collection_config"]
    != current_collection_config
):

    st.session_state["collected_reviews_df"] = None
    st.session_state["collection_errors"] = []

    # Clear previous model benchmarking results
    st.session_state["model_benchmark_results"] = None

    # Clear the previous executive report
    st.session_state["executive_report"] = None

    st.session_state["collection_config"] = (
        current_collection_config
    )

if not can_collect:

    st.info(
        "Select one primary application and 2 to 4 competitors "
        "before collecting reviews."
    )


# Collect Reviews Button

if st.button(
    "📥 Collect Reviews",
    type="primary",
    width="stretch",
    disabled=not can_collect,
    key="collect_reviews_button",
):
    # Clear previous collection and model results
    st.session_state["collected_reviews_df"] = None
    st.session_state["collection_errors"] = []
    st.session_state["model_benchmark_results"] = None
    st.session_state["executive_report"] = None

    # Continue with review collection
    # Prepare the list of selected applications

    apps_to_collect = [
        primary_app,
        *selected_competitors,
    ]

    review_frames = []
    collection_errors = []

    progress_bar = st.progress(
        0,
        text="Preparing review collection...",
    )

    # Fetch reviews for each selected application

    for index, app in enumerate(apps_to_collect, start=1):

        app_name = app["title"]

        try:

            with st.spinner(
                f"Collecting reviews for {app_name}..."
            ):

                reviews_data = fetch_reviews(
                    app_id=app["app_id"],
                    lang="en",
                    country="us",
                    count=app["review_count"],
                )

            if not reviews_data:

                collection_errors.append(
                    f"{app_name}: No reviews were returned."
                )

            else:

                app_reviews_df = create_reviews_dataframe(
                    reviews_data,
                    app_name,
                )

                review_frames.append(app_reviews_df)

        except Exception as error:

            collection_errors.append(
                f"{app_name}: {type(error).__name__}: {error}"
            )

        progress_bar.progress(
            index / len(apps_to_collect),
            text=f"Processed {app_name}",
        )


    # Combine successful review collections

    if review_frames:

        # Remove columns that contain only missing values
        # within each application's DataFrame

        review_frames_for_concat = [
            frame.dropna(axis=1, how="all")
            for frame in review_frames
        ]

        # Combine the cleaned DataFrames

        combined_reviews_df = pd.concat(
            review_frames_for_concat,
            ignore_index=True,
        )

        cleaned_reviews_df = clean_reviews_dataframe(
            combined_reviews_df
        )

        # Add comment length feature
        featured_reviews_df = add_comment_length(
            cleaned_reviews_df
        )

        featured_reviews_df = add_exclamation_count(
            featured_reviews_df
        )

        featured_reviews_df = add_critical_keyword_count(
            featured_reviews_df
        )

        featured_reviews_df = add_review_hour(
            featured_reviews_df
        )

        featured_reviews_df = add_critical_label(
            featured_reviews_df
        )

        # Store the final featured DataFrame
        st.session_state["collected_reviews_df"] = (
            featured_reviews_df
        )

        st.session_state["collection_errors"] = (
            collection_errors
        )

    else:

        st.session_state["collected_reviews_df"] = None

        st.session_state["collection_errors"] = (
            collection_errors
        )

    progress_bar.empty()


# ==================================================
# 7. DISPLAY COLLECTION RESULTS
# ==================================================

collected_reviews_df = st.session_state[
    "collected_reviews_df"
]

if collected_reviews_df is not None:

    st.success(
        f"Successfully collected "
        f"{len(collected_reviews_df)} reviews."
    )

    # Show actual review counts for each application

    st.markdown("### Collected Reviews per Application")

    actual_review_counts = (
        collected_reviews_df["app_name"]
        .value_counts()
        .rename_axis("Application")
        .reset_index(name="Collected Reviews")
    )

    st.dataframe(
        actual_review_counts,
        width="stretch",
        hide_index=True,
    )

    # Preview the collected review data

    # Preview the collected review data

    with st.expander(
            "عرض عينة من المراجعات المنظفة (Reviews Preview)",
            expanded=False,
    ):
        st.dataframe(
            collected_reviews_df[
                [
                    "app_name",
                    "content",
                    "content_clean",
                    "comment_length",
                    "exclamation_count",
                    "thumbsUpCount",
                    "critical_keyword_count",
                    "review_hour",
                    "score",
                    "is_critical",
                ]
            ],
            width="stretch",
            hide_index=True,
        )

# Display collection errors, if any

for error in st.session_state["collection_errors"]:

    st.warning(error)


# ==================================================
# 8. MODEL BENCHMARKING
# ==================================================

st.divider()
st.subheader("05. Model Benchmarking")

collected_reviews_df = st.session_state[
    "collected_reviews_df"
]

if collected_reviews_df is None:

    st.info(
        "Collect application reviews before training the models."
    )

else:

    if st.button(
        "🤖 Train & Compare Models",
        type="primary",
        width="stretch",
        key="train_models_button",
    ):
        # Clear previous benchmark results before retraining
        st.session_state["model_benchmark_results"] = None
        try:

            with st.spinner(
                "Training and evaluating classification models..."
            ):

                results = benchmark_models(
                    collected_reviews_df
                )

            st.session_state["model_benchmark_results"] = results

            st.success("Model benchmarking completed successfully.")

        except ValueError as error:

            st.warning(str(error))

        except Exception as error:

            st.error("Unable to complete model benchmarking.")

            with st.expander("Technical details"):
                st.code(f"{type(error).__name__}: {error}")


    # Display benchmark results

    benchmark_results = st.session_state[
        "model_benchmark_results"
    ]

    if benchmark_results is not None:

        st.markdown("### Model Comparison")

        comparison_rows = []

        for model_name, metrics in benchmark_results[
            "model_results"
        ].items():

            comparison_rows.append({
                "Model": model_name,
                "Accuracy": metrics["accuracy"],
                "Precision": metrics["precision"],
                "Recall": metrics["recall"],
            })

        comparison_df = pd.DataFrame(comparison_rows)

        st.dataframe(
            comparison_df.style.format({
                "Accuracy": "{:.2%}",
                "Precision": "{:.2%}",
                "Recall": "{:.2%}",
            }),
            width="stretch",
            hide_index=True,
        )

        # Display the winning model

        st.markdown("### Selected Model")

        winner_col1, winner_col2 = st.columns(2)

        winner_col1.metric(
            "Best Model",
            benchmark_results["best_model_name"],
        )

        winner_col2.metric(
            "Best Recall",
            f"{benchmark_results['best_recall']:.2%}",
        )

        # Display confusion matrices

        st.markdown("### Confusion Matrices")

        for model_name, metrics in benchmark_results[
            "model_results"
        ].items():

            st.markdown(f"**{model_name}**")

            matrix_df = pd.DataFrame(
                metrics["confusion_matrix"],
                index=[
                    "Actual Non-Critical",
                    "Actual Critical",
                ],
                columns=[
                    "Predicted Non-Critical",
                    "Predicted Critical",
                ],
            )

            st.dataframe(
                matrix_df,
                width="stretch",
            )

# ==================================================
# 9. COMPETITOR DASHBOARD
# ==================================================

st.divider()
st.subheader("06. Competitor Dashboard")

if collected_reviews_df is None:

    st.info(
        "Collect application reviews before viewing the dashboard."
    )

else:

    try:

        # Create competitor performance summary
        competitor_summary_df = create_competitor_summary(
            collected_reviews_df
        )

        # ------------------------------------------
        # Performance Metric Cards
        # ------------------------------------------

        st.markdown("### Application Performance")

        # Display up to 3 application cards per row
        for start_index in range(
            0,
            len(competitor_summary_df),
            3,
        ):

            metric_columns = st.columns(3)

            current_apps = competitor_summary_df.iloc[
                start_index:start_index + 3
            ]

            for metric_column, (_, app_row) in zip(
                metric_columns,
                current_apps.iterrows(),
            ):

                with metric_column:

                    with st.container(border=True):

                        st.markdown(
                            f"**{app_row['app_name']}**"
                        )

                        st.metric(
                            "Average Rating",
                            f"{app_row['average_rating']:.2f} / 5",
                        )

                        st.metric(
                            "Critical Review Rate",
                            f"{app_row['critical_review_rate']:.1f}%",
                        )

                        st.caption(
                            f"Reviews analyzed: "
                            f"{int(app_row['review_count'])}"
                        )


        # ------------------------------------------
        # Average Rating Comparison
        # ------------------------------------------

        st.markdown("### Average Rating Comparison")

        rating_chart_df = (
            competitor_summary_df
            .set_index("app_name")[["average_rating"]]
            .rename(
                columns={
                    "average_rating": "Average Rating"
                }
            )
        )

        st.bar_chart(rating_chart_df)


        # ------------------------------------------
        # Critical Review Rate Comparison
        # ------------------------------------------

        st.markdown("### Critical Review Rate Comparison")

        critical_chart_df = (
            competitor_summary_df
            .set_index("app_name")[["critical_review_rate"]]
            .rename(
                columns={
                    "critical_review_rate": "Critical Review Rate (%)"
                }
            )
        )

        st.bar_chart(critical_chart_df)


    except ValueError as error:

        st.warning(str(error))



# ==================================================
# 10. LIVE TRIAGE
# ==================================================

st.divider()
st.subheader("07. Live Triage")

# Retrieve the collected reviews and benchmark results
collected_reviews_df = st.session_state["collected_reviews_df"]

benchmark_results = st.session_state["model_benchmark_results"]


if collected_reviews_df is None:

    st.info(
        "Collect application reviews before testing a new comment."
    )

elif benchmark_results is None:

    st.info(
        "Train and compare the models before testing a new comment."
    )

else:

    # Retrieve the selected model
    best_model = benchmark_results["best_model"]

    st.markdown(
        f"Selected model: **{benchmark_results['best_model_name']}**"
    )

    st.write(
        "Enter a new review below to estimate its critical risk."
    )

    # ------------------------------------------
    # New Review Form
    # ------------------------------------------

    with st.form("live_triage_form"):

        new_comment = st.text_area(
            "Enter a new application review",
            placeholder=(
                "Example: The app crashes every time "
                "I try to log in!"
            ),
            height=120,
        )

        submitted = st.form_submit_button(
            "Analyze Comment",
            type="primary",
            width="stretch",
        )


    # ------------------------------------------
    # Process the New Review
    # ------------------------------------------

    if submitted:

        if not new_comment.strip():

            st.warning("Please enter a review before analyzing it.")

        else:

            try:

                # Create a DataFrame for the new review
                new_review_df = pd.DataFrame({
                    "content": [new_comment],
                    "thumbsUpCount": [0],
                    "at": [pd.Timestamp.now()],
                })

                # Apply the same text cleaning process
                new_review_df = clean_reviews_dataframe(
                    new_review_df
                )


                # Apply the same feature engineering steps
                new_review_df = add_comment_length(
                    new_review_df
                )

                new_review_df = add_exclamation_count(
                    new_review_df
                )

                new_review_df = add_critical_keyword_count(
                    new_review_df
                )

                new_review_df = add_review_hour(
                    new_review_df
                )

                st.caption(
                    f"Detected critical keywords: "
                    f"{int(new_review_df['critical_keyword_count'].iloc[0])}"
                )

                # Select the exact features used during training
                model_features = benchmark_results["feature_columns"]

                prediction_input = new_review_df[
                    model_features
                ]

                # Predict the review class
                prediction = best_model.predict(
                    prediction_input
                )[0]

                # Calculate class probabilities
                probabilities = best_model.predict_proba(
                    prediction_input
                )[0]

                # Get the probability of the critical class (1)
                critical_class_index = list(
                    best_model.classes_
                ).index(1)

                critical_probability = probabilities[
                    critical_class_index
                ]

                # ----------------------------------
                # Display Prediction Results
                # ----------------------------------

                st.markdown("### Analysis Result")

                result_col1, result_col2 = st.columns(2)

                with result_col1:

                    st.metric(
                        "Critical Risk Probability",
                        f"{critical_probability:.1%}",
                    )

                with result_col2:

                    prediction_label = (
                        "Critical"
                        if prediction == 1
                        else "Non-Critical"
                    )

                    st.metric(
                        "Predicted Class",
                        prediction_label,
                    )

                if prediction == 1:

                    st.error(
                        "The model classified this review "
                        "as a critical complaint."
                    )

                else:

                    st.success(
                        "The model classified this review "
                        "as a non-critical complaint."
                    )

            except Exception as error:

                st.error("Unable to analyze this review.")

                with st.expander("Technical details"):
                    st.code(
                        f"{type(error).__name__}: {error}"
                    )



# ==================================================
# 11. CLOUD AI EXECUTIVE REPORT & EXPORT
# ==================================================

st.divider()
st.subheader("08. AI Executive Report & Export")

collected_reviews_df = st.session_state[
    "collected_reviews_df"
]

if collected_reviews_df is None:

    st.info(
        "Collect application reviews before generating the report."
    )

else:

    st.write(
        "Generate an AI-powered comparison report "
        "using the collected application reviews."
    )

    if st.button(
        "Generate Executive Report",
        type="primary",
        width="stretch",
        key="generate_executive_report",
    ):
        # Clear any previously generated report
        st.session_state["executive_report"] = None

        try:

            # Get Gemini credentials
            api_key = st.secrets["GEMINI_API_KEY"]
            model = st.secrets["GEMINI_MODEL"]

            # Create competitor comparison data
            competitor_summary_df = create_competitor_summary(
                collected_reviews_df
            )

            # Get primary application name
            primary_app_name = st.session_state[
                "primary_app"
            ]["title"]

            # Generate the report using Gemini
            with st.spinner(
                "Gemini is analyzing application reviews..."
            ):

                report = generate_executive_report(
                    api_key=api_key,
                    model=model,
                    primary_app_name=primary_app_name,
                    competitor_summary_df=competitor_summary_df,
                    reviews_df=collected_reviews_df,
                )

            # Save the generated report
            st.session_state["executive_report"] = report

            st.success(
                "Executive report generated successfully."
            )

        except KeyError:

            st.error(
                "Gemini API credentials are missing "
                "from Streamlit secrets."
            )

        except Exception as error:

            st.error(
                "Unable to generate the executive report."
            )

            with st.expander("Technical details"):

                st.code(
                    f"{type(error).__name__}: {error}"
                )


    # Display the generated report
    executive_report = st.session_state[
        "executive_report"
    ]

    if executive_report:
        st.markdown("### Executive Report")

        # Convert Markdown report into HTML
        markdown_parser = MarkdownIt("commonmark").enable("table")

        report_html = markdown_parser.render(
            executive_report
        )

        # Display the report using Arabic RTL direction
        st.html(
            f"""
            <div
                dir="rtl"
                style="
                    direction: rtl;
                    text-align: right;
                    line-height: 1.9;
                    font-family: Tahoma, Arial, sans-serif;
                    width: 100%;
                "
            >
                {report_html}
            </div>
            """
        )

        # ------------------------------------------
        # Export TXT Report
        # ------------------------------------------

        st.download_button(
            label="Download Executive Report (TXT)",
            data=executive_report.encode("utf-8"),
            file_name="apppulse_executive_report.txt",
            mime="text/plain",
            width="stretch",
        )

        # ------------------------------------------
        # Export Cleaned Reviews CSV
        # ------------------------------------------

        csv_data = collected_reviews_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="Download Cleaned Reviews (CSV)",
            data=csv_data,
            file_name="apppulse_reviews.csv",
            mime="text/csv",
            width="stretch",
        )
