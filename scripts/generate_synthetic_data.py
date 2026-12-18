"""프로젝트 루트에서 python scripts/generate_synthetic_data.py --help 로 사용법 확인."""

import argparse
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.simulation.export import generate
from backend.simulation.scenarios import DEFAULTS, Event


def parse_event(value):
    try:
        kind, block, start, duration, strength = value.split(":")
        event = Event(kind, int(start), int(duration), float(strength), int(block))
        event.validate()
        return event
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"이상 설정 오류 ({value}): {exc}") from exc


def main():
    parser = argparse.ArgumentParser(
        description="기업 자료 없이 MCT LOG, ZIP과 정답 생성"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output/synthetic"),
        help="새로 만들 경로 (기존 경로 덮어쓰기 금지)",
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--cycles",
        nargs=3,
        type=int,
        default=(2, 1, 1),
        metavar=("TRAIN", "VALIDATION", "TEST"),
        help="각 1~16, 1회당 7세션",
    )
    parser.add_argument("--qa", action="store_true", help="격리된 품질 검증 입력 추가")
    parser.add_argument(
        "--event",
        action="append",
        type=parse_event,
        default=[],
        metavar="TYPE:BLOCK:START:DURATION:STRENGTH",
        help="절삭 번호(1~3), 시작 초, 지속 초, 강도 배수. 유형별 반복 가능: "
        + ", ".join(DEFAULTS),
    )
    args = parser.parse_args()
    events = DEFAULTS.copy()
    for event in args.event:
        events[event.kind] = event
    try:
        result = generate(args.output, args.seed, tuple(args.cycles), events, args.qa)
    except FileExistsError:
        parser.error(
            f"이미 존재하는 경로입니다. 새 --output을 지정하세요: {args.output}"
        )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(
        f"{result['dataset_id']} | {len(result['sessions'])} sessions | "
        f"{sum(s['rows'] for s in result['sessions'])} rows | "
        f"{len(result['qa'])} QA cases | {args.output}"
    )


if __name__ == "__main__":
    main()
