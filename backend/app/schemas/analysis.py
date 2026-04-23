from typing import Any

from pydantic import BaseModel


class ColumnProfile(BaseModel):
    name: str
    dtype: str
    non_null_count: int
    null_count: int
    sample_values: list[Any]


class ChartSeries(BaseModel):
    label: str
    data: list[float]


class ChartPayload(BaseModel):
    title: str
    chart_type: str
    x: list[str]
    y: list[ChartSeries]


class DatasetProfile(BaseModel):
    filename: str
    rows: int
    columns: int
    column_names: list[str]
    numeric_columns: list[str]
    categorical_columns: list[str]
    datetime_columns: list[str]
    missing_values: dict[str, int]
    column_profiles: list[ColumnProfile]
    preview: list[dict[str, Any]]


class AnalysisResponse(BaseModel):
    summary: str
    insights: list[str]
    suggestions: list[str]
    charts: list[ChartPayload]
    dataset: DatasetProfile
    question: str | None = None
