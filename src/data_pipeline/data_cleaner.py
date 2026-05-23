"""Data cleaning utilities: missing values, outliers, normalization."""

import logging
from typing import List, Optional

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

logger = logging.getLogger(__name__)


class DataCleaner:
    """
    Clean and normalize tabular environmental datasets.

    Handles missing value interpolation, IQR outlier removal,
    and MinMax feature scaling.
    """

    def __init__(self, numeric_columns: Optional[List[str]] = None):
        """
        Initialize DataCleaner.

        Args:
            numeric_columns: Columns to process; if None, auto-detect numeric cols.
        """
        self.numeric_columns = numeric_columns
        self.scaler = MinMaxScaler()
        self._fitted = False

    def _get_numeric_columns(self, df: pd.DataFrame) -> List[str]:
        """
        Determine numeric columns to process.

        Args:
            df: Input DataFrame.

        Returns:
            List[str]: Column names.
        """
        if self.numeric_columns:
            return [c for c in self.numeric_columns if c in df.columns]
        return df.select_dtypes(include=[np.number]).columns.tolist()

    def handle_missing_values(
        self,
        df: pd.DataFrame,
        method: str = "interpolate",
    ) -> pd.DataFrame:
        """
        Fill missing values using interpolation or forward-fill.

        Args:
            df: Input DataFrame.
            method: 'interpolate', 'ffill', or 'mean'.

        Returns:
            pd.DataFrame: DataFrame with missing values handled.
        """
        result = df.copy()
        numeric_cols = self._get_numeric_columns(result)

        for col in numeric_cols:
            missing_count = result[col].isna().sum()
            if missing_count == 0:
                continue

            logger.info("Filling %d missing values in column '%s'", missing_count, col)

            if method == "interpolate":
                result[col] = result[col].interpolate(method="linear", limit_direction="both")
            elif method == "ffill":
                result[col] = result[col].ffill().bfill()
            elif method == "mean":
                result[col] = result[col].fillna(result[col].mean())
            else:
                raise ValueError(f"Unknown missing value method: {method}")

            result[col] = result[col].fillna(result[col].median())

        return result

    def remove_outliers(
        self,
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        iqr_multiplier: float = 1.5,
    ) -> pd.DataFrame:
        """
        Remove outliers using the IQR method.

        Args:
            df: Input DataFrame.
            columns: Columns to check; defaults to all numeric columns.
            iqr_multiplier: IQR multiplier for fence calculation.

        Returns:
            pd.DataFrame: DataFrame with outlier rows removed.
        """
        result = df.copy()
        cols = columns or self._get_numeric_columns(result)
        mask = pd.Series(True, index=result.index)

        for col in cols:
            if col not in result.columns:
                continue
            q1 = result[col].quantile(0.25)
            q3 = result[col].quantile(0.75)
            iqr = q3 - q1
            lower = q1 - iqr_multiplier * iqr
            upper = q3 + iqr_multiplier * iqr
            col_mask = (result[col] >= lower) & (result[col] <= upper)
            removed = (~col_mask).sum()
            if removed > 0:
                logger.info("Removing %d outliers from column '%s'", removed, col)
            mask &= col_mask

        before = len(result)
        result = result[mask].reset_index(drop=True)
        logger.info("Outlier removal: %d -> %d rows", before, len(result))
        return result

    def normalize(
        self,
        df: pd.DataFrame,
        columns: Optional[List[str]] = None,
        fit: bool = True,
    ) -> pd.DataFrame:
        """
        Apply MinMaxScaler normalization to numeric columns.

        Args:
            df: Input DataFrame.
            columns: Columns to normalize.
            fit: Whether to fit scaler (True for training, False for inference).

        Returns:
            pd.DataFrame: Normalized DataFrame.
        """
        result = df.copy()
        cols = columns or self._get_numeric_columns(result)
        if not cols:
            return result

        if fit:
            result[cols] = self.scaler.fit_transform(result[cols])
            self._fitted = True
            logger.info("Fitted MinMaxScaler on columns: %s", cols)
        else:
            if not self._fitted:
                raise RuntimeError("Scaler not fitted. Call normalize with fit=True first.")
            result[cols] = self.scaler.transform(result[cols])

        return result

    def clean_pipeline(
        self,
        df: pd.DataFrame,
        remove_outliers: bool = True,
        normalize: bool = True,
    ) -> pd.DataFrame:
        """
        Run full cleaning pipeline: missing values -> outliers -> normalize.

        Args:
            df: Raw input DataFrame.
            remove_outliers: Whether to apply IQR outlier removal.
            normalize: Whether to apply MinMax scaling.

        Returns:
            pd.DataFrame: Cleaned DataFrame.
        """
        logger.info("Starting data cleaning pipeline on %d rows", len(df))
        result = self.handle_missing_values(df)
        if remove_outliers:
            result = self.remove_outliers(result)
        if normalize:
            result = self.normalize(result, fit=True)
        logger.info("Cleaning pipeline complete. Output: %d rows", len(result))
        return result
