import streamlit as st
import pandas as pd
from datetime import datetime
import requests
import re

# [D1.20001] 통합 관리 및 지능형 엔진 총정리 버전
st.set_page_config(page_title="i-SIA DEV Console (D1.20001)", layout="wide")

# 텔레그램 Credential 내재화 (공백 자동 제거 로직 포함)
# image_179672.png에서 확인된 토큰과 image_1648f0.png의 ID를 사용합니다.
RAW_TOKEN = "8514321752:AAFBHsuT5AQbNXxQcKeG64Z38dSiOHE7S4E"
INTERNAL_TOKEN = RAW_TOKEN.strip().replace(" ", "").replace("\n", "")
INTERNAL_CID = "-1002361186782"

# CSS: R1.0 Baseline UI 가독성 규격 (0.5줄 간격 및 일자 구분선)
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

# 1. ADM 영역 (왼쪽 배치 - 명세서 R1.0 복구)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    with st.expander("📊 1. 종목 및 테마 관리", expanded=True):
        stocks_input = st.text_area("종목명 입력 (쉼표 구분)", value="한미반도체, HPSP, 알테오젠, ABL바이오, 삼천당제약, 조선")
    with st.expander("🔑 2. 핵심 감시 키워드 관리", expanded=True):
        # 토큰/ID 필드는 내재화되어 숨김 처리하거나 확인용으로만 둡니다.
        st.caption(f"Telegram PUSH: {INTERNAL_CID} (Active)")
        keywords_input = st.text_area("감시 키워드", value="수주, 계약, 공시, 특허, 제소, 승인, 발주")
    with st.expander("🚫 3. 제외 필터 관리", expanded=True):
        exclude_input = st.text_area("제외 매체/용어", value="종로, ABC")

# 2. 지능형 판정 엔진 (Context Analysis Logic) [cite: 2026-01-18]
def analyze_intelligence(title):
    # CEO/경영진 발언 및 1개월 이내 구체적 시점 분석 (S+ 등급)
    ceo_pattern = r"(CEO|대표이사|회장|사장).*?(암시|언급|발언|가시화|가시권)"
    time_pattern = r"(다음주|이번달|내달|1개월|2주|곧)"
    
    if re.search(ceo_pattern, title) and re.search(time_pattern, title):
        return "S+", "CEO 시점 암시 (매우 신뢰)"
    
    # 신규 사건 발생 (S 등급) [cite: 2026-01-16]
    urgent_keywords = ["수주", "계약", "체결", "공시", "특허제소", "계약파기", "발주"]
    if any(k in title for k in urgent_keywords):
        return "S", "긴급 실체적 사건 포착"
    
    # 진전도 분석 (A 등급) [cite: 2026-01-16]
    progress_keywords = ["테스트", "임상", "IND", "승인", "진전"]
    if any(k in title for k in progress_keywords):
        return "A", "프로그레스 진전 확인"
        
    return "C", "단순 정보/추세"

# 3. 메인 화면 및 UAT 주입
st.title("🚀 Jonggwon's Integrated Intel v13.6")

if 'db' not in st.session_state: st.session_state.db = []
if 'count' not in st.session_state: st.session_state.count = {}

with st.expander("📥 통합 테스트(UAT) 시나리오 주입 (D1.20001)", expanded=True):
    col1, col2 = st.columns([1, 4])
    with col1: in_stock = st.selectbox("종목", [s.strip() for s in stocks_input.split(",")])
    with col2: in_title = st.text_input("뉴스 제목 입력")
    
    if st.button("D1.20001 엔진 가동 및 PUSH"):
        grade, reason = analyze_intelligence(in_title)
        key = f"{in_stock}_{in_title}"
        st.session_state.count[key] = st.session_state.count.get(key, 0) + 1
        
        # 중복 체크 (5건 이상 차단)
        if st.session_state.count[key] > 5:
            st.error(f"⚠️ 5건 초과 중복 데이터 차단됨 (현재 {st.session_state.count[key]}회)")
        elif any(ex.strip() in in_title for ex in exclude_input.split(",") if ex.strip()):
            st.warning("🚫 제외 필터 작동 - 저장 배제")
        else:
            now = datetime.now()
            entry = {"date": now.strftime("%Y. %m. %d"), "stock": in_stock, "time": now.strftime("%Y. %m. %d %H:%M"), "media": "UAT Engine", "title": in_title, "grade": grade, "reason": reason}
            st.session_state.db.insert(0, entry)
            
            # 텔레그램 PUSH (S/A 등급 전용)
            if grade in ["S", "S+", "A"]:
                tg_time = now.strftime("%m. %d %H:%M") # 연도 제외 가독성 패치
                msg = f"[{in_stock}] {tg_time}\n🔴 **{in_title}**\n(판정: {grade} - {reason})"
                url = f"https://api.telegram.org/bot{INTERNAL_TOKEN}/sendMessage"
                res = requests.post(url, data={"chat_id": INTERNAL_CID, "text": msg, "parse_mode": "Markdown"})
                if res.status_code == 200: st.success("✅ 텔레그램 푸시 성공")
                else: st.error(f"❌ 푸시 실패: {res.text}")

# 4. 뉴스 게시판 렌더링 (R1.0 Style)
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
            <div class="headline">{"🚨 " if item['grade'] in ['S', 'S+'] else ""}{item['title']} <span style="font-size:0.8rem; color:blue;">({item['reason']})</span></div>
        </div>
    """, unsafe_allow_html=True)
