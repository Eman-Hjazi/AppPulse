
from typing import Any, Dict, Tuple

import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Features used to train the classification models
FEATURE_COLUMNS = [
    "comment_length",
    "exclamation_count",
    "thumbsUpCount",
    "critical_keyword_count",
    "review_hour",
]

# Target variable
TARGET_COLUMN = "is_critical"


def prepare_model_data(
    reviews_df: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Prepare numeric features (X) and target (y)
    for classification models.
    """

    # 1. Check that all required columns exist
    required_columns = FEATURE_COLUMNS + [TARGET_COLUMN]

    missing_columns = [
        column
        for column in required_columns
        if column not in reviews_df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # 2. Select the required columns
    model_df = reviews_df[required_columns].copy()

    # 3. Ensure that all required values are numeric
    for column in required_columns:
        model_df[column] = pd.to_numeric(
            model_df[column],
            errors="coerce",
        )

    # 4. Remove rows with missing required values
    model_df = model_df.dropna(
        subset=required_columns
    )

    if model_df.empty:
        raise ValueError(
            "No valid data is available for model training."
        )

    # 5. Validate the target labels
    if not model_df[TARGET_COLUMN].isin([0, 1]).all():
        raise ValueError(
            "The target variable must contain only 0 and 1."
        )

    # 6. Separate features (X) and target (y)
    X = model_df[FEATURE_COLUMNS]

    y = model_df[TARGET_COLUMN].astype(int)

    # 7. Return the prepared data
    return X, y


def benchmark_models(
    reviews_df: pd.DataFrame,
) -> Dict[str, Any]:
    """
    Train and compare Logistic Regression and Random Forest.
    Select the best model based on Recall.
    """

    # 1. Prepare features (X) and target (y)
    X, y = prepare_model_data(reviews_df)

    # 2. Check the target class distribution
    class_counts = y.value_counts()

    if len(class_counts) != 2:
        raise ValueError(
            "Model training requires both critical and non-critical reviews."
        )

    if class_counts.min() < 2:
        raise ValueError(
            "Each target class needs at least 2 reviews for stratified splitting."
        )

    # 3. Split the data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=42,
        stratify=y,
    )

    # 4. Define the candidate models
    models = {
        "LogisticRegression": Pipeline([
            ("scaler", StandardScaler()),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    random_state=42,
                ),
            ),
        ]),

        "RandomForestClassifier": RandomForestClassifier(
            n_estimators=150,
            random_state=42,
        ),
    }

    # 5. Prepare containers for model results
    model_results = {}

    best_model_name = None
    best_model = None
    best_recall = -1.0

    # 6. Train and evaluate each model
    for model_name, model in models.items():

        # Train the model
        model.fit(X_train, y_train)

        # Predict the test data
        predictions = model.predict(X_test)

        # Calculate evaluation metrics
        accuracy = accuracy_score(y_test, predictions)

        precision = precision_score(
            y_test,
            predictions,
            zero_division=0,
        )

        recall = recall_score(
            y_test,
            predictions,
            zero_division=0,
        )

        matrix = confusion_matrix(
            y_test,
            predictions,
            labels=[0, 1],
        )

        # Store the evaluation results
        model_results[model_name] = {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "confusion_matrix": matrix.tolist(),
        }

        # 7. Select the model with the highest Recall
        if recall > best_recall:

            best_recall = recall
            best_model_name = model_name
            best_model = model

    # 8. Return all results and the winning model
    return {
        "model_results": model_results,
        "best_model_name": best_model_name,
        "best_model": best_model,
        "best_recall": best_recall,
        "feature_columns": X.columns.tolist(),
        "class_distribution": class_counts.to_dict(),
    }
