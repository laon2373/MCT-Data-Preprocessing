import pandas as pd


def episodes(sub: pd.DataFrame, gap: int = 60) -> list[pd.DataFrame]:
    out = []
    current = []
    last = None

    for _, row in sub.sort_values("ts").iterrows():
        if last is not None and (row.ts - last).total_seconds() > gap:
            out.append(pd.DataFrame(current))
            current = []

        current.append(row)
        last = row.ts

    if current:
        out.append(pd.DataFrame(current))

    return out


def make_alarm_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []

    alarm_rows = df[df["f_pt"] | df["f_ew"]]

    for e in episodes(alarm_rows):
        channel = "+".join(
            c
            for c, flag in [
                ("순간", bool(e["f_pt"].any())),
                ("드리프트", bool(e["f_ew"].any())),
            ]
            if flag
        )

        tool = int(e["tool"].mode().iat[0])
        band = int(e["band"].mode().iat[0])
        expected = float(e["ms"].median())
        max_z = float(e["zload"].abs().max())
        duration = float((e["ts"].iloc[-1] - e["ts"].iloc[0]).total_seconds() + 5.5)
        direction = "높음" if float(e["zload"].mean()) > 0 else "낮음"

        rows.append(
            {
                "시작": e["ts"].iloc[0],
                "종료": e["ts"].iloc[-1],
                "지속초": round(duration),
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
                "시작": e["ts"].iloc[0],
                "종료": e["ts"].iloc[-1],
                "사이클수": len(e),
                "조건": ", ".join(conditions),
            }
        )

    return pd.DataFrame(
        rows,
        columns=["시작", "종료", "사이클수", "조건"],
    )


def make_event_table(df_all: pd.DataFrame) -> pd.DataFrame:
    rows = []

    event_rows = df_all[(df_all["status"] == "STATUS_ERROR") | (df_all["emg"] != 0)]

    for e in episodes(event_rows, gap=120):
        event_type = (
            "설비 알람(ERROR)"
            if (e["status"] == "STATUS_ERROR").any()
            else "비상신호(EMG)"
        )

        rows.append(
            {
                "시각": e["ts"].iloc[0],
                "유형": event_type,
                "지속초": round(
                    (e["ts"].iloc[-1] - e["ts"].iloc[0]).total_seconds() + 5.5
                ),
            }
        )

    return pd.DataFrame(rows, columns=["시각", "유형", "지속초"])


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
