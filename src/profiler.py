"""Profile a CSV file: column types, missing values and simple statistics.

The text summary is put into the LLM prompt so the model knows the real
columns and does not have to guess them.
"""
import sys
import warnings

import pandas as pd

MAX_CATEGORIES = 30
TOP_VALUES = 5
SAMPLE_ROWS = 3


def load_csv(path):
    """Read a CSV and convert columns that hold dates into real dates."""
    df = pd.read_csv(path)
    return convert_date_columns(df)


def convert_date_columns(df):
    df = df.copy()
    for col in df.columns:
        series = df[col]
        if pd.api.types.is_numeric_dtype(series) or pd.api.types.is_datetime64_any_dtype(series):
            continue
        values = series.dropna().astype(str)
        if values.empty or values.str.len().mean() < 6:
            continue  # too short to be a date (for example 'GP', 'F', 'yes')
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            parsed = pd.to_datetime(values.head(200), errors="coerce")
            if parsed.notna().mean() >= 0.9:
                df[col] = pd.to_datetime(series, errors="coerce")
    return df


def looks_like_id(name):
    name = str(name)
    return name.lower() == "id" or name.lower().endswith("_id") or name.endswith("ID")


def column_kind(series):
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if looks_like_id(series.name):
        return "identifier"
    if pd.api.types.is_bool_dtype(series):
        return "categorical"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    if series.nunique() <= MAX_CATEGORIES:
        return "categorical"
    return "text"


def profile_column(series):
    n = len(series)
    missing = int(series.isna().sum())
    kind = column_kind(series)
    info = {
        "name": str(series.name),
        "kind": kind,
        "dtype": str(series.dtype),
        "missing": missing,
        "missing_pct": round(100 * missing / n, 1) if n else 0.0,
        "unique": int(series.nunique()),
    }
    if kind == "numeric":
        info["min"] = float(series.min())
        info["max"] = float(series.max())
        info["mean"] = float(series.mean())
        info["median"] = float(series.median())
    elif kind == "datetime":
        info["min"] = str(series.min())
        info["max"] = str(series.max())
    elif kind == "categorical":
        counts = series.value_counts().head(TOP_VALUES)
        info["top_values"] = {str(k): int(v) for k, v in counts.items()}
    elif kind == "text":
        info["examples"] = [str(v) for v in series.dropna().unique()[:3]]
    return info


def profile_dataframe(df, sample_rows=SAMPLE_ROWS):
    sample = df.sample(min(sample_rows, len(df)), random_state=0).sort_index()
    return {
        "rows": int(len(df)),
        "n_columns": int(len(df.columns)),
        "duplicate_rows": int(df.duplicated().sum()),
        "columns": [profile_column(df[c]) for c in df.columns],
        "sample_rows": sample.to_string(index=False),
    }


def _fmt(x):
    if pd.isna(x):
        return "n/a"
    if float(x).is_integer():
        return f"{int(x):,}"
    return f"{x:,.2f}"


def _describe(info):
    kind = info["kind"]
    if kind == "numeric":
        return (f"numeric, min {_fmt(info['min'])}, max {_fmt(info['max'])}, "
                f"mean {_fmt(info['mean'])}, median {_fmt(info['median'])}")
    if kind == "datetime":
        return f"date/time, from {info['min']} to {info['max']}"
    if kind == "categorical":
        tops = ", ".join(f"{k} ({v})" for k, v in info["top_values"].items())
        return f"category, {info['unique']} unique values, most common: {tops}"
    if kind == "identifier":
        return f"identifier, {info['unique']} unique values"
    examples = ", ".join(info["examples"])
    return f"text, {info['unique']} unique values, examples: {examples}"


def profile_to_text(profile):
    """Turn a profile dictionary into plain text for the LLM prompt."""
    lines = [
        f"The dataframe `df` has {profile['rows']:,} rows and {profile['n_columns']} columns "
        f"({profile['duplicate_rows']:,} duplicate rows).",
        "",
        "Columns:",
    ]
    for info in profile["columns"]:
        lines.append(
            f"- {info['name']}: {_describe(info)}; "
            f"missing {info['missing']:,} ({info['missing_pct']}%)"
        )
    lines += ["", "Sample rows:", profile["sample_rows"]]
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python src\\profiler.py <csv file>")
        sys.exit(1)
    print(profile_to_text(profile_dataframe(load_csv(sys.argv[1]))))