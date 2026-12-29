from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


class NaiveBaseline:
    """Baseline naïve : la prévision reprend la dernière demande observée (lag_1)."""

    def fit(self, X, y):
        return self

    def predict(self, X):
        return X["lag_1"].to_numpy(dtype=float)


def construire_modeles(random_state: int = 42) -> dict:
    return {
        "naive": NaiveBaseline(),
        "regression": Pipeline(
            [
                ("scaler", StandardScaler()),
                ("model", LinearRegression()),
            ]
        ),
        "random_forest": RandomForestRegressor(
            n_estimators=120,
            max_depth=8,
            random_state=random_state,
            n_jobs=1,
        ),
        "gradient_boosting": GradientBoostingRegressor(
            n_estimators=120,
            learning_rate=0.08,
            max_depth=3,
            random_state=random_state,
        ),
    }
