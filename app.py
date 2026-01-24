import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import requests
import re

# [D1.20002] 통합 관리 및 24시간 필터/지능형 엔진 강화 버전
st.set_page_config(page_title="i-SIA DEV Console (D1.20002)", layout="wide")

# 텔레그램 Credential 내재화 (정확한 토큰 구조 반영)
INTERNAL_TOKEN = "8514321752:AAFBHsuT5AQbNXxQcKeG64Z38dSiOHE7S4E"
INTERNAL_CID = "-1002361186782"

# CSS: R1.0 Baseline UI 규격 (0.5줄 간격 및 일자 구분선)
st.markdown("""
    <style>
    .news-item { padding: 0.1rem 0; margin-bottom: 0.1rem; border: none; }
    .news-top { font-size: 0.85rem; color: #888; }
    .news-stock { font-weight: bold; color: #333; }
    .headline { font-size: 1.05rem; font-weight: 500; margin-top: 1px; }
    .date-divider { border-top: 1px solid #eee; margin: 12px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -10px; font-size: 0.8rem; color: #aaa; }
    </style>
""", unsafe_allow_html=True)

# 1. ADM 영역 (왼쪽 배치)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    with st.expander("📊 1. 종목 및 테마 관리", expanded=True):
        stocks_input = st.text_area("종목명 (쉼표 구분)", value="한미반도체, HPSP, 알테오젠, ABL바이오, 삼천당제약, 조선")
    with st.expander("🔑 2. 핵심 감시 키워드 관리", expanded=True):
        keywords_input = st.text_area("감시 키워드", value="수주, 계약, 계약해제, 공시, 특허, 소송제기, 제소, 승인, 발주")
    with st.expander("🚫 3. 제외 필터 관리", expanded=True):
        exclude_input = st.text_area("제외 매체/용어", value="종로, ABC")

# 2. 지능형 판정 엔진 (24시간 필터 및 Context Analysis)
def analyze_intelligence(title, source_dt):
    # (1) 24시간 유효성 체크
    if datetime.now() - source_dt > timedelta(hours=24):
        return "Ignore", "24시간 경과 노후 뉴스"

    # (2) CEO 발언 및 구체적 시점 분석 (S+)
    ceo_pattern = r"(CEO|대표이사|회장|사장).*?(암시|언급|발언|가시화|가시권)"
    time_pattern = r"(다음주|이번달|내달|1개월|2주|곧)"
    if re.search(ceo_pattern, title) and re.search(time_pattern, title):
        return "S+", "CEO 시점 암시 (매우 신뢰)"
    
    # (3) 신규 실체적 사건 (S)
    if any(k in title for k in ["수주", "계약", "체결", "공시", "제소", "발주"]):
        return "S", "긴급 실체적 사건"
        
    return "C", "단순 정보"

# 3. 메인 화면 및 UAT 주입
st.title("🚀 Jonggwon's Integrated Intel v13.6")

if 'db' not in st.session_state: st.session_state.db = []
if 'count' not in st.session_state: st.session_state.count = {}

with st.expander("📥 통합 테스트(UAT) 시나리오 주입 (D1.20002)", expanded=True):
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1: in_stock = st.selectbox("종목", [s.strip() for s in stocks_input.split(",")])
    with col2: in_title = st.text_input("뉴스 제목")
    with col3: in_time = st.text_input("원천 일시 (YYYY-MM-DD HH:MM)", value=datetime.now().strftime("%Y-%m-%d %H:%M"))
    
    if st.button("D1.20002 엔진 가동 및 PUSH"):
        source_dt = datetime.strptime(in_time, "%Y-%m-%d %H:%M")
        grade, reason = analyze_intelligence(in_title, source_dt)
        key = f"{in_stock}_{in_title}"
        st.session_state.count[key] = st.session_state.count.get(key, 0) + 1
        
        # 중복 차단 및 제외 필터
        if st.session_state.count[key] > 5 or grade == "Ignore":
            st.warning(f"⚠️ 필터링됨: {reason if grade == 'Ignore' else '5건 초과 중복'}")
        else:
            entry = {"date": source_dt.strftime("%Y. %m. %d"), "stock": in_stock, "time": source_dt.strftime("%Y. %m. %d %H:%M"), "media": "UAT Engine", "title": in_title, "grade": grade, "reason": reason}
            st.session_state.db.insert(0, entry)
            
            # 텔레그램 PUSH (S/A 등급 전용)
            if grade in ["S", "S+", "A"]:
                tg_time = source_dt.strftime("%m. %d %H:%M")
                msg = f"[{in_stock}] {tg_time}\n🔴 **{in_title}**\n({grade}: {reason})"
                res = requests.post(f"https://api.telegram.org/bot{INTERNAL_TOKEN}/sendMessage", data={"chat_id": INTERNAL_CID, "text": msg, "parse_mode": "Markdown"})
                if res.status_code == 200: st.success("✅ 푸시 성공")
                else: st.error(f"❌ 푸시 실패: {res.text}")

# 4. 뉴스 게시판 렌더링
curr_date = ""
for item in st.session_state.db:
    if item['date'] != curr_date:
        curr_date = item['date']
        st.markdown(f'<div class="date-divider"><span class="date-label">{curr_date} (수집일 기준)</span></div>', unsafe_allow_html=True)
    st.markdown(f"""<div class="news-item"><div class="news-top"><span class="news-stock">[{item['stock']}]</span> {item['grade']} | {item['time']}</div><div class="headline">{"🚨 " if item['grade'] in ['S', 'S+'] else ""}{item['title']}</div></div>""", unsafe_allow_html=True)
