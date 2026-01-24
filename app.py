import streamlit as st
import pandas as pd
from datetime import datetime
import requests

# [D1.1004] 제외 필터 연동 및 텔레그램 로직 보강
st.set_page_config(page_title="i-SIA DEV Console (D1.1004)", layout="wide")

# CSS: 명세서 R1.0 UI 규격 (0.5줄 간격 및 일자 구분선) [cite: 92, 94]
st.markdown("""
    <style>
    .news-item { padding: 0.1rem 0; margin-bottom: 0.1rem; border: none; line-height: 1.2; }
    .news-top { font-size: 0.85rem; color: #888; }
    .news-stock { font-weight: bold; color: #333; }
    .news-media { color: #bbb; font-size: 0.8rem; background: #f9f9f9; padding: 0 4px; }
    .headline { font-size: 1.05rem; font-weight: 500; margin-top: 1px; }
    .date-divider { border-top: 1px solid #eee; margin: 12px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -10px; font-size: 0.8rem; color: #aaa; }
    </style>
""", unsafe_allow_html=True)

# 1. ADM 영역 (왼쪽) [cite: 87]
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    
    with st.expander("📊 1. 종목 및 테마 관리", expanded=True):
        stocks_input = st.text_area("종목명 입력 (쉼표 구분)", value="한화오션, 알테오젠, 한미반도체, 조선")
        
    with st.expander("🔑 2. 키워드 및 분석 기준", expanded=True):
        bot_token = st.text_input("텔레그램 봇 토큰", type="password")
        chat_id = st.text_input("텔레그램 채팅 ID")
        
    with st.expander("🚫 3. 제외 필터 관리", expanded=True): # 제외 필터 로직 연동 
        exclude_input = st.text_area("제외 매체/용어 등록 (쉼표 구분)", value="종로, ABC")
        exclude_list = [x.strip() for x in exclude_input.split(",") if x.strip()]

# 2. 메인 화면 [cite: 88]
st.title("🚀 Jonggwon's Integrated Intel v13.6")

if 'db' not in st.session_state: st.session_state.db = []

with st.expander("📥 통합 테스트 시나리오 주입 (D1.1004)", expanded=True):
    c1, c2, c3 = st.columns([1, 3, 1])
    with c1: in_stock = st.selectbox("종목", stocks_input.split(","))
    with c2: in_title = st.text_input("뉴스 제목 입력")
    with c3: in_grade = st.selectbox("판정 등급", ["S", "A", "B", "C", "Ignore"])
    
    if st.button("D1.1004 로직 실행"):
        now = datetime.now()
        # 제외 필터 체크 [cite: 30, 86]
        is_excluded = any(ex in in_title for ex in exclude_list)
        
        if is_excluded:
            st.warning(f"⚠️ 제외 키워드 발견으로 저장 배제됨: {exclude_list}")
        else:
            new_entry = {"date": now.strftime("%Y. %m. %d"), "stock": in_stock.strip(), "time": now.strftime("%H:%M"), "media": "UAT Test", "title": in_title, "grade": in_grade}
            st.session_state.db.insert(0, new_entry)
            
            # 텔레그램 PUSH (S/A 등급 전용) [cite: 110]
            if in_grade in ["S", "A"] and bot_token and chat_id:
                tg_time = now.strftime("%m. %d %H:%M")
                msg = f"[{in_stock.strip()}] {tg_time}\n🔴 **{in_title}** 🔗"
                try: requests.post(f"https://api.telegram.org/bot{bot_token}/sendMessage", data={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"}, timeout=5)
                except: st.error("텔레그램 전송 실패. 토큰을 확인하세요.")

# 3. 뉴스 게시판 렌더링 [cite: 91-98]
current_date = ""
for item in st.session_state.db:
    if item['date'] != current_date:
        current_date = item['date']
        st.markdown(f'<div class="date-divider"><span class="date-label">{current_date} (수집일 기준)</span></div>', unsafe_allow_html=True)
    
    st.markdown(f"""
        <div class="news-item">
            <div class="news-top">
                <span class="news-stock">[{item['stock']}]</span> 일반뉴스 | {item['date']} {item['time']} <span class="news-media">{item['media']}</span>
            </div>
            <div class="headline">{"🚨 " if item['grade'] in ['S', 'A'] else ""}{item['title']}</div>
        </div>
    """, unsafe_allow_html=True)
    
