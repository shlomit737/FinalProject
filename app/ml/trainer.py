from sklearn.model_selection import train_test_split
from catboost import CatBoostClassifier
from sklearn.preprocessing import label_binarize
from sklearn.metrics import (
    roc_auc_score,
    accuracy_score,
    classification_report,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_curve,
    precision_recall_curve,
    average_precision_score,
)
import numpy as np

from app.ml import model_store


SEVERITY_LABELS = ["קלה", "קשה", "קטלנית"]


def train_model(X, y) -> tuple[CatBoostClassifier, float, float, str]:
    """
    Trains a CatBoost classifier using the preprocessed dataset.

    The function:
        - Identifies categorical features.
        - Splits the dataset into training and testing sets.
        - Trains a CatBoost classifier.
        - Evaluates the trained model using Accuracy, AUC and
          Classification Report.
        - Caches structured metrics for dashboard endpoints.
        - Returns the trained model.

    Args:
        X (pd.DataFrame):
            The feature dataset.

        y (pd.Series):
            The target variable.

    Returns:
        tuple:
            A tuple containing:
                - CatBoostClassifier: The trained CatBoost classification model.
                - float: The weighted multiclass AUC score.
                - float: The model accuracy score.
                - str: The classification report.
    """
    # Identify all categorical features in the dataset
    cat_features = [
        i for i, col in enumerate(X.columns)
        if X[col].dtype == "object"
    ]
    # Split the dataset into training and testing sets
    X_train_cb, X_test_cb, y_train_cb, y_test_cb = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )
    # Create the CatBoost classifier
    cb_model = CatBoostClassifier(
        random_state=42,
        verbose=0,
        depth=8,
        learning_rate=0.01,
        iterations=500,
        allow_writing_files=False
    )
    # Train the model using the training dataset
    cb_model.fit(
        X_train_cb,
        y_train_cb,
        cat_features=cat_features
    )

    cb_model.save_model(str(model_store.MODEL_PATH))
    # Predict class probabilities for AUC calculation
    y_prob_cb = cb_model.predict_proba(X_test_cb)
    classes = [str(c) for c in list(cb_model.classes_)]

    # Convert the target labels into binary format using model class order
    y_test_cb_bin = label_binarize(
        y_test_cb,
        classes=classes
    )
    if y_test_cb_bin.shape[1] == 1 and len(classes) == 2:
        # label_binarize edge-case for binary: expand to 2 columns
        y_test_cb_bin = np.hstack([1 - y_test_cb_bin, y_test_cb_bin])

    # Calculate the weighted multiclass AUC score
    auc_cb = roc_auc_score(
        y_test_cb_bin,
        y_prob_cb,
        multi_class="ovr",
        average="weighted"
    )

    # Predict accident severity for the test dataset
    y_pred_cb = cb_model.predict(X_test_cb)
    # Convert predictions into a one-dimensional array
    y_pred_cb = np.array(y_pred_cb).ravel()

    # Calculate model evaluation metrics
    accuracy = accuracy_score(y_test_cb, y_pred_cb)
    precision = float(precision_score(y_test_cb, y_pred_cb, average="weighted", zero_division=0))
    recall = float(recall_score(y_test_cb, y_pred_cb, average="weighted", zero_division=0))
    f1 = float(f1_score(y_test_cb, y_pred_cb, average="weighted", zero_division=0))
    report = classification_report(y_test_cb, y_pred_cb, zero_division=0)

    cm = confusion_matrix(y_test_cb, y_pred_cb, labels=SEVERITY_LABELS).tolist()

    # Per-class ROC / PR curves for Plotly visualizations
    roc_curves = []
    pr_curves = []
    for i, cls in enumerate(classes):
        if y_test_cb_bin.shape[1] <= i:
            continue
        fpr, tpr, _ = roc_curve(y_test_cb_bin[:, i], y_prob_cb[:, i])
        precision_pts, recall_pts, _ = precision_recall_curve(
            y_test_cb_bin[:, i], y_prob_cb[:, i]
        )
        roc_curves.append(
            {
                "class": cls,
                "fpr": fpr.tolist(),
                "tpr": tpr.tolist(),
                "auc": float(roc_auc_score(y_test_cb_bin[:, i], y_prob_cb[:, i]))
                if len(np.unique(y_test_cb_bin[:, i])) > 1
                else None,
            }
        )
        pr_curves.append(
            {
                "class": cls,
                "precision": precision_pts.tolist(),
                "recall": recall_pts.tolist(),
                "average_precision": float(
                    average_precision_score(y_test_cb_bin[:, i], y_prob_cb[:, i])
                )
                if len(np.unique(y_test_cb_bin[:, i])) > 1
                else None,
            }
        )

    class_distribution = {
        str(k): int(v) for k, v in y.value_counts().to_dict().items()
    }

    importances = cb_model.get_feature_importance()
    feature_rows = [
        {"feature": str(name), "importance": float(score)}
        for name, score in sorted(
            zip(X.columns.tolist(), importances),
            key=lambda item: item[1],
            reverse=True,
        )
    ]

    metrics = {
        "accuracy": float(accuracy),
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "auc": float(auc_cb),
        "report": report,
        "confusion_matrix": cm,
        "confusion_matrix_labels": SEVERITY_LABELS,
        "class_distribution": class_distribution,
        "roc_curves": roc_curves,
        "pr_curves": pr_curves,
    }

    model_store.set_metrics(metrics)
    model_store.set_feature_importance(feature_rows)
    model_store.set_model(cb_model)
    model_store.set_model_info(
        {
            "loaded_from_disk": False,
            "model_path": str(model_store.MODEL_PATH.resolve()),
            "model_type": "CatBoostClassifier",
            "classes": classes,
            "feature_count": len(X.columns),
            "train_samples": int(len(X_train_cb)),
            "test_samples": int(len(X_test_cb)),
            "hyperparameters": {
                "depth": 8,
                "learning_rate": 0.01,
                "iterations": 500,
                "random_state": 42,
            },
        }
    )

    return cb_model, auc_cb, accuracy, report
