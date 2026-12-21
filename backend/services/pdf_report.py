from __future__ import annotations

import io
from pathlib import Path

from backend.services.xgb_summary import (
    analysis_period_text,
    build_reason_lines,
    format_dt,
    safe_float,
    score_level,
    uploaded_period_text,
)


def find_korean_font():
    candidates = [
        Path(r"C:\Windows\Fonts\malgun.ttf"),
        Path(r"C:\Windows\Fonts\malgunbd.ttf"),
        Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"),
    ]

    for path in candidates:
        if path.exists():
            return path

    return None


def make_pdf_report(result):
    try:
        from reportlab.lib import colors
        from reportlab.lib.enums import TA_CENTER
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import (
            ParagraphStyle,
            getSampleStyleSheet,
        )
        from reportlab.lib.units import mm
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.platypus import (
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )
    except ImportError as exc:
        raise RuntimeError(
            "PDF 기능을 사용하려면 `python -m pip install reportlab`을 실행해주세요."
        ) from exc

    font_path = find_korean_font()

    if font_path is None:
        raise RuntimeError("한글 PDF 생성을 위한 시스템 한글 폰트를 찾지 못했습니다.")

    font_name = "MCTKorean"
    pdfmetrics.registerFont(
        TTFont(
            font_name,
            str(font_path),
        )
    )

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=16 * mm,
        leftMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="MCT AI 지도학습 분석 보고서",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "title_kr",
        parent=styles["Title"],
        fontName=font_name,
        fontSize=18,
        leading=23,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#10263D"),
    )

    heading_style = ParagraphStyle(
        "heading_kr",
        parent=styles["Heading2"],
        fontName=font_name,
        textColor=colors.HexColor("#006F68"),
        fontSize=12,
        leading=16,
        spaceBefore=8,
        spaceAfter=6,
    )

    body_style = ParagraphStyle(
        "body_kr",
        parent=styles["BodyText"],
        fontName=font_name,
        fontSize=9,
        leading=14,
    )

    small_style = ParagraphStyle(
        "small_kr",
        parent=body_style,
        fontSize=7.5,
        leading=11,
        textColor=colors.HexColor("#415974"),
    )

    elements = []

    elements.append(
        Paragraph(
            "MCT Monitor  |  XGBoost 절삭 패턴 분석",
            title_style,
        )
    )

    elements.append(
        Spacer(
            1,
            5 * mm,
        )
    )

    mode_text = (
        "ZIP 다중 로그 분석"
        if result.get("analysis_mode") == "zip"
        else "단일 로그 분석"
    )

    score = safe_float(result.get("score_max"))

    level, _ = score_level(score, result["score_policy"])

    highest = result.get("highest_window") or {}

    summary_rows = [
        [
            "분석 방식",
            mode_text,
            "분석 파일",
            f"{result.get('file_count', 1)}개",
        ],
        [
            "업로드 데이터 기간",
            uploaded_period_text(result),
            "실제 절삭 데이터",
            f"{int(result.get('cutting_rows', 0)):,}건",
        ],
        [
            "AI 분석 기간",
            analysis_period_text(result),
            "사용 공구",
            f"{int(result.get('used_tool_count', 0))}종",
        ],
        [
            "AI 분석 Window",
            f"{int(result.get('supported_windows', 0)):,}개",
            "분석 가능 공구",
            f"{len(result.get('supported_tools', []))}종",
        ],
        [
            "최대 Anomaly Score",
            (f"{score:.6f}" if score is not None else "-"),
            "참고 수준",
            level,
        ],
    ]

    table = Table(
        summary_rows,
        colWidths=[
            34 * mm,
            62 * mm,
            32 * mm,
            36 * mm,
        ],
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, -1),
                    font_name,
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    colors.HexColor("#E6F6F4"),
                ),
                (
                    "BACKGROUND",
                    (2, 0),
                    (2, -1),
                    colors.HexColor("#E6F6F4"),
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor("#BBD2DA"),
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
            ]
        )
    )

    elements.append(table)

    elements.append(
        Spacer(
            1,
            5 * mm,
        )
    )

    elements.append(
        Paragraph(
            "1. AI 분석 요약",
            heading_style,
        )
    )

    if highest:
        highest_text = (
            f"파일 내 최고점은 Tool {highest.get('current_tool', '-')}의 "
            f"{format_dt(highest.get('window_start'))} - "
            f"{format_dt(highest.get('window_end'))} 구간에서 확인되었습니다. "
            f"최대 Anomaly Score는 "
            f"{score:.6f}입니다."
            if score is not None
            else "최고점 정보를 확인할 수 없습니다."
        )
    else:
        highest_text = "분석 가능한 최고점 Window가 없습니다."

    elements.append(
        Paragraph(
            highest_text,
            body_style,
        )
    )

    elements.append(
        Spacer(
            1,
            3 * mm,
        )
    )

    elements.append(
        Paragraph(
            "2. 최고점 구간 해석",
            heading_style,
        )
    )

    reasons = build_reason_lines(
        highest,
        result.get(
            "top_contributions",
            [],
        ),
    )

    if reasons:
        for reason in reasons:
            elements.append(
                Paragraph(
                    "• " + reason,
                    body_style,
                )
            )
    else:
        elements.append(
            Paragraph(
                "상세 해석 정보가 없습니다.",
                body_style,
            )
        )

    elements.append(
        Spacer(
            1,
            3 * mm,
        )
    )

    elements.append(
        Paragraph(
            "3. 최고 점수 구간",
            heading_style,
        )
    )

    top_windows = result.get(
        "top_windows",
        [],
    )[:10]

    rows = [
        [
            "순위",
            "시작",
            "종료",
            "공구",
            "Score",
        ]
    ]

    for index, item in enumerate(
        top_windows,
        start=1,
    ):
        rows.append(
            [
                str(index),
                format_dt(item.get("window_start")),
                format_dt(item.get("window_end")),
                f"Tool {item.get('current_tool', '-')}",
                (
                    f"{safe_float(item.get('anomaly_score')):.6f}"
                    if safe_float(item.get("anomaly_score")) is not None
                    else "-"
                ),
            ]
        )

    top_table = Table(
        rows,
        repeatRows=1,
        colWidths=[
            12 * mm,
            48 * mm,
            48 * mm,
            24 * mm,
            28 * mm,
        ],
    )

    top_table.setStyle(
        TableStyle(
            [
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, -1),
                    font_name,
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#10263D"),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.35,
                    colors.HexColor("#BBD2DA"),
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE",
                ),
            ]
        )
    )

    elements.append(top_table)

    elements.append(
        Spacer(
            1,
            4 * mm,
        )
    )

    elements.append(
        Paragraph(
            "4. 현장 확인 권장 사항",
            heading_style,
        )
    )

    checks = [
        "해당 시간대의 공구 교체 또는 공정 전환 여부를 확인합니다.",
        "해당 공구의 마모·파손·체결 상태를 확인합니다.",
        "Spindle Load와 명령/실제 RPM 차이가 일시적으로 변했는지 원본 로그와 함께 확인합니다.",
    ]

    for check in checks:
        elements.append(
            Paragraph(
                "• " + check,
                body_style,
            )
        )

    elements.append(
        Spacer(
            1,
            4 * mm,
        )
    )

    elements.append(
        Paragraph(
            "주의사항",
            heading_style,
        )
    )

    elements.append(
        Paragraph(
            "Anomaly Score는 실제 고장 확률이 아니라 모델이 학습한 가상 이상 패턴과의 유사도입니다. "
            f"합성 Validation에서 선정한 이상 기준은 {result['score_policy']['threshold']:g} 이상입니다. "
            f"정상 Window의 P95 {result['score_policy']['p95']:.5f}는 관찰 참고값입니다. "
            "공구 교체나 공정 전환에서도 높은 점수가 나타날 수 있으므로 현장 정보와 함께 판단해야 합니다.",
            small_style,
        )
    )

    def page_brand(canvas, document):
        canvas.saveState()
        canvas.setFillColor(colors.HexColor("#10263D"))
        canvas.rect(0, A4[1] - 10 * mm, A4[0], 10 * mm, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor("#53E2CD"))
        canvas.setFont(font_name, 9)
        canvas.drawString(
            16 * mm, A4[1] - 6.5 * mm, "MCT Monitor     /     합성 데이터 분석"
        )
        canvas.drawRightString(A4[0] - 16 * mm, A4[1] - 6.5 * mm, str(document.page))
        canvas.restoreState()

    doc.build(elements, onFirstPage=page_brand, onLaterPages=page_brand)

    buffer.seek(0)

    return buffer.getvalue()
