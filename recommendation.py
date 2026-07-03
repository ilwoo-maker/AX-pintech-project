"""
지원 정책·금융상품 추천 및 AI 분석 리포트 모듈.

현재는 규칙 기반 mock 추천을 제공하며,
추후 OpenAI API 연동 시 generate_ai_report 함수 내부를 확장합니다.
"""

from __future__ import annotations

import os
from typing import Any

from data import get_financial_products_meta, get_support_programs_meta
from finance_utils import convert_months_to_years_months, format_currency


def _build_recommendation_reason(program: dict, user_data: dict[str, Any]) -> str:
    """정책/상품에 대한 추천 이유 문장을 생성합니다."""
    age = user_data.get("age", 0)
    job = user_data.get("job_status", "")
    housing = user_data.get("housing_goal", "")
    income = user_data.get("monthly_income", 0)

    reasons = []
    if age <= program.get("최대나이", 99):
        reasons.append(f"만 {age}세로 연령 조건 충족 가능성이 있어")
    if job in program.get("대상직업", []):
        reasons.append(f"{job} 신분에 해당하는 상품으로")
    if housing in program.get("적합 주거목표", program.get("적합 주거목표", [])):
        reasons.append(f"'{housing}' 목표와 연관되어")
    if income <= program.get("최대소득", float("inf")):
        reasons.append("현재 소득 수준에서 지원 대상 여부를 확인할 수 있어")

    if not reasons:
        return "현재 조건과 부분적으로 맞을 수 있어 확인이 필요합니다."
    return " ".join(reasons) + " 검토해 볼 만합니다. (조건 충족 여부 확인 필요)"


def recommend_support_programs(user_data: dict[str, Any]) -> list[dict[str, Any]]:
    """
    사용자 조건에 맞는 청년 지원 정책을 추천합니다.

    Args:
        user_data: 사용자 입력 정보 (나이, 직업, 소득, 주거 목표 등)

    Returns:
        추천 정책 리스트 (각 항목은 카드 표시용 dict)
    """
    meta_df = get_support_programs_meta()
    recommendations: list[dict[str, Any]] = []

    age = int(user_data.get("age", 30))
    job = user_data.get("job_status", "")
    income = float(user_data.get("monthly_income", 0))
    housing = user_data.get("housing_goal", "")

    for _, row in meta_df.iterrows():
        program = row.to_dict()
        if age > program.get("최대나이", 99):
            continue
        if job not in program.get("대상직업", []):
            continue
        if income > program.get("최대소득", float("inf")):
            continue
        if housing not in program.get("적합 주거목표", []):
            continue

        recommendations.append({
            "상품/정책명": program["상품/정책명"],
            "카테고리": program["카테고리"],
            "추천 이유": _build_recommendation_reason(program, user_data),
            "예상 도움 효과": program["예상 도움 효과"],
            "적합 대상": program["적합 대상"],
            "주의사항": program["주의사항"],
            "신청 전 확인": program["신청 전 확인"],
        })

    if not recommendations:
        recommendations.append({
            "상품/정책명": "지역 청년 주거 지원 프로그램",
            "카테고리": "보조금",
            "추천 이유": "현재 입력 조건에 맞는 전국 공통 정책이 제한적일 수 있어, 거주 희망 지역의 청년 정책을 확인해 보시는 것을 권장합니다.",
            "예상 도움 효과": "지자체별 월세·전세 지원으로 저축 부담 완화 가능 (확인 필요)",
            "적합 대상": "해당 지역 거주 또는 이전 예정 청년",
            "주의사항": "지자체별로 지원 내용이 다르므로 공식 홈페이지 확인 필요",
            "신청 전 확인": "거주 지역, 소득·자산 기준, 신청 기간",
        })

    return recommendations


def recommend_financial_products(user_data: dict[str, Any]) -> list[dict[str, Any]]:
    """
    사용자 위험 성향·나이에 맞는 금융상품을 추천합니다.

    Args:
        user_data: 사용자 입력 정보

    Returns:
        추천 금융상품 리스트
    """
    meta_df = get_financial_products_meta()
    recommendations: list[dict[str, Any]] = []

    age = int(user_data.get("age", 30))
    risk = user_data.get("risk_tolerance", "중립형")
    monthly_saving = float(user_data.get("monthly_income", 0)) - float(
        user_data.get("monthly_expense", 0)
    )

    for _, row in meta_df.iterrows():
        product = row.to_dict()
        if age < product.get("최소나이", 0) or age > product.get("최대나이", 99):
            continue
        if risk not in product.get("위험성향", []):
            continue

        reason_parts = [f"위험 성향 '{risk}'에 맞는 상품으로"]
        if monthly_saving > 0:
            reason_parts.append(
                f"월 저축 가능액 {format_currency(monthly_saving)} 수준에서 검토 가능해 보입니다."
            )
        reason_parts.append("(가입 조건 및 금리 확인 필요)")

        recommendations.append({
            "상품/정책명": product["상품/정책명"],
            "카테고리": product["카테고리"],
            "추천 이유": " ".join(reason_parts),
            "예상 도움 효과": product["예상 도움 효과"],
            "적합 대상": product["적합 대상"],
            "주의사항": product["주의사항"],
            "신청 전 확인": product["신청 전 확인"],
        })

    if not recommendations:
        recommendations.append({
            "상품/정책명": "기본 정기적금",
            "카테고리": "적금",
            "추천 이유": "현재 조건에 맞는 특화 상품이 제한적이므로, 기본 적금으로 저축 습관을 유지하는 것을 고려해 볼 수 있습니다.",
            "예상 도움 효과": "꾸준한 납입으로 목표 금액 축적 (금리 확인 필요)",
            "적합 대상": "안정적 저축을 원하는 모든 사용자",
            "주의사항": "금리·우대 조건은 은행별로 상이함",
            "신청 전 확인": "가입 기간, 중도 해지 패널티",
        })

    return recommendations


def _generate_rule_based_report(
    user_data: dict[str, Any],
    target_data: dict[str, Any],
    result_data: dict[str, Any],
) -> dict[str, str]:
    """
    규칙 기반 AI 분석 리포트를 생성합니다.

    Returns:
        리포트 섹션별 텍스트 dict
    """
    income = float(user_data.get("monthly_income", 0))
    expense = float(user_data.get("monthly_expense", 0))
    monthly_saving = result_data.get("monthly_saving", 0)
    remaining = result_data.get("remaining_amount", 0)
    period_text = result_data.get("period_text", "계산 불가")
    housing = user_data.get("housing_goal", "전세")
    region = user_data.get("region", "")
    target_months = int(user_data.get("target_months", 36))
    required = result_data.get("required_monthly_saving")
    achievable = result_data.get("achievable_in_target", False)
    target_amount = result_data.get("target_amount", 0)
    current_saving = float(user_data.get("current_saving", 0))

    savings_rate = (monthly_saving / income * 100) if income > 0 else 0

    # 현재 재정 상태 요약
    summary = (
        f"현재 월수입은 {format_currency(income)}, 월지출은 {format_currency(expense)}이며, "
        f"월 저축 가능액은 {format_currency(monthly_saving)}입니다. "
        f"저축률은 약 {savings_rate:.0f}% 수준입니다."
    )
    if current_saving > 0:
        summary += f" 현재 저축액은 {format_currency(current_saving)}입니다."

    # 예상 준비 기간
    period_section = (
        f"'{region}' 지역 {housing} 목표 금액 {format_currency(target_amount)} 기준, "
        f"현재 저축 패턴으로는 {period_text}이(가) 필요합니다."
    )
    if result_data.get("already_achieved"):
        period_section = (
            f"현재 저축액이 목표 금액 {format_currency(target_amount)}을(를) 이미 충족했습니다. "
            "추가 저축 없이 목표 달성이 가능한 상태입니다."
        )

    # 가장 큰 문제점
    if monthly_saving <= 0:
        problem = (
            "월지출이 월수입보다 크거나 같아 저축이 불가능한 상태입니다. "
            "이 상태에서는 주거 목표 달성이 어렵습니다."
        )
    elif not achievable and required is not None:
        problem = (
            f"목표 기간 {convert_months_to_years_months(target_months)} 내 달성을 위해 "
            f"월 {format_currency(required)} 이상의 저축이 필요하지만, "
            f"현재 월 저축 가능액은 {format_currency(monthly_saving)}에 그칩니다."
        )
    elif savings_rate < 20:
        problem = (
            f"저축률이 {savings_rate:.0f}%로 다소 낮은 편입니다. "
            "지출 구조를 점검하면 준비 기간을 단축할 수 있습니다."
        )
    else:
        problem = (
            "전반적으로 양호한 저축 패턴을 유지하고 있으나, "
            "목표 지역의 높은 주거 비용 대비 추가 전략이 필요할 수 있습니다."
        )

    # 개선 전략
    strategies = []
    if monthly_saving <= 0:
        strategies.append("고정 지출(통신비, 구독 서비스 등)을 줄여 월지출을 월수입 이하로 조정")
    if not achievable:
        strategies.append("청년 전월세·월세 지원 제도 가입 자격 확인")
        strategies.append("부수입(프리랜스, 부업) 검토로 월 저축액 증대")
    if user_data.get("risk_tolerance") == "안정형":
        strategies.append("청년 우대 적금·예금 상품으로 안정적 자금 운용 검토")
    else:
        strategies.append("저축과 투자를 병행하되, 주거 자금은 안전 자산 비중을 유지")
    if int(user_data.get("age", 30)) <= 34:
        strategies.append("청년도약계좌·청년내일저축계좌 등 정부 지원 저축 상품 조건 확인")

    improvement = " / ".join(strategies[:3]) + " 등을 우선적으로 고려할 수 있습니다. (각 항목별 조건 확인 필요)"

    # 추천 행동 3가지
    actions = [
        f"1. 월 지출 내역을 분류해 {format_currency(max(monthly_saving, 0))} 이상의 저축을 유지할 수 있는지 점검하기",
        f"2. '{region}' 지역 청년 주거 지원 정책과 전월세 대출 조건을 공식 기관에서 확인하기",
    ]
    if required and required > monthly_saving:
        actions.append(
            f"3. 목표 기간 내 달성을 위해 월 저축액을 {format_currency(required)}까지 "
            f"늘릴 수 있는 구체적 계획 수립하기"
        )
    else:
        actions.append(
            f"3. 현재 패턴을 유지하면서 {period_text} 후 목표 달성을 위한 중간 점검 일정 잡기"
        )

    full_text = (
        f"현재 월 저축 가능액은 {format_currency(monthly_saving)}이며, "
        f"목표 {housing} 금액까지 {period_text}이(가) 필요합니다."
    )
    if required and not achievable:
        full_text += (
            f" 목표 기간을 {convert_months_to_years_months(target_months)}으로 줄이기 위해서는 "
            f"월 저축액을 약 {format_currency(required)}까지 늘려야 합니다."
        )
    full_text += (
        " 따라서 지출 조정, 청년 전월세 지원 제도 확인, "
        "안정형 적금 상품 활용을 우선적으로 고려할 수 있습니다. (각 항목 조건 확인 필요)"
    )

    return {
        "summary": summary,
        "period": period_section,
        "problem": problem,
        "improvement": improvement,
        "actions": "\n".join(actions),
        "full_text": full_text,
    }


def generate_ai_report(
    user_data: dict[str, Any],
    target_data: dict[str, Any],
    result_data: dict[str, Any],
) -> dict[str, str]:
    """
    AI 분석 리포트를 생성합니다.

    OpenAI API 키가 설정되어 있으면 API 호출을 시도하고,
    없거나 실패 시 규칙 기반 리포트를 반환합니다.

    Args:
        user_data: 사용자 입력 정보
        target_data: 선택 매물/지역 정보
        result_data: 재정 계산 결과

    Returns:
        리포트 섹션별 텍스트 dict
    """
    # -----------------------------------------------------------------------
    # [확장 위치] OpenAI API 연동
  # -----------------------------------------------------------------------
    # api_key = os.environ.get("OPENAI_API_KEY")
    # if api_key:
    #     try:
    #         from openai import OpenAI
    #         client = OpenAI(api_key=api_key)
    #         prompt = _build_ai_prompt(user_data, target_data, result_data)
    #         response = client.chat.completions.create(
    #             model="gpt-4o-mini",
    #             messages=[
    #                 {"role": "system", "content": "당신은 한국 청년 주거·재테크 상담 전문가입니다."},
    #                 {"role": "user", "content": prompt},
    #             ],
    #         )
    #         return _parse_ai_response(response.choices[0].message.content)
    #     except Exception:
    #         pass  # 실패 시 규칙 기반으로 fallback
    # -----------------------------------------------------------------------

    return _generate_rule_based_report(user_data, target_data, result_data)
