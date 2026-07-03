"""
재정 계산 유틸리티 모듈.

주거 준비에 필요한 금액·기간·점수 계산 함수를 제공합니다.
"""

from __future__ import annotations

from typing import Any


def format_currency(amount: float | int) -> str:
    """
    금액을 한국 원화 형식(억/만 원)으로 보기 좋게 포맷합니다.

    Args:
        amount: 포맷할 금액 (원)

    Returns:
        포맷된 문자열 (예: '2억 5,000만 원', '350만 원')
    """
    amount = round(float(amount))
    if amount < 0:
        return f"-{format_currency(-amount)}"

    if amount >= 100_000_000:
        eok = amount // 100_000_000
        remainder = amount % 100_000_000
        if remainder >= 10_000:
            man = remainder // 10_000
            return f"{eok:,}억 {man:,}만 원"
        return f"{eok:,}억 원"

    if amount >= 10_000:
        man = amount // 10_000
        remainder = amount % 10_000
        if remainder > 0:
            return f"{man:,}만 {remainder:,}원"
        return f"{man:,}만 원"

    return f"{amount:,}원"


def calculate_monthly_saving(income: float, expense: float) -> float:
    """
    월 저축 가능액을 계산합니다.

    Args:
        income: 월수입
        expense: 월지출

    Returns:
        월 저축 가능액 (월수입 - 월지출)
    """
    return float(income) - float(expense)


def calculate_remaining_amount(target_amount: float, current_saving: float) -> float:
    """
    목표 금액에서 현재 저축액을 뺀 남은 필요 금액을 계산합니다.

    Args:
        target_amount: 목표 금액
        current_saving: 현재 저축액

    Returns:
        남은 필요 금액 (0 미만이면 0)
    """
    remaining = float(target_amount) - float(current_saving)
    return max(0.0, remaining)


def calculate_months_to_goal(remaining_amount: float, monthly_saving: float) -> float | None:
    """
    남은 금액을 월 저축 가능액으로 나눠 목표까지 걸리는 개월 수를 계산합니다.

    Args:
        remaining_amount: 남은 필요 금액
        monthly_saving: 월 저축 가능액

    Returns:
        예상 개월 수. 월 저축 가능액이 0 이하이면 None
    """
    if monthly_saving <= 0:
        return None
    if remaining_amount <= 0:
        return 0.0
    return float(remaining_amount) / float(monthly_saving)


def convert_months_to_years_months(months: float | None) -> str:
    """
    개월 수를 'N년 M개월' 형식 문자열로 변환합니다.

    Args:
        months: 개월 수

    Returns:
        사람이 읽기 쉬운 기간 문자열
    """
    if months is None:
        return "계산 불가"
    if months <= 0:
        return "목표 달성 완료"

    total_months = int(round(months))
    years = total_months // 12
    remain_months = total_months % 12

    if years > 0 and remain_months > 0:
        return f"약 {years}년 {remain_months}개월"
    if years > 0:
        return f"약 {years}년"
    return f"약 {remain_months}개월"


def calculate_required_monthly_saving(remaining_amount: float, target_months: int) -> float | None:
    """
    목표 기간 내 달성하기 위해 필요한 월 저축액을 계산합니다.

    Args:
        remaining_amount: 남은 필요 금액
        target_months: 목표 기간 (개월)

    Returns:
        필요 월 저축액. 목표 기간이 0 이하이면 None
    """
    if target_months <= 0:
        return None
    if remaining_amount <= 0:
        return 0.0
    return float(remaining_amount) / float(target_months)


def calculate_preparation_score(user_data: dict[str, Any], target_data: dict[str, Any]) -> dict[str, Any]:
    """
    사용자 재정 정보와 목표 데이터를 바탕으로 주거 준비 점수(100점 만점)를 계산합니다.

    산정 기준:
      - 월수입 대비 저축률 (최대 25점)
      - 현재 저축액이 목표 금액에서 차지하는 비율 (최대 25점)
      - 월지출 비율 (최대 20점, 낮을수록 높은 점수)
      - 목표 기간 내 달성 가능 여부 (최대 20점)
      - 지원 정책 활용 가능성 (최대 10점)

    Args:
        user_data: 사용자 입력 정보
        target_data: 목표 금액·기간 등 계산 결과

    Returns:
        점수, 등급, 세부 항목 점수를 포함한 dict
    """
    income = float(user_data.get("monthly_income", 0))
    expense = float(user_data.get("monthly_expense", 0))
    monthly_saving = target_data.get("monthly_saving", 0) or 0
    target_amount = float(target_data.get("target_amount", 0))
    current_saving = float(user_data.get("current_saving", 0))
    achievable = target_data.get("achievable_in_target", False)
    age = int(user_data.get("age", 30))

    # 1. 저축률 (25점)
    savings_rate = (monthly_saving / income * 100) if income > 0 else 0
    if savings_rate >= 40:
        score_savings_rate = 25
    elif savings_rate >= 30:
        score_savings_rate = 20
    elif savings_rate >= 20:
        score_savings_rate = 15
    elif savings_rate >= 10:
        score_savings_rate = 10
    elif savings_rate > 0:
        score_savings_rate = 5
    else:
        score_savings_rate = 0

    # 2. 저축액 비율 (25점)
    saving_ratio = (current_saving / target_amount * 100) if target_amount > 0 else 0
    if saving_ratio >= 80:
        score_saving_ratio = 25
    elif saving_ratio >= 50:
        score_saving_ratio = 20
    elif saving_ratio >= 30:
        score_saving_ratio = 15
    elif saving_ratio >= 10:
        score_saving_ratio = 10
    elif saving_ratio > 0:
        score_saving_ratio = 5
    else:
        score_saving_ratio = 0

    # 3. 지출 비율 (20점) — 지출이 낮을수록 높은 점수
    expense_ratio = (expense / income * 100) if income > 0 else 100
    if expense_ratio <= 50:
        score_expense = 20
    elif expense_ratio <= 60:
        score_expense = 15
    elif expense_ratio <= 70:
        score_expense = 10
    elif expense_ratio <= 80:
        score_expense = 5
    else:
        score_expense = 0

    # 4. 목표 기간 내 달성 가능 (20점)
    if achievable:
        score_timeline = 20
    elif target_data.get("months_to_goal") is not None:
        overrun_ratio = target_data["months_to_goal"] / max(user_data.get("target_months", 1), 1)
        if overrun_ratio <= 1.2:
            score_timeline = 12
        elif overrun_ratio <= 1.5:
            score_timeline = 8
        elif overrun_ratio <= 2.0:
            score_timeline = 4
        else:
            score_timeline = 0
    else:
        score_timeline = 0

    # 5. 지원 정책 활용 가능성 (10점)
    score_policy = 0
    if age <= 34:
        score_policy += 5
    if user_data.get("job_status") in ("대학생", "취업준비생", "아르바이트생"):
        score_policy += 3
    if income <= 5_000_000:
        score_policy += 2
    score_policy = min(10, score_policy)

    total = score_savings_rate + score_saving_ratio + score_expense + score_timeline + score_policy

    if total >= 80:
        grade = "안정적으로 준비 중"
        grade_color = "#00B894"
    elif total >= 60:
        grade = "준비 가능성이 높음"
        grade_color = "#0984E3"
    elif total >= 40:
        grade = "전략 조정 필요"
        grade_color = "#FDCB6E"
    else:
        grade = "지출 관리와 지원 정책 활용 필요"
        grade_color = "#E17055"

    return {
        "total_score": round(total),
        "grade": grade,
        "grade_color": grade_color,
        "breakdown": {
            "저축률": score_savings_rate,
            "저축액 비율": score_saving_ratio,
            "지출 관리": score_expense,
            "목표 기간 달성": score_timeline,
            "지원 정책 활용": score_policy,
        },
    }


def build_target_result(
    user_data: dict[str, Any],
    target_amount: float,
) -> dict[str, Any]:
    """
    사용자 데이터와 목표 금액으로 재정 분석 결과 dict를 생성합니다.

    Args:
        user_data: 사용자 입력 정보
        target_amount: 해당 매물/목표의 금액

    Returns:
        계산 결과 dict
    """
    income = float(user_data.get("monthly_income", 0))
    expense = float(user_data.get("monthly_expense", 0))
    current_saving = float(user_data.get("current_saving", 0))
    target_months = int(user_data.get("target_months", 36))

    monthly_saving = calculate_monthly_saving(income, expense)
    remaining = calculate_remaining_amount(target_amount, current_saving)
    months_to_goal = calculate_months_to_goal(remaining, monthly_saving)
    required_monthly = calculate_required_monthly_saving(remaining, target_months)

    if remaining <= 0:
        achievable = True
    else:
        achievable = months_to_goal is not None and months_to_goal <= target_months

    return {
        "target_amount": target_amount,
        "monthly_saving": monthly_saving,
        "remaining_amount": remaining,
        "months_to_goal": months_to_goal,
        "period_text": convert_months_to_years_months(months_to_goal),
        "required_monthly_saving": required_monthly,
        "achievable_in_target": achievable,
        "target_months": target_months,
        "already_achieved": current_saving >= target_amount,
    }
