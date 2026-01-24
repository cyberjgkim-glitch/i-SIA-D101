import streamlit as st
import pandas as pd
from datetime import datetime
import requests

# [D1.1003] 시스템 설정 - Landscape DEV 환경
st.set_page_config(page_title="i-SIA DEV Console (D1.1003)", layout="wide")

# CSS: 명세서 R1.0 UI 규격 강제 적용 [cite: 94, 97]
st.markdown("""
    <style>
    .news-item { padding: 0.25rem 0; margin-bottom: 0.25rem; border: none; } /* 0.5줄 간격  */
    .news-top { font-size: 0.85rem; color: #888; } /* 옅은 회색 [cite: 97] */
    .news-stock { font-weight: bold; color: #333; font-size: 0.95rem; }
    .news-media { color: #bbb; font-size: 0.8rem; } /* 아주 옅은 회색 [cite: 97] */
    .headline { font-size: 1.05rem; font-weight: 500; margin-top: 2px; }
    .date-divider { border-top: 1px solid #eee; margin: 15px 0; text-align: center; } /* 옅은 회색 줄  */
    .date-label { background: white; padding: 0 10px; position: relative; top: -12px; font-size: 0.8rem; color: #aaa; }
    </style>
""", unsafe_allow_html=True)

# 1. ADM 영역 복원 (화면 왼쪽) 
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    
    # 1) 종목/테마 관리 [cite: 84]
    with st.expander("📊 1. 종목 및 테마 관리", expanded=True):
        st.session_state.stocks = st.text_area("종목명 입력 (쉼표 구분)", 
                                             value="한미반도체, HPSP, 알테오젠, ABL바이오, 삼천당제약, 조선")
        if st.button("종목 저장"): st.success("종목 리스트 업데이트 완료")
        
    # 2) 키워드/분석 기준 [cite: 85]
    with st.expander("🔑 2. 키워드 및 분석 기준", expanded=False):
        bot_token = st.text_input("텔레그램 봇 토큰", type="password")
        chat_id = st.text_input("텔레그램 채팅 ID")
        st.session_state.keywords = st.text_area("감시 키워드", value="공시, 수주, 계약, 임상, 특허")
        
    # 3) 제외 필터 관리 [cite: 86]
    with st.expander("🚫 3. 제외 필터 관리", expanded=False):
        st.text_area("제외 매체/용어 등록")

# 2. 메인 화면 (R1.0 UI 복제) [cite: 79]
st.title("🚀 Jonggwon's Integrated Intel v13.6")

# [UAT 전용] 데이터 주입 섹션
with st.expander("📥 통합 테스트 시나리오 주입 (D1.1003)", expanded=True):
    c1, c2, c3 = st.columns([1, 3, 1])
    with c1: in_stock = st.selectbox("종목", st.session_state.stocks.split(","))
    with c2: in_title = st.text_input("뉴스 제목 입력")
    with c3: in_grade = st.selectbox("판정 등급", ["S", "S+", "A", "B", "Ignore"])
    
    if st.button("D1.1003 로직 실행"):
        now = datetime.now()
        # 중복 체크 로직 (Ignore) 
        dup_count = sum(1 for item in st.session_state.get('db', []) if item['title'] == in_title)
        final_grade = "Ignore" if dup_count >= 5 else in_grade
        
        new_entry = {
            "date": now.strftime("%Y. %m. %d"),
            "stock": in_stock.strip(),
            "cat": "긴급속보" if final_grade in ["S", "A"] else "일반뉴스",
            "time": now.strftime("%H:%M"),
            "media": "UAT Test",
            "title": in_title,
            "grade": final_grade
        }
        if 'db' not in st.session_state: st.session_state.db = []
        st.session_state.db.insert(0, new_entry)
        
        # 텔레그램 PUSH (S/A 등급 및 Ignore 아닐 때) 
        if final_grade in ["S", "S+", "A"] and bot_token and chat_id:
            tg_time = now.strftime("%m. %d %H:%M") # 연도 제외 
            msg = f"[{new_entry['stock']}] {tg_time}\n🔴 **{in_title}** 🔗"
            requests.post(f"https://api.telegram.org/bot{bot_token}/sendMessage", 
                          data={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"})

# 3. 뉴스 게시판 렌더링 [cite: 91-98]
current_date = ""
for item in st.session_state.get('db', []):
    if item['grade'] == "Ignore": continue # 중복 필터링 적용 
    
    if item['date'] != current_date:
        current_date = item['date']
        st.markdown(f'<div class="date-divider"><span class="date-label">{current_date} (수집일 기준)</span></div>', unsafe_allow_html=True)
    
    st.markdown(f"""
        <div class="news-item">
            <div class="news-top">
                <span class="news-stock">[{item['stock']}]</span> {item['cat']} | 
                {item['date']} {item['time']} <span class="news-media">{item['media']}</span>
            </div>
            <div class="headline">{"🚨 " if item['grade'] in ['S', 'A'] else ""}{item['title']}</div>
        </div>
    """, unsafe_allow_html=True)
    
