import streamlit as st
import pandas as pd
from datetime import datetime
import requests

# [i-SIA D1.1002] DEV 환경 설정 - Landscape 원칙 준수
st.set_page_config(page_title="i-SIA DEV Console (D1.1002)", layout="wide")

# CSS: R1.0 Baseline 디자인 규격 복제
st.markdown("""
    <style>
    .dev-banner { background-color: #ff4b4b; color: white; padding: 5px; text-align: center; font-size: 0.8rem; font-weight: bold; }
    .news-category { font-size: 0.9rem; font-weight: bold; color: #333; }
    .news-sub { font-size: 0.8rem; color: #888; } 
    .news-media { font-size: 0.8rem; color: #bbb; background-color: #f0f0f0; padding: 2px 5px; border-radius: 3px; }
    .news-item { border-bottom: 1px solid #eee; padding: 10px 0; margin-bottom: 0.5rem; } /* 0.5줄 간격 */
    .headline { font-size: 1.05rem; font-weight: 500; margin-top: 4px; cursor: pointer; }
    .date-line { border-top: 1px solid #ddd; margin: 20px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -12px; font-size: 0.8rem; color: #666; }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="dev-banner">▲ DEVELOPMENT ENVIRONMENT (D1.1002) - UAT ONLY ▲</div>', unsafe_allow_html=True)

# 1. Adm 영역 (화면 왼쪽 배치)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    st.button("⚠️ 모든 데이터 강제 초기화")
    
    # R1.0 ADM 기능 복원
    with st.expander("📊 1. 종목 및 테마 관리", expanded=True):
        selected_stocks = st.multiselect("대상 종목", ["알테오젠", "한미반도체", "삼천당제약", "ABL바이오", "조선"], default=["알테오젠", "한미반도체", "삼천당제약"])
    
    with st.expander("🔑 2. 키워드 및 분석 기준", expanded=False):
        bot_token = st.text_input("텔레그램 봇 토큰", type="password")
        chat_id = st.text_input("텔레그램 채팅 ID")
        st.info("수주, 계약, 공시 등 긴급 키워드 감시 중")
    
    with st.expander("🚫 3. 제외 필터 관리", expanded=False):
        st.text_area("제외 매체/용어 등록")

# 2. 메인 화면 (R1.0 UI 복제 및 필터)
st.title("🚀 Jonggwon's Integrated Intel v13.6")

col1, col2, col3 = st.columns(3)
with col1: st.selectbox("종목 필터", ["전체"] + selected_stocks)
with col2: st.selectbox("뉴스 필터", ["전체", "긴급", "일반"])
with col3: st.selectbox("정렬", ["최근 수집순", "원천뉴스 일시"])

# 최근 4일간 데이터 (D1.1002 UAT용 실데이터)
if 'db' not in st.session_state:
    st.session_state.db = [
        {"date": "2026. 01. 24", "stock": "조선", "cat": "일반뉴스", "time": "10:00", "media": "에너지신문", "title": "조선 3사 브랜드 평판 분석... 한화오션, HD현대중공업 상위 랭크", "grade": "C"},
        {"date": "2026. 01. 23", "stock": "ABL바이오", "cat": "일반뉴스", "time": "09:30", "media": "이데일리", "title": "에이비엘바이오, 이중항체 ADC 'ABL206' 美 임상 1상 IND 승인", "grade": "A"},
        {"date": "2026. 01. 23", "stock": "삼천당제약", "cat": "긴급속보", "time": "11:16", "media": "하이뉴스", "title": "🚨 [속보] 삼천당제약, 일본서 경구용 GLP-1 판매 계약 체결", "grade": "S"},
        {"date": "2026. 01. 22", "stock": "한미반도체", "cat": "일반뉴스", "time": "15:30", "media": "머니S", "title": "한미반도체, AI 메모리 대응 싱가포르 현지 법인 설립 결정", "grade": "B"},
        {"date": "2026. 01. 21", "stock": "알테오젠", "cat": "긴급속보", "time": "15:30", "media": "머니투데이", "title": "🚨 [공시] 알테오젠, GSK 자회사 테사로와 4,200억 규모 SC 계약 체결", "grade": "S"},
        {"date": "2026. 01. 21", "stock": "알테오젠", "cat": "일반뉴스", "time": "18:59", "media": "하나증권", "title": "알테오젠, 기술수출 규모 시장 기대치 미달에 따른 급락", "grade": "Ignore"},
    ]

# [UAT 전용] 데이터 주입 섹션
with st.expander("📥 통합 테스트 시나리오 주입", expanded=False):
    c1, c2, c3 = st.columns([1, 3, 1])
    with c1: in_stock = st.selectbox("테스트 종목", selected_stocks)
    with c2: in_title = st.text_input("뉴스 제목")
    with c3: in_grade = st.selectbox("등급", ["S", "S+", "A", "B", "Ignore"])
    if st.button("D1.1002 로직 실행"):
        now = datetime.now()
        sys_time = now.strftime("2026. %m. %d %H:%M")
        new_data = {"date": now.strftime("%Y. %m. %d"), "stock": in_stock, "cat": "긴급속보" if in_grade in ["S", "A"] else "일반뉴스", "time": now.strftime("%H:%M"), "media": "UAT Test", "title": in_title, "grade": in_grade}
        st.session_state.db.insert(0, new_data)
        if in_grade in ["S", "S+", "A"] and bot_token and chat_id:
            tg_time = now.strftime("%m. %d %H:%M")
            msg = f"[{in_stock}] {tg_time}\n🔴 **{in_title}** 🔗"
            requests.post(f"https://api.telegram.org/bot{bot_token}/sendMessage", data={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"})

# 뉴스 게시판 렌더링
current_date_str = ""
for item in st.session_state.db:
    if item['date'] != current_date_str:
        current_date_str = item['date']
        st.markdown(f'<div class="date-line"><span class="date-label">{current_date_str} (수집일 기준)</span></div>', unsafe_allow_html=True)
    
    st.markdown(f"""
        <div class="news-item">
            <div>
                <span class="news-category">[{item['stock']}]</span> 
                <span class="news-sub">{item['cat']} | {item['date']} {item['time']} </span>
                <span class="news-media">{item['media']}</span>
            </div>
            <div class="headline">{item['title']}</div>
        </div>
    """, unsafe_allow_html=True)
    
