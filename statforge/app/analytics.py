import math
import warnings
from typing import Literal

import numpy as np
import pandas as pd
import statsmodels.api as sm
from pydantic import Field
from scipy import stats

from .data import Condition, Query, records, select


class Analysis(Query):
    method: Literal[
        "describe",
        "quality",
        "pearson",
        "spearman",
        "paired",
        "independent",
        "anova",
        "normality",
        "regression",
        "confidence",
        "distribution",
        "experiment",
        "campaign",
        "lot",
        "batch",
        "trend",
        "prediction",
        "deviation",
        "limits",
        "control",
        "heatmap",
    ]
    confidence: float = Field(0.95, gt=0, lt=1)
    z: float = Field(3, gt=0)
    iqr: float = Field(1.5, gt=0)
    rules: list[Condition] = Field(default_factory=list, max_length=30)
    order: str = ""


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def quality(f, q):

    rows = []
    bad = f.isna().any(axis=1) | f.duplicated()
    for k, s in f.items():
        n = pd.to_numeric(s, errors="coerce").astype(float)
        numeric = pd.api.types.is_numeric_dtype(s) or n.notna().any()
        invalid = s.notna() & ~np.isfinite(n) & numeric
        bad |= invalid
        n = n.where(np.isfinite(n))
        a, b = n.quantile([0.25, 0.75])
        d = q.iqr * (b - a)
        out = (n < a - d) | (n > b + d)
        z = (n - n.mean()).abs() > q.z * n.std(ddof=0)
        rows.append(
            dict(
                column=k,
                type=str(s.dtype),
                missing=int(s.isna().sum()),
                invalid_numeric=int(invalid.sum()),
                iqr=int(out.sum()),
                z=int(z.sum()),
                flagged_rows=list(map(int, f.index[out | z | invalid][:100])),
            )
        )
    units = []
    if {"test_name", "unit"} <= set(f):
        units = list(f.groupby("test_name").unit.nunique().loc[lambda s: s > 1].index)
        bad |= f.test_name.isin(units)
    failures = []
    for rule in q.rules:
        valid = select(f, Query(dataset=q.dataset, filters=[rule]))
        failed = ~f.index.isin(valid.index)
        bad |= failed
        failures.append(int(failed.sum()))
    return dict(
        score=round(100 * (1 - bad.mean()), 2),
        missing=int(f.isna().sum().sum()),
        duplicates=int(f.duplicated().sum()),
        mixed_units=units,
        rule_failures=failures,
        rows=rows,
    )


def calculate(frame, q):
    f = select(frame, q)
    m = q.method
    c = q.columns
    warn = []
    assume = []
    require(len(f), "No observations")

    def result(**data):
        return dict(n=len(f), warnings=warn, assumptions=assume, **data)

    if m == "quality":
        return result(**quality(f, q))
    if m == "batch":
        raise ValueError(
            "No verified batch identifier. Material lots are available separately."
        )
    if m in ("experiment", "campaign", "lot", "trend", "prediction"):
        require(
            q.dataset
            in (
                ["experiments", "prediction_history"]
                if m == "prediction"
                else ["experiments"]
            ),
            "Use experiments or prediction_history for prediction",
        )
        a = "actual_yield_pct"
        p = "predicted_yield_pct"
        f = f.copy()
        f["actual_minus_predicted_pp"] = f[a] - f[p]
        if m in ("campaign", "lot"):
            key = "campaign_id" if m == "campaign" else "material_lot_id"
            return result(
                rows=records(
                    f.groupby(key)[[a, p, "actual_minus_predicted_pp"]]
                    .mean()
                    .reset_index()
                )
            )
        date = (
            "prediction_date"
            if q.dataset == "prediction_history"
            else "completion_date"
        )
        return result(
            rows=records(
                f.sort_values(date)[
                    [date, "experiment_id", a, p, "actual_minus_predicted_pp"]
                ]
            )
        )
    if m == "limits":
        require(
            q.dataset == "analytical_results", "Only analytical_results has mock limits"
        )
        warn.append("Synthetic mock limits only")
        ok = (
            f[["mock_lower_limit", "mock_upper_limit", "result_value"]]
            .notna()
            .all(axis=1)
        )
        return result(
            unassessed=int((~ok).sum()),
            rows=records(
                f[ok & ~f.result_value.between(f.mock_lower_limit, f.mock_upper_limit)]
            ),
        )
    if m == "deviation":
        require(q.dataset == "deviations", "Select deviations")
        return result(categories=f.category.value_counts().to_dict(), rows=records(f))
    require(c, "Select numeric columns")
    if "result_value" in c and "test_name" in f:
        require(f.test_name.nunique() == 1, "Filter to one assay")
    x = f[c].apply(pd.to_numeric, errors="coerce").astype(float)
    require(
        not ((x.isna() & f[c].notna()).any().any() or np.isinf(x).any().any()),
        "Invalid or infinite numeric values",
    )
    if x.isna().any().any():
        warn.append(
            "Missing values omitted per column for summaries and independent groups, otherwise complete cases"
        )
    if m in ("describe", "distribution", "confidence"):
        rows = []
        for k in c:
            v = x[k].dropna()
            n = len(v)
            require(n, f"No numeric observations in {k}")
            if n < 4 or v.nunique() < 2:
                warn.append(f"{k}: undefined statistics shown as null")
            row = dict(
                column=k,
                count=n,
                mean=v.mean(),
                median=v.median(),
                mode=v.mode().tolist() if v.duplicated().any() else [],
                min=v.min(),
                max=v.max(),
                sd=v.std(),
                variance=v.var(),
                p05=v.quantile(0.05),
                q1=v.quantile(0.25),
                q3=v.quantile(0.75),
                p95=v.quantile(0.95),
                iqr=v.quantile(0.75) - v.quantile(0.25),
                skew=v.skew() if v.nunique() > 1 else None,
                kurtosis=v.kurt() if v.nunique() > 1 else None,
            )
            if m == "confidence":
                require(n >= 2 and v.std() > 0, "Need variation and two observations")
                assume.append("Independent approximately normal observations")
                row["interval"] = stats.t.interval(
                    q.confidence, n - 1, loc=v.mean(), scale=v.sem()
                )
            if m == "distribution":
                counts, edges = np.histogram(v, bins="sturges")
                row.update(counts=counts.tolist(), edges=edges.tolist())
            rows.append(row)
        return result(rows=rows)
    groups = m in ("independent", "anova")
    if not groups:
        x = x.dropna()
    vs = [x[k].dropna() for k in c]
    require(
        all(len(v) >= 2 and v.nunique() > 1 for v in vs),
        "Each series needs at least two distinct observations",
    )
    assume.append(
        "Independent sampling must be verified by study design, including repeated measures"
    )
    sizes = list(map(len, vs))

    def normal(v):
        if 3 <= len(v) <= 5000:
            if stats.shapiro(v).pvalue < 0.05:
                warn.append("Shapiro-Wilk rejects normality at 5%")
        else:
            warn.append("Normality not checked outside 3–5000 observations")

    if m == "control":
        require(
            len(c) == 1
            and q.order in f
            and len(x) >= 20
            and not f[q.order].isna().any()
            and f[q.order].is_unique,
            "Choose unique nonmissing time/order and one measure with ≥20 observations",
        )
        v = x.loc[f.loc[x.index].sort_values(q.order).index, c[0]]
        assume.append("Stable baseline, equally spaced independent normal measurements")
        normal(v)
        width = 3 * v.diff().abs().mean() / 1.128
        return result(
            rows=records(
                pd.DataFrame(
                    {
                        "order": f.loc[v.index, q.order],
                        "value": v,
                        "center": v.mean(),
                        "lower": v.mean() - width,
                        "upper": v.mean() + width,
                    }
                )
            )
        )
    if m == "heatmap":
        require(
            len(c) > 1 and len(x) >= 3,
            "Select multiple columns and at least three complete cases",
        )
        return result(matrix=x.corr().values.tolist(), sizes=sizes)
    if m == "regression":
        require(
            len(c) > 1 and len(x) > len(c),
            "Response first, then predictors. Need positive residual degrees of freedom",
        )
        design = sm.add_constant(x[c[1:]])
        require(np.linalg.matrix_rank(design) == len(c), "Singular design")
        fit = sm.OLS(x[c[0]], design).fit()
        require(fit.rsquared < 1, "Perfect fit prevents reliable inference")
        assume.append("Linear mean and constant residual variance")
        normal(fit.resid)
        if fit.condition_number > 1000:
            warn.append("Ill-conditioned design")
        ci = fit.conf_int(1 - q.confidence)
        return result(
            sizes=sizes,
            r2=fit.rsquared,
            rows=records(
                pd.DataFrame(
                    dict(
                        term=fit.params.index,
                        estimate=fit.params,
                        p=fit.pvalues,
                        lower=ci[0],
                        upper=ci[1],
                    )
                )
            ),
        )
    if m == "normality":
        require(
            len(c) == 1 and 3 <= len(x) <= 5000,
            "Shapiro requires one series with 3–5000 observations",
        )
        test = stats.shapiro(*vs)
    elif groups:
        require(
            len(c) == 2 if m == "independent" else len(c) >= 2,
            "Use two independent columns for Welch or two or more for ANOVA",
        )
        for v in vs:
            normal(v)
        if m == "anova":
            assume.append("Equal group variances")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                p = stats.levene(*vs).pvalue
            if not np.isfinite(p) or p < 0.05:
                warn.append("Equal variance check inconclusive or failed")
            test = stats.f_oneway(*vs)
        else:
            test = stats.ttest_ind(*vs, equal_var=False)
    else:
        require(
            len(c) == 2 and len(x) >= 3, "Choose two columns with ≥3 complete pairs"
        )
        if m == "paired":
            d = vs[0] - vs[1]
            require(d.std() > 0, "Constant paired differences")
            normal(d)
            test = stats.ttest_rel(*vs)
        else:
            assume.append(
                "Linear, bivariate normal pairs"
                if m == "pearson"
                else "Monotonic relationship, asymptotic p-value"
            )
            if m == "pearson":
                for v in vs:
                    normal(v)
            elif len(x) < 500:
                warn.append("Small sample Spearman p-value is approximate")
            test = (stats.pearsonr if m == "pearson" else stats.spearmanr)(*vs)
    require(np.isfinite([test.statistic, test.pvalue]).all(), "Undefined test")
    return result(
        sizes=sizes, statistic=float(test.statistic), p_value=float(test.pvalue)
    )


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, np.generic):
        x = x.item()
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x
