import streamlit as st
import pandas as pd
from datetime import datetime
import requests

# [i-SIA D1.1] 시스템 설정 - DEV 환경임을 명시
st.set_page_config(page_title="i-SIA DEV Console (D1.1)", layout="wide")

# CSS: R1.0 Baseline 디자인 규격 복제
st.markdown("""
    <style>
    .dev-header { background-color: #ff4b4b; color: white; padding: 5px; text-align: center; font-size: 0.8rem; }
    .news-category { font-size: 0.9rem; font-weight: bold; color: #333; }
    .news-sub { font-size: 0.8rem; color: #888; }
    .news-item { border-bottom: 1px solid #eee; padding: 12px 0; }
    .headline { font-size: 1.05rem; font-weight: 500; }
    </style>
""", unsafe_allow_html=True)

# 1. 상단 DEV 환경 표시 (Landscape 원칙 준수)
st.markdown('<div class="dev-header">▲ DEVELOPMENT ENVIRONMENT (D1.1) - UAT ONLY ▲</div>', unsafe_allow_html=True)

# 2. Adm 영역 (왼쪽 - R1.0 레이아웃 유지)
with st.sidebar:
    st.markdown("### ⚙️ Adm (D1.1 Dev)")
    st.info("R1.0 Baseline 기반 개발 환경")
    
    # 텔레그램 연동 (D1.1 테스트용 봇 연결)
    st.subheader("📲 Telegram Dev Push")
    bot_token = st.text_input("Bot Token", type="password")
    chat_id = st.text_input("Chat ID")
    
    st.divider()
    stocks = st.multiselect("감시 종목", ["알테오젠", "한미반도체", "HPSP", "ABL바이오", "JPHC"], default=["알테오젠", "한미반도체"])

# 3. 데이터 핸들링 및 통합 테스트 영역 (D1.1 신규 로직)
if 'db' not in st.session_state:
    st.session_state.db = []

with st.container():
    st.subheader("📥 D1.1 지능형 로직 UAT 테스트")
    c1, c2, c3 = st.columns([1, 3, 1])
    with c1: in_stock = st.selectbox("종목", stocks)
    with c2: in_title = st.text_input("테스트 뉴스 제목 입력")
    with c3: in_grade = st.selectbox("판정 등급", ["S", "S+", "A", "B", "Ignore"])
    
    if st.button("D1.1 시스템 주입 및 푸시 테스트"):
        now = datetime.now()
        # 텔레그램 규격: 연도 제외, mm.dd hh:mm
        tg_time = now.strftime("%m. %d %H:%M")
        # 시스템 규격: R1.0 Baseline 유지 (연도 포함)
        sys_time = now.strftime("2026. %m. %d %H:%M")
        
        new_entry = {"stock": in_stock, "time": sys_time, "title": in_title, "grade": in_grade}
        st.session_state.db.insert(0, new_entry)
        
        # D1.1 텔레그램 푸시 (S/A 등급 전용)
        if in_grade in ["S", "S+", "A"] and bot_token and chat_id:
            msg = f"[{in_stock}] {tg_time}\n🔴 **{in_title}** 🔗"
            requests.post(f"https://api.telegram.org/bot{bot_token}/sendMessage", data={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"})

st.divider()

# 4. 뉴스 게시판 (R1.0 Baseline 스타일 완벽 재현)
st.subheader("📑 i-SIA News Feed (R1.0 Style)")
for item in st.session_state.db:
    if item['grade'] == "Ignore": continue # D1.1 중복 필터링 작동
    
    st.markdown(f"""
        <div class="news-item">
            <span class="news-category">[{item['stock']}]</span> 
            <span class="news-sub">일반뉴스 | {item['time']}</span>
            <div class="headline">{"🚨 " if item['grade'] in ['S', 'S+', 'A'] else ""}{item['title']}</div>
        </div>
    """, unsafe_allow_html=True)
