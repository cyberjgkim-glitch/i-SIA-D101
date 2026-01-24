import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import requests
import re
import hashlib

# [D1.30002] Baseline: R1.0 | Intelligence: v1.5 | Status: UAT Ready
st.set_page_config(page_title="i-SIA DEV Console (D1.30002)", layout="wide")

# 1. Credentials 내재화 (R1.0 기반 고정)
INTERNAL_TOKEN = "8514321752:AAFBHsuT5AQbNXxQcKeG64Z38dSiOHE7S4E"
INTERNAL_CID = "-1002361186782" # 혹은 개인 ID: 8555008565

# 2. UI 스타일 정의 (R1.0 Baseline 규격)
st.markdown("""
    <style>
    .news-item { padding: 0.15rem 0; margin-bottom: 0.15rem; border-bottom: 1px solid #f0f0f0; }
    .news-top { font-size: 0.85rem; color: #888; }
    .news-stock { font-weight: bold; color: #333; }
    .headline { font-size: 1.05rem; font-weight: 500; margin-top: 2px; }
    .date-divider { border-top: 2px solid #eee; margin: 20px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -12px; font-size: 0.85rem; color: #666; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# 3. 지능형 엔진 및 필터 로직
def analyze_intelligence(title, source_dt):
    if datetime.now() - source_dt > timedelta(hours=24):
        return "Ignore", "24시간 경과 노후 뉴스"
    
    # 지능형 S+ 등급: CEO/경영진 + 구체적 시점
    if re.search(r"(CEO|대표이사|회장|경영진)", title) and re.search(r"(다음주|내달|1개월|곧|가시화)", title):
        return "S+", "CEO 시점 암시 (신뢰도 최상)"
    
    if any(k in title for k in ["수주", "계약", "체결", "공시", "특허", "제소", "발주"]):
        return "S", "긴급 실체적 사건"
    if any(k in title for k in ["임상", "IND", "승인", "테스트"]):
        return "A", "프로그레스 유의미 진전"
    
    return "C", "단순 정보/추세"

# 4. ADM 영역 (사이드바)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    stocks_input = st.text_area("대상 종목", value="한미반도체, HPSP, 알테오젠, ABL바이오, 삼천당제약, 조선")
    keywords = st.text_area("감시 키워드", value="수주, 계약, 공시, 특허, 제소, 승인, 발주")
    exclude_input = st.text_area("제외 필터", value="종로, ABC")

# 5. 메인 화면 및 실데이터 (최근 5일간)
st.title("🚀 Jonggwon's Integrated Intel v13.6")

if 'db' not in st.session_state:
    # UAT용 기초 데이터 로드 (최근 5일)
    st.session_state.db = [
        {"date": "2026. 01. 24", "stock": "조선", "time": "10:12", "media": "UAT Test", "title": "페루 잠수함 4척 발주를 위한 최종 협의 진행", "grade": "S"},
        {"date": "2026. 01. 23", "stock": "삼천당제약", "time": "11:16", "media": "하이뉴스", "title": "🚨 [속보] 일본 제약사와 경구용 비만치료제 판매 계약 체결", "grade": "S"},
        {"date": "2026. 01. 23", "stock": "ABL바이오", "time": "09:30", "media": "이데일리", "title": "이중항체 ADC 'ABL206' 美 임상 1상 IND 승인", "grade": "A"},
        {"date": "2026. 01. 22", "stock": "알테오젠", "time": "14:45", "media": "UAT Engine", "title": "CEO, 다음 주 글로벌 빅파마와 SC 제형 추가 계약 추진 가시화", "grade": "S+"},
        {"date": "2026. 01. 21", "stock": "한미반도체", "time": "15:30", "media": "머니S", "title": "AI 메모리 대응 싱가포르 현지 법인 설립 완료", "grade": "B"}
    ]
    st.session_state.dup_map = {}

# 6. 뉴스 게시판 렌더링 (NameError 해결 및 일자 구분선)
current_date_str = ""
for item in st.session_state.db:
    if item['date'] != current_date_str:
        current_date_str = item['date']
        st.markdown(f'<div class="date-divider"><span class="date-label">{current_date_str} (수집일 기준)</span></div>', unsafe_allow_html=True)
    
    st.markdown(f"""
        <div class="news-item">
            <div class="news-top">
                <span class="news-stock">[{item['stock']}]</span> {item['grade']} | {item['date']} {item['time']}
            </div>
            <div class="headline">{"🚨 " if item['grade'] in ['S', 'S+'] else ""}{item['title']}</div>
        </div>
    """, unsafe_allow_html=True)

# 7. 통합 테스트 시나리오 주입
with st.expander("📥 실시간 데이터 주입 및 푸시 테스트", expanded=True):
    col1, col2 = st.columns([1, 3])
    with col1: target_stock = st.selectbox("종목 선택", [s.strip() for s in stocks_input.split(",")])
    with col2: news_title = st.text_input("테스트 뉴스 제목 입력")
    
    if st.button("D1.30002 로직 가동 및 PUSH"):
        grade, reason = analyze_intelligence(news_title, datetime.now())
        # 중복 체크 5회 제한 로직
        hash_key = hashlib.md5(news_title.encode()).hexdigest()
        st.session_state.dup_map[hash_key] = st.session_state.dup_map.get(hash_key, 0) + 1
        
        if st.session_state.dup_map[hash_key] > 5:
            st.warning("⚠️ 5회 이상 중복 포착으로 리스트 제외")
        else:
            # 텔레그램 푸시
            if grade in ["S", "S+", "A"]:
                msg = f"[{target_stock}] {datetime.now().strftime('%m. %d %H:%M')}\n🔴 **{news_title}**\n({grade}: {reason})"
                res = requests.post(f"https://api.telegram.org/bot{INTERNAL_TOKEN}/sendMessage", data={"chat_id": INTERNAL_CID, "text": msg, "parse_mode": "Markdown"})
                if res.status_code == 200: st.success("✅ 텔레그램 푸시 성공")
                else: st.error(f"❌ 푸시 실패: {res.text}")
