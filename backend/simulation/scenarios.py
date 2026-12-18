"""독립 합성 신호와 품질 검증용 변형. 실제 설비의 물리 모델이 아니다."""

from dataclasses import dataclass
from datetime import timedelta

STEP = 5
CUT_SECONDS = 180
BLOCKS = 3


@dataclass(frozen=True)
class Event:
    kind: str
    start: int
    duration: int
    strength: float
    block: int | None = None  # 1-based, None이면 세션 난수로 선택

    def validate(self):
        if self.kind not in DEFAULTS:
            raise ValueError(f"지원하지 않는 이상 유형: {self.kind}")
        if self.block is not None and self.block not in range(1, BLOCKS + 1):
            raise ValueError("block은 1~3입니다.")
        if (
            self.start < 0
            or self.duration <= 0
            or self.start + self.duration > CUT_SECONDS
        ):
            raise ValueError("주입 구간은 절삭 시작 후 0~180초 안에 있어야 합니다.")
        if self.start % STEP or self.duration % STEP:
            raise ValueError("시작과 길이는 5초 단위입니다.")
        if self.kind in ("degradation", "rpm_instability") and self.duration < 2 * STEP:
            raise ValueError("변화 패턴에는 최소 두 표본이 필요합니다.")
        if not 0.1 <= self.strength <= 2:
            raise ValueError("강도는 0.1~2입니다.")

    def inject(self, elapsed, rpm, load):
        """호출자는 주입 구간 안의 경과 초를 전달한다."""
        s = self.strength
        match self.kind:
            case "overload":
                load += 82 * s
            case "rpm_instability":
                rpm += (1 if elapsed // STEP % 2 else -1) * 240 * s
            case "rpm_error":
                rpm -= 320 * s
            case "degradation":
                fraction = (elapsed + STEP) / self.duration
                load += 30 * s * fraction
                rpm -= 100 * s * fraction
            case "breakage":
                # 파손을 모사하는 급격한 부하 소실 패턴
                load *= 1 - min(0.98, 0.8 * s)
            case "spike":
                load += 90 * s
        return round(rpm), round(load, 2)


DEFAULTS = {
    e.kind: e
    for e in (
        Event("overload", 30, 90, 1.0),
        Event("rpm_instability", 45, 60, 1.0),
        Event("rpm_error", 60, 90, 1.0),
        Event("degradation", 15, 150, 1.0),
        Event("breakage", 90, 45, 1.0),
        Event("spike", 75, 5, 1.0),
    )
}

QA_CASES = (
    "missing_sensor",
    "duplicate",
    "reversed_time",
    "gap",
    "multiple_machines",
    "invalid_sensor",
    "unknown_tool",
    "short_window",
    "empty",
    "missing_alarm",
)


def corrupt(rows, case):
    """전용 세션의 첫 절삭 구간만 사용한다. 정렬이나 결측 보정은 하지 않는다."""
    rows = [row for row in rows if row["phase"] == "cut"][:24]
    match case:
        case "missing_sensor":
            rows[5]["SPINDLE_LOAD"] = ""
        case "duplicate":
            rows.insert(6, rows[5].copy())
        case "reversed_time":
            rows[5], rows[6] = rows[6], rows[5]
        case "gap":
            for row in rows[12:]:
                row["ts"] += timedelta(seconds=60)
        case "multiple_machines":
            for row in rows[1::2]:
                row["machine"] = "가상MCT02"
        case "invalid_sensor":
            rows[5]["SPINDLE_RPM"] = "INVALID"
        case "unknown_tool":
            for row in rows:
                row["CURRENT_TOOL"] = 9999
        case "short_window":
            return rows[:8]
        case "empty":
            return []
        case "missing_alarm":
            rows[5]["alarm"] = ""
        case _:
            raise ValueError(case)
    return rows
