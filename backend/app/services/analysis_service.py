from io import BytesIO
from typing import Any

import pandas as pd
from fastapi import HTTPException, UploadFile, status

from app.core.config import settings
from app.schemas.analysis import (
    AnalysisResponse,
    ChartPayload,
    ChartSeries,
    ColumnProfile,
    DatasetProfile,
)


class AnalysisService:
    async def analyze_upload(
        self,
        file: UploadFile,
        question: str | None = None,
    ) -> AnalysisResponse:
        content = await file.read()
        self._validate_file(file=file, content=content)

        dataframe = self._prepare_dataframe(self._read_csv(content))
        numeric_columns = dataframe.select_dtypes(include=["number"]).columns.tolist()
        categorical_columns = dataframe.select_dtypes(
            include=["object", "category", "bool"],
        ).columns.tolist()
        datetime_columns = dataframe.select_dtypes(
            include=["datetime64[ns]", "datetime64[ns, UTC]"],
        ).columns.tolist()

        dataset = self._build_dataset_profile(
            dataframe=dataframe,
            filename=file.filename or "uploaded.csv",
            numeric_columns=numeric_columns,
            categorical_columns=categorical_columns,
            datetime_columns=datetime_columns,
        )

        return AnalysisResponse(
            summary=self._build_summary(
                dataframe=dataframe,
                numeric_columns=numeric_columns,
                categorical_columns=categorical_columns,
                datetime_columns=datetime_columns,
                question=question,
            ),
            insights=self._build_insights(
                dataframe=dataframe,
                numeric_columns=numeric_columns,
                categorical_columns=categorical_columns,
                datetime_columns=datetime_columns,
                question=question,
            ),
            suggestions=self._build_suggestions(
                dataframe=dataframe,
                numeric_columns=numeric_columns,
                categorical_columns=categorical_columns,
                datetime_columns=datetime_columns,
                question=question,
            ),
            charts=self._build_charts(
                dataframe=dataframe,
                numeric_columns=numeric_columns,
                categorical_columns=categorical_columns,
                datetime_columns=datetime_columns,
            ),
            dataset=dataset,
            question=question,
        )

    def _validate_file(self, file: UploadFile, content: bytes) -> None:
        filename = (file.filename or "").lower()
        if not filename.endswith(".csv"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only CSV files are supported.",
            )

        if not content.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The uploaded CSV file is empty.",
            )

        max_size_bytes = settings.max_upload_size_mb * 1024 * 1024
        if len(content) > max_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File exceeds {settings.max_upload_size_mb}MB limit.",
            )

    def _read_csv(self, content: bytes) -> pd.DataFrame:
        last_error: Exception | None = None
        for encoding in ("utf-8-sig", "utf-8", "gbk", "latin1"):
            try:
                return pd.read_csv(BytesIO(content), encoding=encoding)
            except Exception as exc:
                last_error = exc

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to parse CSV file.",
        ) from last_error

    def _prepare_dataframe(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        if dataframe.empty or len(dataframe.columns) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The CSV file does not contain usable data.",
            )

        cleaned = dataframe.copy()
        cleaned.columns = self._deduplicate_columns(cleaned.columns.tolist())

        for column in cleaned.columns:
            if pd.api.types.is_object_dtype(cleaned[column]):
                cleaned[column] = cleaned[column].apply(
                    lambda value: value.strip() if isinstance(value, str) else value,
                )

        for column in cleaned.columns:
            if self._looks_like_datetime_column(str(column), cleaned[column]):
                converted = pd.to_datetime(cleaned[column], errors="coerce", format="mixed")
                if converted.notna().sum() >= max(2, int(len(cleaned) * 0.6)):
                    cleaned[column] = converted

        return cleaned

    def _build_dataset_profile(
        self,
        dataframe: pd.DataFrame,
        filename: str,
        numeric_columns: list[str],
        categorical_columns: list[str],
        datetime_columns: list[str],
    ) -> DatasetProfile:
        preview_df = dataframe.head(5)
        return DatasetProfile(
            filename=filename,
            rows=len(dataframe),
            columns=len(dataframe.columns),
            column_names=[str(column) for column in dataframe.columns.tolist()],
            numeric_columns=numeric_columns,
            categorical_columns=categorical_columns,
            datetime_columns=datetime_columns,
            missing_values={
                str(column): int(value)
                for column, value in dataframe.isna().sum().to_dict().items()
            },
            column_profiles=[
                ColumnProfile(
                    name=str(column),
                    dtype=str(dataframe[column].dtype),
                    non_null_count=int(dataframe[column].notna().sum()),
                    null_count=int(dataframe[column].isna().sum()),
                    sample_values=[
                        self._serialize_value(value)
                        for value in dataframe[column].dropna().head(3).tolist()
                    ],
                )
                for column in dataframe.columns
            ],
            preview=[
                {
                    str(column): self._serialize_value(value)
                    for column, value in row.items()
                }
                for row in preview_df.to_dict(orient="records")
            ],
        )

    def _build_summary(
        self,
        dataframe: pd.DataFrame,
        numeric_columns: list[str],
        categorical_columns: list[str],
        datetime_columns: list[str],
        question: str | None,
    ) -> str:
        parts = [
            f"The dataset has {len(dataframe)} rows and {len(dataframe.columns)} columns.",
            f"It includes {len(numeric_columns)} numeric, {len(categorical_columns)} categorical, and {len(datetime_columns)} datetime columns.",
        ]
        missing_cells = int(dataframe.isna().sum().sum())
        if missing_cells:
            parts.append(
                f"There are {missing_cells} missing values that may affect analysis quality.",
            )
        else:
            parts.append("No missing values were detected in the uploaded data.")

        if question:
            parts.append(f"User question: {question}")

        return " ".join(parts)

    def _build_insights(
        self,
        dataframe: pd.DataFrame,
        numeric_columns: list[str],
        categorical_columns: list[str],
        datetime_columns: list[str],
        question: str | None,
    ) -> list[str]:
        insights: list[str] = []

        if numeric_columns:
            strongest_column = max(
                numeric_columns,
                key=lambda column: dataframe[column].fillna(0).mean(),
            )
            strongest_mean = dataframe[strongest_column].fillna(0).mean()
            insights.append(
                f"Numeric coverage is available for {len(numeric_columns)} columns; `{strongest_column}` has the highest average value at {strongest_mean:.2f}.",
            )

        missing_by_column = dataframe.isna().sum().sort_values(ascending=False)
        if not missing_by_column.empty and int(missing_by_column.iloc[0]) > 0:
            top_missing_column = str(missing_by_column.index[0])
            insights.append(
                f"`{top_missing_column}` has the most missing values with {int(missing_by_column.iloc[0])} empty rows.",
            )

        if len(numeric_columns) >= 2:
            correlation_matrix = dataframe[numeric_columns].corr(numeric_only=True)
            top_pair = self._top_correlation_pair(correlation_matrix)
            if top_pair:
                left, right, corr_value = top_pair
                insights.append(
                    f"`{left}` and `{right}` show the strongest relationship with a correlation of {corr_value:.2f}.",
                )

        if categorical_columns:
            top_category_column = categorical_columns[0]
            top_counts = dataframe[top_category_column].fillna("Unknown").value_counts()
            if not top_counts.empty:
                top_label = str(top_counts.index[0])
                top_share = (top_counts.iloc[0] / len(dataframe)) * 100
                insights.append(
                    f"In `{top_category_column}`, the leading category is `{top_label}` and covers {top_share:.1f}% of rows.",
                )

        if datetime_columns:
            insights.append(
                f"Datetime columns were detected ({', '.join(datetime_columns)}), so the API is ready for trend analysis.",
            )

        if question and not insights:
            insights.append(
                f"The dataset parsed successfully and is ready for deeper analysis against the question: {question}",
            )

        return insights[:4]

    def _build_suggestions(
        self,
        dataframe: pd.DataFrame,
        numeric_columns: list[str],
        categorical_columns: list[str],
        datetime_columns: list[str],
        question: str | None,
    ) -> list[str]:
        suggestions: list[str] = []

        if int(dataframe.isna().sum().sum()) > 0:
            suggestions.append(
                "Add a cleaning step for missing values before sending the dataset to the LLM layer.",
            )

        if numeric_columns and categorical_columns:
            suggestions.append(
                f"Compare `{numeric_columns[0]}` by `{categorical_columns[0]}` to identify the strongest-performing segment.",
            )
        elif len(numeric_columns) >= 2:
            suggestions.append(
                f"Explore the relationship between `{numeric_columns[0]}` and `{numeric_columns[1]}` with a deeper AI-generated explanation.",
            )

        if datetime_columns and numeric_columns:
            suggestions.append(
                f"Build a time-series trend for `{numeric_columns[0]}` using `{datetime_columns[0]}` as the timeline.",
            )

        if not question:
            suggestions.append(
                "Prompt the user for a business question to generate more targeted insights and recommendations.",
            )

        suggestions.append(
            "Prepare the dataset profile as structured context for OpenAI or Claude in the next step.",
        )
        return suggestions[:4]

    def _build_charts(
        self,
        dataframe: pd.DataFrame,
        numeric_columns: list[str],
        categorical_columns: list[str],
        datetime_columns: list[str],
    ) -> list[ChartPayload]:
        charts: list[ChartPayload] = []

        if categorical_columns and numeric_columns:
            category_column = categorical_columns[0]
            value_column = numeric_columns[0]
            grouped = (
                dataframe[[category_column, value_column]]
                .dropna()
                .groupby(category_column)[value_column]
                .sum()
                .sort_values(ascending=False)
                .head(10)
            )
            if not grouped.empty:
                charts.append(
                    ChartPayload(
                        title=f"{value_column} by {category_column}",
                        chart_type="bar",
                        x=[str(index) for index in grouped.index.tolist()],
                        y=[
                            ChartSeries(
                                label=value_column,
                                data=[float(value) for value in grouped.tolist()],
                            )
                        ],
                    ),
                )

        if datetime_columns and numeric_columns:
            date_column = datetime_columns[0]
            value_column = numeric_columns[0]
            trend = (
                dataframe[[date_column, value_column]]
                .dropna()
                .sort_values(date_column)
                .groupby(date_column)[value_column]
                .mean()
                .head(12)
            )
            if not trend.empty:
                charts.append(
                    ChartPayload(
                        title=f"{value_column} trend over {date_column}",
                        chart_type="line",
                        x=[self._serialize_value(index) for index in trend.index.tolist()],
                        y=[
                            ChartSeries(
                                label=f"avg {value_column}",
                                data=[float(value) for value in trend.tolist()],
                            )
                        ],
                    ),
                )

        if numeric_columns:
            value_column = numeric_columns[0]
            distribution = dataframe[value_column].dropna()
            if not distribution.empty:
                bucket_count = min(6, max(1, int(distribution.nunique())))
                bucketed = (
                    pd.cut(distribution, bins=bucket_count, duplicates="drop")
                    .value_counts()
                    .sort_index()
                )
                if not bucketed.empty:
                    charts.append(
                        ChartPayload(
                            title=f"{value_column} distribution",
                            chart_type="bar",
                            x=[str(index) for index in bucketed.index.tolist()],
                            y=[
                                ChartSeries(
                                    label="count",
                                    data=[float(value) for value in bucketed.tolist()],
                                )
                            ],
                        ),
                    )

        if not charts and numeric_columns:
            sample = dataframe.head(10).copy()
            sample.index = sample.index.astype(str)
            value_column = numeric_columns[0]
            charts.append(
                ChartPayload(
                    title=f"{value_column} sample",
                    chart_type="line",
                    x=sample.index.tolist(),
                    y=[
                        ChartSeries(
                            label=value_column,
                            data=[
                                float(value) if pd.notna(value) else 0.0
                                for value in sample[value_column].tolist()
                            ],
                        )
                    ],
                ),
            )

        return charts[:3]

    def _deduplicate_columns(self, columns: list[Any]) -> list[str]:
        seen: dict[str, int] = {}
        result: list[str] = []
        for index, column in enumerate(columns, start=1):
            base_name = str(column).strip() or f"column_{index}"
            count = seen.get(base_name, 0)
            seen[base_name] = count + 1
            result.append(base_name if count == 0 else f"{base_name}_{count + 1}")
        return result

    def _looks_like_datetime_column(self, column_name: str, series: pd.Series) -> bool:
        if not pd.api.types.is_object_dtype(series):
            return False

        normalized_name = column_name.lower()
        if any(keyword in normalized_name for keyword in ("date", "time", "day", "month", "year")):
            return True

        sample = series.dropna().astype(str).head(5)
        if sample.empty:
            return False

        converted = pd.to_datetime(sample, errors="coerce", format="mixed")
        return converted.notna().sum() >= max(2, len(sample) - 1)

    def _top_correlation_pair(
        self,
        correlation_matrix: pd.DataFrame,
    ) -> tuple[str, str, float] | None:
        best_pair: tuple[str, str, float] | None = None
        columns = correlation_matrix.columns.tolist()
        for left_index, left in enumerate(columns):
            for right in columns[left_index + 1 :]:
                value = correlation_matrix.loc[left, right]
                if pd.isna(value):
                    continue
                candidate = (str(left), str(right), float(value))
                if best_pair is None or abs(candidate[2]) > abs(best_pair[2]):
                    best_pair = candidate
        return best_pair

    def _serialize_value(self, value: Any) -> Any:
        if value is None:
            return None
        try:
            if pd.isna(value):
                return None
        except TypeError:
            pass

        if isinstance(value, pd.Timestamp):
            return value.isoformat()
        if isinstance(value, bool):
            return value
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            return float(value)
        if isinstance(value, str):
            return value
        return str(value)
