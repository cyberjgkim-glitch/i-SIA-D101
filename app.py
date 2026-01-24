import streamlit as st
import pandas as pd
from datetime import datetime
import requests
import re

# [D1.2003] Credentials 내재화 및 Adm 최적화 버전
st.set_page_config(page_title="i-SIA DEV Console (D1.2003)", layout="wide")

# 내재화된 텔레그램 정보 (D1.2003 고정)
INTERNAL_TOKEN = "8514321752:AAFBHsuT5AQbNXxQcKeG64Z38dSiOHE7S4E"
INTERNAL_CID = "-1002361186782"

# CSS: R1.0 Baseline UI 규격 (0.5줄 간격 및 일자 구분선) [cite: 2026-01-18]
st.markdown("""
    <style>
    .news-item { padding: 0.1rem 0; margin-bottom: 0.1rem; border: none; }
    .news-top { font-size: 0.85rem; color: #888; }
    .news-stock { font-weight: bold; color: #333; }
    .news-media { color: #bbb; font-size: 0.8rem; background: #f9f9f9; padding: 0 4px; }
    .headline { font-size: 1.05rem; font-weight: 500; margin-top: 1px; }
    .date-divider { border-top: 1px solid #eee; margin: 12px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -10px; font-size: 0.8rem; color: #aaa; }
    </style>
""", unsafe_allow_html=True)

# 1. ADM 영역 최적화 (왼쪽 배치)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    with st.expander("📊 1. 종목 및 테마 관리", expanded=True):
        stocks = st.text_area("종목명 입력 (쉼표 구분)", value="한화오션, 알테오젠, 한미반도체, 조선, 삼천당제약, ABL바이오")
    with st.expander("🔑 2. 핵심 감시 키워드 관리", expanded=True):
        # 토큰/ID 필드 제거 및 키워드 CRUD만 남김 [cite: 2026-01-18]
        keywords = st.text_area("감시 키워드 (수정/삭제 가능)", value="수주, 계약, 계약해제, 공시, 특허, 소송제기, 제소, 발주, 테스트, 임상")
    with st.expander("🚫 3. 제외 필터 관리", expanded=True):
        exclude = st.text_area("제외 매체/용어", value="종로, ABC")

# 2. 지능형 판정 엔진 (D1.2003) [cite: 2026-01-18]
def intelligent_grade(title):
    # CEO 발언 및 구체적 시점 분석 (S+ 등급) [cite: 2026-01-18]
    if re.search(r"(CEO|대표이사|회장).*?(다음주|이번달|내달|1개월|곧)", title):
        return "S+", "CEO 시점 암시"
    if any(k in title for k in ["수주", "계약", "공시", "제소", "체결", "특허"]):
        return "S", "실체적 긴급 사건"
    if any(k in title for k in ["테스트", "임상", "IND"]):
        return "A", "프로그레스 진전"
    return "C", "단순 정보"

# 3. 메인 화면 및 UAT 주입
st.title("🚀 Jonggwon's Integrated Intel v13.6")

if 'db' not in st.session_state: st.session_state.db = []
if 'dup_check' not in st.session_state: st.session_state.dup_check = {}

with st.expander("📥 통합 테스트(UAT) 시나리오 주입", expanded=True):
    c1, c2 = st.columns([1, 4])
    with c1: in_stock = st.selectbox("종목", [s.strip() for s in stocks.split(",")])
    with c2: in_title = st.text_input("뉴스 제목 입력")
    
    if st.button("D1.2003 엔진 가동 및 PUSH"):
        # 중복 체크 (5건 이상 차단)
        key = f"{in_stock}_{in_title}"
        st.session_state.dup_check[key] = st.session_state.dup_check.get(key, 0) + 1
        
        if st.session_state.dup_check[key] > 5:
            st.error("⚠️ 5건 초과 중복 데이터 - 명세서 규칙에 의거 차단됨")
        elif any(ex.strip() in in_title for ex in exclude.split(",") if ex.strip()):
            st.warning("🚫 제외 필터 작동 - 리스트 저장 배제")
        else:
            grade, reason = intelligent_grade(in_title)
            now = datetime.now()
            entry = {"date": now.strftime("%Y. %m. % d"), "stock": in_stock, "time": now.strftime("%Y. %m. %d %H:%M"), "media": "UAT Engine", "title": in_title, "grade": grade}
            st.session_state.db.insert(0, entry)
            
            # 텔레그램 PUSH (S/A 등급 전용 - 내재화된 정보 사용) [cite: 2026-01-18]
            if grade in ["S", "S+", "A"]:
                tg_time = now.strftime("%m. %d %H:%M")
                msg = f"[{in_stock}] {tg_time}\n🔴 **{in_title}**\n(판정: {grade} - {reason})"
                res = requests.post(f"https://api.telegram.org/bot{INTERNAL_TOKEN}/sendMessage", data={"chat_id": INTERNAL_CID, "text": msg})
                if res.status_code == 200: st.success("✅ 푸시 발송 성공 (내재화 Credential 사용)")

# 4. 뉴스 게시판 렌더링 (Baseline R1.0 Style) [cite: 2026-01-18]
curr_date = ""
for item in st.session_state.db:
    if item['date'] != curr_date:
        curr_date = item['date']
        st.markdown(f'<div class="date-divider"><span class="date-label">{curr_date} (수집일 기준)</span></div>', unsafe_allow_html=True)
    
    st.markdown(f"""
        <div class="news-item">
            <div class="news-top">
                <span class="news-stock">[{item['stock']}]</span> {item['grade']} | {item['time']} <span class="news-media">{item['media']}</span>
            </div>
            <div class="headline">{"🚨 " if item['grade'] in ['S', 'S+'] else ""}{item['title']}</div>
        </div>
    """, unsafe_allow_html=True)
    
