"""
AI 재테크 주거 준비 플랫폼 — Streamlit 메인 앱
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data import (
    filter_by_region,
    get_real_estate_data,
    get_region_average_prices,
    get_regions,
    get_target_amount,
)
from finance_utils import (
    build_target_result,
    calculate_monthly_saving,
    calculate_preparation_score,
    format_currency,
)
from recommendation import (
    generate_ai_report,
    recommend_financial_products,
    recommend_support_programs,
)

# ---------------------------------------------------------------------------
# 페이지 설정 & 스타일
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="AI 재테크 주거 준비 플랫폼",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Noto Sans KR', sans-serif;
    }

    .main-header {
        background: linear-gradient(135deg, #0984E3 0%, #00CEC9 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.5rem;
    }
    .main-header h1 {
        color: white !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.3rem !important;
    }
    .main-header p.subtitle {
        color: rgba(255,255,255,0.92) !important;
        font-size: 1.15rem !important;
        margin-bottom: 0.8rem !important;
    }
    .main-header p.desc {
        color: rgba(255,255,255,0.85) !important;
        font-size: 0.95rem !important;
        margin: 0 !important;
    }

    .metric-card {
        background: #ffffff;
        border: 1px solid #e8f4fd;
        border-radius: 12px;
        padding: 1.2rem 1.4rem;
        box-shadow: 0 2px 8px rgba(9,132,227,0.08);
        margin-bottom: 0.8rem;
    }
    .metric-card .label {
        color: #636e72;
        font-size: 0.85rem;
        margin-bottom: 0.3rem;
    }
    .metric-card .value {
        color: #2d3436;
        font-size: 1.5rem;
        font-weight: 700;
    }
    .metric-card .value.highlight {
        color: #0984E3;
        font-size: 1.7rem;
    }

    .property-card {
        background: #ffffff;
        border: 1px solid #dfe6e9;
        border-radius: 14px;
        padding: 1.4rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.04);
        border-left: 4px solid #00CEC9;
    }
    .property-card h4 {
        color: #2d3436;
        margin: 0 0 0.5rem 0;
        font-size: 1.1rem;
    }
    .property-card .period-highlight {
        background: linear-gradient(135deg, #e8f8f5, #dff9fb);
        border-radius: 10px;
        padding: 0.8rem 1rem;
        margin: 0.8rem 0;
        text-align: center;
    }
    .property-card .period-highlight .period-text {
        color: #0984E3;
        font-size: 1.3rem;
        font-weight: 700;
    }

    .rec-card {
        background: #f8fbff;
        border: 1px solid #d6eaf8;
        border-radius: 12px;
        padding: 1.2rem;
        margin-bottom: 0.8rem;
    }
    .rec-card h5 {
        color: #0984E3;
        margin: 0 0 0.5rem 0;
    }
    .rec-card p {
        color: #636e72;
        font-size: 0.88rem;
        margin: 0.2rem 0;
    }

    .ai-report {
        background: linear-gradient(135deg, #f8fbff, #e8f8f5);
        border: 1px solid #b2dfdb;
        border-radius: 14px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .ai-report h4 {
        color: #00695c;
        margin-top: 0;
    }

    .disclaimer {
        background: #fff8e1;
        border: 1px solid #ffe082;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        font-size: 0.85rem;
        color: #795548;
        margin: 1rem 0;
    }

    .score-grade {
        font-size: 1.2rem;
        font-weight: 600;
        text-align: center;
        margin-top: 0.5rem;
    }

    div[data-testid="stSidebar"] {
        background-color: #f8fbff;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def convert_months_label(months: int) -> str:
    """개월 수를 짧은 라벨로 변환합니다."""
    years = months // 12
    remain = months % 12
    if years > 0 and remain > 0:
        return f"{years}년 {remain}개월"
    if years > 0:
        return f"{years}년"
    return f"{months}개월"


# ---------------------------------------------------------------------------
# 헤더
# ---------------------------------------------------------------------------

st.markdown(
    """
    <div class="main-header">
        <h1>🏠 AI 재테크 주거 준비 플랫폼</h1>
        <p class="subtitle">내 월급으로 원하는 집까지 얼마나 걸릴까?</p>
        <p class="desc">월수입, 저축액, 목표 지역을 입력하면 원하는 주거 목표까지 걸리는 기간과
        받을 수 있는 청년 금융 지원 정보를 함께 분석해드립니다.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# 사이드바 — 사용자 입력
# ---------------------------------------------------------------------------

with st.sidebar:
    st.header("📋 내 재정 정보")

    age = st.number_input("나이", min_value=18, max_value=50, value=27, step=1)
    job_status = st.selectbox(
        "직업 상태",
        ["대학생", "아르바이트생", "직장인", "취업준비생"],
    )
    monthly_income = st.number_input(
        "월수입 (원)", min_value=0, value=3_000_000, step=100_000, format="%d"
    )
    monthly_expense = st.number_input(
        "월지출 (원)", min_value=0, value=2_200_000, step=100_000, format="%d"
    )
    current_saving = st.number_input(
        "현재 저축액 (원)", min_value=0, value=15_000_000, step=1_000_000, format="%d"
    )
    monthly_saving_goal = st.number_input(
        "월 저축 목표액 (원)", min_value=0, value=800_000, step=50_000, format="%d"
    )
    target_months = st.slider("목표 기간 (개월)", min_value=6, max_value=120, value=36, step=6)
    region = st.selectbox("거주 희망 지역", get_regions())
    housing_goal = st.selectbox(
        "주거 목표", ["전세", "매매", "월세 보증금 마련"]
    )
    risk_tolerance = st.selectbox(
        "위험 성향", ["안정형", "중립형", "적극형"]
    )

user_data = {
    "age": age,
    "job_status": job_status,
    "monthly_income": monthly_income,
    "monthly_expense": monthly_expense,
    "current_saving": current_saving,
    "monthly_saving_goal": monthly_saving_goal,
    "target_months": target_months,
    "region": region,
    "housing_goal": housing_goal,
    "risk_tolerance": risk_tolerance,
}

monthly_saving = calculate_monthly_saving(monthly_income, monthly_expense)

# ---------------------------------------------------------------------------
# 예외 처리 & 경고
# ---------------------------------------------------------------------------

has_error = False

if monthly_income <= 0:
    st.error("⚠️ 월수입을 0원보다 크게 입력해 주세요. 소득 정보가 있어야 분석이 가능합니다.")
    has_error = True

if monthly_expense > monthly_income and monthly_income > 0:
    st.warning(
        "⚠️ 월지출이 월수입보다 큽니다. 지출을 줄이지 않으면 저축이 어렵고 "
        "주거 목표 달성 기간을 계산할 수 없습니다."
    )

if monthly_saving <= 0 and monthly_income > 0:
    st.warning(
        "⚠️ 월 저축 가능액이 0원 이하입니다. "
        "지출을 조정해 월수입보다 적게 쓰도록 계획해 보세요."
    )

if target_months <= 0:
    st.error("⚠️ 목표 기간은 1개월 이상으로 설정해 주세요.")
    has_error = True

# ---------------------------------------------------------------------------
# 재정 요약 메트릭
# ---------------------------------------------------------------------------

if not has_error:
    region_df = filter_by_region(region)

    if region_df.empty:
        st.error(f"⚠️ '{region}' 지역의 부동산 데이터가 없습니다. 다른 지역을 선택해 주세요.")
    else:
        # 지역 평균 목표 금액으로 전체 요약 계산
        avg_target = region_df.apply(
            lambda r: get_target_amount(r, housing_goal), axis=1
        ).mean()
        summary_result = build_target_result(user_data, avg_target)

        st.subheader("💰 내 재정 현황")

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(
                f'<div class="metric-card"><div class="label">월 저축 가능액</div>'
                f'<div class="value highlight">{format_currency(monthly_saving)}</div></div>',
                unsafe_allow_html=True,
            )
        with col2:
            st.markdown(
                f'<div class="metric-card"><div class="label">지역 평균 목표 금액</div>'
                f'<div class="value">{format_currency(avg_target)}</div></div>',
                unsafe_allow_html=True,
            )
        with col3:
            st.markdown(
                f'<div class="metric-card"><div class="label">남은 필요 금액</div>'
                f'<div class="value">{format_currency(summary_result["remaining_amount"])}</div></div>',
                unsafe_allow_html=True,
            )
        with col4:
            st.markdown(
                f'<div class="metric-card"><div class="label">예상 준비 기간</div>'
                f'<div class="value highlight">{summary_result["period_text"]}</div></div>',
                unsafe_allow_html=True,
            )

        # 목표 기간 달성 여부
        if summary_result["already_achieved"]:
            st.success("🎉 현재 저축액이 목표 금액을 이미 충족했습니다!")
        elif summary_result["achievable_in_target"]:
            st.success(
                f"✅ 목표 기간 {target_months}개월 내 달성 가능해 보입니다. "
                f"현재 패턴을 유지해 보세요."
            )
        else:
            req = summary_result.get("required_monthly_saving")
            if req is not None:
                st.info(
                    f"📌 목표 기간 내 달성하려면 월 {format_currency(req)} 이상 저축이 필요합니다. "
                    f"(현재 월 저축 가능액: {format_currency(monthly_saving)})"
                )

        if monthly_saving_goal > 0 and monthly_saving > 0:
            if monthly_saving >= monthly_saving_goal:
                st.caption(
                    f"✅ 월 저축 목표액 {format_currency(monthly_saving_goal)}을(를) "
                    f"달성할 수 있는 수준입니다."
                )
            else:
                st.caption(
                    f"📎 월 저축 목표액 {format_currency(monthly_saving_goal)} 대비 "
                    f"{format_currency(monthly_saving_goal - monthly_saving)} 부족합니다."
                )

        st.divider()

        # -------------------------------------------------------------------
        # 주거 준비 점수
        # -------------------------------------------------------------------

        score_data = calculate_preparation_score(user_data, summary_result)

        st.subheader("📊 주거 준비 점수")

        score_col1, score_col2 = st.columns([1, 2])
        with score_col1:
            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=score_data["total_score"],
                    number={"suffix": "점", "font": {"size": 36}},
                    title={"text": "준비 점수", "font": {"size": 16}},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": score_data["grade_color"]},
                        "steps": [
                            {"range": [0, 40], "color": "#ffeaa7"},
                            {"range": [40, 60], "color": "#dfe6e9"},
                            {"range": [60, 80], "color": "#74b9ff"},
                            {"range": [80, 100], "color": "#55efc4"},
                        ],
                        "threshold": {
                            "line": {"color": "red", "width": 2},
                            "thickness": 0.75,
                            "value": 80,
                        },
                    },
                )
            )
            fig_gauge.update_layout(height=280, margin=dict(t=40, b=20, l=30, r=30))
            st.plotly_chart(fig_gauge, use_container_width=True)
            st.markdown(
                f'<p class="score-grade" style="color:{score_data["grade_color"]}">'
                f'{score_data["grade"]}</p>',
                unsafe_allow_html=True,
            )

        with score_col2:
            breakdown = score_data["breakdown"]
            fig_bar = go.Figure(
                go.Bar(
                    x=list(breakdown.values()),
                    y=list(breakdown.keys()),
                    orientation="h",
                    marker_color="#0984E3",
                    text=[f"{v}점" for v in breakdown.values()],
                    textposition="outside",
                )
            )
            fig_bar.update_layout(
                title="점수 세부 항목",
                height=280,
                margin=dict(t=40, b=20, l=10, r=10),
                xaxis=dict(range=[0, 30]),
            )
            st.plotly_chart(fig_bar, use_container_width=True)

        st.divider()

        # -------------------------------------------------------------------
        # 데이터 시각화
        # -------------------------------------------------------------------

        st.subheader("📈 재정·목표 시각화")

        viz_col1, viz_col2 = st.columns(2)

        with viz_col1:
            # 목표 금액 대비 현재 저축액
            saving_pct = min(
                100, (current_saving / avg_target * 100) if avg_target > 0 else 0
            )
            st.markdown("**목표 금액 대비 현재 저축액**")
            st.progress(saving_pct / 100)
            st.caption(
                f"{format_currency(current_saving)} / {format_currency(avg_target)} "
                f"({saving_pct:.1f}%)"
            )

            # 월수입/지출/저축 비교
            fig_income = go.Figure(
                go.Bar(
                    x=["월수입", "월지출", "월 저축 가능액"],
                    y=[monthly_income, monthly_expense, max(0, monthly_saving)],
                    marker_color=["#0984E3", "#E17055", "#00CEC9"],
                    text=[
                        format_currency(monthly_income),
                        format_currency(monthly_expense),
                        format_currency(max(0, monthly_saving)),
                    ],
                    textposition="outside",
                )
            )
            fig_income.update_layout(
                title="월수입 · 월지출 · 월저축 비교",
                height=350,
                yaxis_title="금액 (원)",
            )
            st.plotly_chart(fig_income, use_container_width=True)

        with viz_col2:
            # 지역별 평균 가격 비교
            avg_prices = get_region_average_prices()
            if housing_goal == "전세":
                price_col = "평균 전세가"
            elif housing_goal == "매매":
                price_col = "평균 매매가"
            else:
                deposit_avg = (
                    get_real_estate_data()
                    .groupby("지역명", as_index=False)["월세 보증금"]
                    .mean()
                    .rename(columns={"월세 보증금": "평균 월세보증금"})
                )
                avg_prices = avg_prices.merge(deposit_avg, on="지역명")
                price_col = "평균 월세보증금"

            fig_region = go.Figure(
                go.Bar(
                    x=avg_prices["지역명"],
                    y=avg_prices[price_col],
                    marker_color="#00CEC9",
                    text=[format_currency(v) for v in avg_prices[price_col]],
                    textposition="outside",
                )
            )
            fig_region.update_layout(
                title=f"지역별 평균 {housing_goal} 가격 비교",
                height=350,
                xaxis_tickangle=-30,
                yaxis_title="금액 (원)",
            )
            st.plotly_chart(fig_region, use_container_width=True)

            # 목표 기간 vs 예상 준비 기간
            est_months = summary_result.get("months_to_goal") or 0
            fig_timeline = go.Figure(
                go.Bar(
                    x=["목표 기간", "예상 준비 기간"],
                    y=[target_months, est_months],
                    marker_color=["#0984E3", "#E17055" if est_months > target_months else "#00CEC9"],
                    text=[
                        convert_months_label(target_months),
                        summary_result["period_text"],
                    ],
                    textposition="outside",
                )
            )
            fig_timeline.update_layout(
                title="목표 기간 vs 예상 준비 기간",
                height=300,
                yaxis_title="개월",
            )
            st.plotly_chart(fig_timeline, use_container_width=True)

        st.divider()

        # -------------------------------------------------------------------
        # 부동산 정보 카드
        # -------------------------------------------------------------------

        st.subheader(f"🏘️ {region} 부동산 정보")

        price_label = {
            "전세": "전세가",
            "매매": "매매가",
            "월세 보증금 마련": "월세 보증금",
        }[housing_goal]

        for _, prop in region_df.iterrows():
            target_amount = get_target_amount(prop, housing_goal)
            result = build_target_result(user_data, target_amount)

            achievable_icon = "✅" if result["achievable_in_target"] else "⏳"
            achievable_text = (
                f"목표 기간({target_months}개월) 내 달성 가능"
                if result["achievable_in_target"]
                else f"목표 기간보다 더 걸릴 수 있음"
            )

            if result["already_achieved"]:
                period_display = "이미 목표 금액 충족!"
            else:
                period_display = f"현재 저축 패턴 기준 {result['period_text']} 필요"

            st.markdown(
                f"""
                <div class="property-card">
                    <h4>{prop['매물명']}</h4>
                    <p>📍 {prop['지역명']} · {prop['주거 형태']} · {prop['평수']}평</p>
                    <p>💵 {price_label}: <strong>{format_currency(target_amount)}</strong>
                       &nbsp;|&nbsp; 월세: {format_currency(prop['월세'])}</p>
                    <p>🚇 {prop['교통 정보']}</p>
                    <p>✨ {prop['특징']}</p>
                    <div class="period-highlight">
                        <div style="color:#636e72; font-size:0.85rem;">내 기준 준비 기간</div>
                        <div class="period-text">{period_display}</div>
                    </div>
                    <p>💰 남은 필요 금액: <strong>{format_currency(result['remaining_amount'])}</strong></p>
                    <p>{achievable_icon} {achievable_text}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.divider()

        # -------------------------------------------------------------------
        # 추천 지원 정책 & 금융상품
        # -------------------------------------------------------------------

        st.subheader("🎯 추천 지원 정책 & 금융상품")

        st.markdown(
            '<div class="disclaimer">'
            "ℹ️ 아래 정보는 <strong>참고용 예시 데이터</strong>이며, 실제 가입·신청을 권유하는 것이 아닙니다. "
            "부동산 가격과 금융·지원 정보는 실제와 다를 수 있으므로, "
            "신청 전 반드시 공식 기관·금융사에서 최신 조건을 확인해 주세요."
            "</div>",
            unsafe_allow_html=True,
        )

        rec_tab1, rec_tab2 = st.tabs(["청년 지원 정책", "금융상품"])

        with rec_tab1:
            programs = recommend_support_programs(user_data)
            for prog in programs:
                st.markdown(
                    f"""
                    <div class="rec-card">
                        <h5>🏛️ {prog['상품/정책명']}
                            <span style="font-size:0.75rem; color:#b2bec3;">
                            ({prog['카테고리']})</span></h5>
                        <p><strong>추천 이유:</strong> {prog['추천 이유']}</p>
                        <p><strong>예상 도움 효과:</strong> {prog['예상 도움 효과']}</p>
                        <p><strong>적합 대상:</strong> {prog['적합 대상']}</p>
                        <p><strong>주의사항:</strong> {prog['주의사항']}</p>
                        <p><strong>신청 전 확인:</strong> {prog['신청 전 확인']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with rec_tab2:
            products = recommend_financial_products(user_data)
            for prod in products:
                st.markdown(
                    f"""
                    <div class="rec-card">
                        <h5>💳 {prod['상품/정책명']}
                            <span style="font-size:0.75rem; color:#b2bec3;">
                            ({prod['카테고리']})</span></h5>
                        <p><strong>추천 이유:</strong> {prod['추천 이유']}</p>
                        <p><strong>예상 도움 효과:</strong> {prod['예상 도움 효과']}</p>
                        <p><strong>적합 대상:</strong> {prod['적합 대상']}</p>
                        <p><strong>주의사항:</strong> {prod['주의사항']}</p>
                        <p><strong>신청 전 확인:</strong> {prod['신청 전 확인']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.divider()

        # -------------------------------------------------------------------
        # AI 분석 리포트
        # -------------------------------------------------------------------

        st.subheader("🤖 AI 분석 리포트")

        first_prop = region_df.iloc[0]
        target_data = {
            "매물명": first_prop["매물명"],
            "지역명": first_prop["지역명"],
            "target_amount": get_target_amount(first_prop, housing_goal),
        }
        report_result = build_target_result(user_data, target_data["target_amount"])
        report = generate_ai_report(user_data, target_data, report_result)

        st.markdown(
            f"""
            <div class="ai-report">
                <h4>📋 종합 분석</h4>
                <p>{report['full_text']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        r_col1, r_col2 = st.columns(2)
        with r_col1:
            st.markdown("**현재 재정 상태**")
            st.write(report["summary"])
            st.markdown("**가장 큰 문제점**")
            st.write(report["problem"])
        with r_col2:
            st.markdown("**예상 준비 기간**")
            st.write(report["period"])
            st.markdown("**개선 전략**")
            st.write(report["improvement"])

        st.markdown("**추천 행동 3가지**")
        st.write(report["actions"])
