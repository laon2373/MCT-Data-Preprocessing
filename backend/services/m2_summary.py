def longest_run_summary(source_df):
    """
    업로드 데이터에서 STATUS_RUN이 연속된 가장 긴 구간을 계산한다.
    15초 초과 수집 공백 또는 RUN이 아닌 행이 끼면 새 구간으로 본다.
    """
    d = source_df.sort_values("ts").reset_index(drop=True).copy()

    if d.empty:
        return 0.0, "-"

    is_run = d["status"].eq("STATUS_RUN")
    gap = d["ts"].diff().dt.total_seconds()

    new_group = is_run.ne(is_run.shift()) | gap.isna() | gap.gt(15)

    d["_group"] = new_group.cumsum()
    runs = d[is_run].copy()

    if runs.empty:
        return 0.0, "-"

    grouped = (
        runs.groupby("_group")
        .agg(start=("ts", "min"), end=("ts", "max"))
        .reset_index(drop=True)
    )

    grouped["duration_sec"] = (grouped["end"] - grouped["start"]).dt.total_seconds()

    best = grouped.sort_values("duration_sec", ascending=False).iloc[0]
    hours = float(best["duration_sec"]) / 3600.0
    period = f"{best['start']:%m/%d %H:%M} – {best['end']:%m/%d %H:%M}"

    return hours, period
