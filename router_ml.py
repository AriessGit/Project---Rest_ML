from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List
import os
import logging
import numpy as np
from auth import get_current_user
import demo_main
import dal_users

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Machine Learning"])


class TrainRequest(BaseModel):
    x_values: List[float]  # training hours
    y_values: List[float]  # running times
    degree: int = 3        # polynomial degree


class CreditCardRequest(BaseModel):
    card_number: str
    expiry: str
    cvv: str


@router.post("/train")
def train_model(data: TrainRequest, current_user: dict = Depends(get_current_user)):
    """Train a polynomial regression model and save it per user."""
    if len(data.x_values) != len(data.y_values):
        logger.warning(
            "Train failed for user '%s': X(%d) and Y(%d) length mismatch",
            current_user["user_name"], len(data.x_values), len(data.y_values),
        )
        raise HTTPException(status_code=400, detail="X and Y must have the same length")

    model_filename = f"{current_user['user_name']}_model.pkl"
    accuracy_filename = f"{current_user['user_name']}_accuracy.txt"

    x_train = np.array(data.x_values).reshape(-1, 1)
    y_train = np.array(data.y_values)

    logger.info(
        "User '%s' starting model training — %d samples, degree=%d",
        current_user["user_name"], len(data.x_values), data.degree,
    )

    try:
        r2 = demo_main.train_and_save_model(
            x_train, y_train, model_filename, degree=data.degree
        )
        # Save R² score next to the model file
        with open(accuracy_filename, "w") as f:
            f.write(str(r2))

        logger.info(
            "User '%s' model trained successfully — R²=%.4f, saved to '%s'",
            current_user["user_name"], r2, model_filename,
        )
        return {
            "message": f"Model trained and saved as {model_filename}",
            "r2_score": round(r2, 4),
        }
    except Exception as e:
        logger.error("Training failed for user '%s': %s", current_user["user_name"], e)
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")


@router.get("/predict/{hours}")
def predict_runtime(hours: float, current_user: dict = Depends(get_current_user)):
    """Predict running time for a given number of training hours."""
    logger.info(
        "User '%s' requesting prediction for %.1f hours (remaining=%d)",
        current_user["user_name"], hours, current_user["remaining_prediction"],
    )

    if current_user["remaining_prediction"] <= 0:
        logger.warning("User '%s' has 0 predictions remaining", current_user["user_name"])
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No predictions remaining. Please purchase more via /buy-predictions.",
        )

    model_filename = f"{current_user['user_name']}_model.pkl"

    if not os.path.exists(model_filename):
        logger.warning("Model file '%s' not found for user '%s'", model_filename, current_user["user_name"])
        raise HTTPException(
            status_code=404,
            detail="Model not found. Please train your model first.",
        )

    try:
        prediction = demo_main.predict_from_model(model_filename, hours)
        dal_users.decrease_prediction_count(current_user["id"])
        remaining = current_user["remaining_prediction"] - 1

        logger.info(
            "User '%s' prediction: %.1f hours → %.2f min (remaining=%d)",
            current_user["user_name"], hours, float(prediction), remaining,
        )
        return {
            "hours": hours,
            "predicted_runtime": round(float(prediction), 2),
            "remaining_predictions": remaining,
        }
    except Exception as e:
        logger.error("Prediction failed for user '%s': %s", current_user["user_name"], e)
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@router.get("/model/accuracy")
def get_model_accuracy(current_user: dict = Depends(get_current_user)):
    """Return the R² accuracy score of the current user's trained model."""
    accuracy_filename = f"{current_user['user_name']}_accuracy.txt"

    logger.info("User '%s' requesting model accuracy", current_user["user_name"])

    if not os.path.exists(accuracy_filename):
        logger.warning("Accuracy file not found for user '%s'", current_user["user_name"])
        raise HTTPException(
            status_code=404,
            detail="No trained model found. Please train a model first.",
        )

    with open(accuracy_filename) as f:
        r2 = float(f.read())

    return {
        "user": current_user["user_name"],
        "r2_score": round(r2, 4),
        "interpretation": (
            "Excellent" if r2 >= 0.9
            else "Good" if r2 >= 0.7
            else "Fair" if r2 >= 0.5
            else "Poor"
        ),
    }


@router.post("/buy-predictions")
def buy_predictions(
    card: CreditCardRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Simulate purchasing 10 additional predictions.
    Credit card processing is simulated — no real charge occurs.
    """
    logger.info(
        "User '%s' attempting to buy predictions with card ending in %s",
        current_user["user_name"], card.card_number[-4:] if len(card.card_number) >= 4 else "****",
    )

    # Basic card validation simulation
    if len(card.card_number.replace(" ", "")) < 13:
        logger.warning("User '%s' provided invalid card number", current_user["user_name"])
        raise HTTPException(status_code=400, detail="Invalid card number.")
    if len(card.cvv) not in (3, 4):
        raise HTTPException(status_code=400, detail="Invalid CVV.")

    # Simulate successful payment
    dal_users.add_predictions(current_user["id"])
    new_balance = current_user["remaining_prediction"] + 10

    logger.info(
        "User '%s' purchase successful — new balance: %d predictions",
        current_user["user_name"], new_balance,
    )
    return {
        "message": "Payment successful! 3 predictions have been added to your account.",
        "new_balance": new_balance,
    }
