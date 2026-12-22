import pandas as pd

from backend.preprocessing.build_clean_dataset import INTERVAL_THRESHOLD_SECONDS


def episodes(
    sub: pd.DataFrame, gap: int = 60, *, by_context: bool = False
) -> list[pd.DataFrame]:
    """설비별 직전 감지와의 간격을 비교한다. 같은 시각은 입력 순서를 유지한다."""
    ordered = sub.sort_values("ts", kind="stable", ignore_index=True)
    keys = ["machine"]
    if by_context:
        # 미감지 행에서 공구가 바뀌었다가 돌아와도 이전 알람과 연결하지 않는다.
        context = ordered[["tool", "band"]]
        previous = context.groupby(ordered.machine).shift()
        ordered["_run"] = (
            context.ne(previous).any(axis=1).groupby(ordered.machine).cumsum()
        )
        keys.append("_run")
        ordered = ordered.loc[ordered.f_pt | ordered.f_ew]

    gaps = ordered.groupby(keys, sort=False).ts.diff().dt.total_seconds()
    starts = gaps.isna() | gaps.gt(gap)
    number = starts.groupby(ordered.machine).cumsum()
    groups = ordered.groupby([ordered.machine, number], sort=False)
    return [group.drop(columns="_run") if by_context else group for _, group in groups]


def sample_intervals(df):
    """설비별 유효 간격의 중앙값. 추정 불가 시 마지막 표본 길이를 더하지 않는다."""
    ordered = df.sort_values("ts", kind="stable", ignore_index=True)
    gaps = ordered.groupby("machine").ts.diff().dt.total_seconds()
    valid = gaps.where((gaps > 0) & (gaps <= INTERVAL_THRESHOLD_SECONDS))
    return valid.groupby(ordered.machine).median().fillna(0.0)


def duration_seconds(episode, intervals):
    span = episode.ts.iloc[-1] - episode.ts.iloc[0]
    return round(span.total_seconds() + intervals.loc[episode.machine.iloc[0]])


def make_alarm_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    intervals = sample_intervals(df)
    for e in episodes(df, by_context=True):
        channel = "+".join(
            c
            for c, flag in [
                ("순간", bool(e["f_pt"].any())),
                ("드리프트", bool(e["f_ew"].any())),
            ]
            if flag
        )

        tool = int(e["tool"].iat[0])
        band = int(e["band"].iat[0])
        expected = float(e["ms"].median())
        max_z = float(e["zload"].abs().max())
        duration = duration_seconds(e, intervals)
        direction = "높음" if float(e["zload"].mean()) > 0 else "낮음"

        rows.append(
            {
                "machine": e.machine.iloc[0],
                "시작": e["ts"].iloc[0],
                "종료": e["ts"].iloc[-1],
                "지속초": duration,
                "채널": channel,
                "공구": f"T{tool:02d}",
                "RPM대역": f"{band}k",
                "기대부하": round(expected, 1),
                "실측": f"{e['sload'].min():.0f}~{e['sload'].max():.0f}%",
                "최대z": round(max_z, 1),
                "설명": (
                    f"T{tool:02d}·{band}k rpm: 기대 {expected:.0f}% 대비 "
                    f"부하 {direction} 상태 {duration:.0f}초 지속 "
                    f"(최대|z|={max_z:.1f})"
                ),
            }
        )

    columns = [
        "시작",
        "종료",
        "지속초",
        "채널",
        "공구",
        "RPM대역",
        "기대부하",
        "실측",
        "최대z",
        "설명",
        "machine",
    ]
    return pd.DataFrame(rows, columns=columns)


def make_novel_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    for e in episodes(df[df["novel"]], gap=300):
        conditions = sorted(
            {f"T{int(t):02d}·{int(b)}k" for t, b in zip(e["tool"], e["band"])}
        )[:4]

        rows.append(
            {
                "machine": e.machine.iloc[0],
                "시작": e["ts"].iloc[0],
                "종료": e["ts"].iloc[-1],
                "사이클수": len(e),
                "조건": ", ".join(conditions),
            }
        )

    return pd.DataFrame(
        rows,
        columns=["시작", "종료", "사이클수", "조건", "machine"],
    )


def make_event_table(df_all: pd.DataFrame) -> pd.DataFrame:
    rows = []

    intervals = sample_intervals(df_all)
    # 두 신호가 동시에 발생한 표본은 두 독립적인 사건에 모두 포함한다.
    for event_type, mask in (
        ("설비 알람(ERROR)", df_all.status.eq("STATUS_ERROR")),
        ("비상신호(EMG)", df_all.emg.eq(1)),
    ):
        for e in episodes(df_all.loc[mask], gap=120):
            rows.append(
                {
                    "시각": e.ts.iloc[0],
                    "유형": event_type,
                    "지속초": duration_seconds(e, intervals),
                    "machine": e.machine.iloc[0],
                }
            )

    result = pd.DataFrame(rows, columns=["시각", "유형", "지속초", "machine"])
    return result.sort_values("시각", kind="stable", ignore_index=True)


def make_daily_table(
    df_all: pd.DataFrame,
    alarms: pd.DataFrame,
    novel: pd.DataFrame,
) -> pd.DataFrame:
    work = df_all.copy()
    work["date"] = work["ts"].dt.date

    daily = (
        work.groupby("date")
        .agg(
            사이클=("ts", "size"),
            가동률=("status", lambda s: (s == "STATUS_RUN").mean() * 100),
        )
        .reset_index()
    )

    for name, table in [("이상알람", alarms), ("신규조건", novel)]:
        if len(table):
            count = table.set_index(table["시작"].dt.date).groupby(level=0).size()
        else:
            count = pd.Series(dtype=int)

        daily[name] = daily["date"].map(count).fillna(0).astype(int)

    return daily
