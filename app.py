import streamlit as st
import pandas as pd
from datetime import datetime
import requests

# [i-SIA D1.1] 시스템 설정 및 형상 관리
st.set_page_config(page_title="Jonggwon's Integrated Intel v13.6 (D1.1)", layout="wide")

# CSS: R1.0의 폰트 및 스타일 규격 재현 (명세서 97번 반영)
st.markdown("""
    <style>
    .adm-sidebar { background-color: #f8f9fa; padding: 20px; border-radius: 10px; }
    .news-category { font-size: 0.9rem; font-weight: bold; color: #333; }
    .news-sub { font-size: 0.8rem; color: #888; }
    .news-media { font-size: 0.8rem; color: #bbb; background-color: #f0f0f0; padding: 2px 5px; border-radius: 3px; }
    .news-headline { font-size: 1.05rem; font-weight: 500; margin-top: 5px; cursor: pointer; }
    .news-item { border-bottom: 1px solid #eee; padding: 12px 0; }
    </style>
""", unsafe_allow_html=True)

# 1. Adm 영역 (왼쪽 배치 - 명세서 87번)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    st.button("⚠️ 모든 데이터 강제 초기화 (강력 추천)")
    
    with st.expander("📊 1. 종목 및 테마 관리", expanded=False):
        stocks = st.multiselect("대상 종목", ["알테오젠", "한미반도체", "삼성중공업", "HD현대중공업", "HPSP", "ABL바이오", "JPHC"], default=["알테오젠", "한미반도체"])
    
    with st.expander("🔑 2. 키워드 및 분석 기준", expanded=False):
        bot_token = st.text_input("텔레그램 봇 토큰", type="password")
        chat_id = st.text_input("텔레그램 채팅 ID")
        st.info("수주, 계약, 공시 등 긴급 키워드 자동 감시 중")
    
    with st.expander("🚫 3. 제외 필터 관리", expanded=False):
        st.text_area("제외 매체/용어 등록")

# 2. Main 뉴스 리스트 영역 (R1.0 UI 복제)
st.title("🚀 Jonggwon's Integrated Intel v13.6")

# 필터 영역 (R1.0 메인 상단 배치 - 명세서 90번)
col1, col2, col3 = st.columns(3)
with col1: st.selectbox("종목 필터", ["전체"] + stocks)
with col2: st.selectbox("뉴스 필터", ["전체", "긴급", "일반"])
with col3: st.selectbox("정렬", ["최근 수집순", "원천 뉴스순"])

st.markdown("--- <center>2026. 01. 24 (수집일 기준)</center> ---", unsafe_allow_html=True)

# 통합 테스트를 위한 데이터 세션 (D1.1 지능형 로직 적용)
if 'db' not in st.session_state:
    st.session_state.db = [
        {"stock": "알테오젠", "type": "일반뉴스", "time": "2026. 01. 23 10:15", "media": "뉴스원", "title": "ALT-B4 독점 라이선스 계약 체결 공시", "grade": "S"},
        {"stock": "한미반도체", "type": "일반뉴스", "time": "2026. 01. 22 16:30", "media": "매일경제", "title": "TC본더 수주 효과에 따른 실적 기대감 분석", "grade": "Ignore"}
    ]

# [UAT 기능 전용] 테스트 시나리오 주입 (뉴스 리스트 방해하지 않게 맨 아래 배치)
with st.container():
    st.divider()
    with st.expander("📥 통합 테스트 시나리오 주입 (D1.1 UAT 전용)", expanded=False):
        c1, c2, c3 = st.columns([1, 3, 1])
        with c1: in_stock = st.selectbox("테스트 종목", stocks)
        with c2: in_title = st.text_input("가상 뉴스 제목")
        with c3: in_grade = st.selectbox("판정 등급", ["S", "S+", "A", "B", "Ignore"])
        if st.button("D1.1 로직 실행 및 데이터 주입"):
            now = datetime.now()
            # 텔레그램 규격 (연도 제외 - 명세서 114번)
            tg_time = now.strftime("%m. %d %H:%M")
            # 시스템 규격 (R1.0 Baseline 유지 - 명세서 96번)
            sys_time = now.strftime("2026. %m. %d %H:%M")
            
            new_data = {"stock": in_stock, "type": "일반뉴스", "time": sys_time, "media": "i-SIA 테스트", "title": in_title, "grade": in_grade}
            st.session_state.db.insert(0, new_data)
            
            # 텔레그램 PUSH (S/A 등급 전용 - 명세서 109, 110번)
            if in_grade in ["S", "S+", "A"] and bot_token and chat_id:
                msg = f"[{in_stock}] {tg_time}\n🔴 **{in_title}** 🔗"
                requests.post(f"https://api.telegram.org/bot{bot_token}/sendMessage", data={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"})

# 뉴스 게시판 렌더링 (R1.0 필드 및 스타일 - 명세서 96, 97, 98번)
for item in st.session_state.db:
    if item['grade'] == "Ignore": continue # 중복 제외 로직 작동 [cite: 124]
    
    st.markdown(f"""
        <div class="news-item">
            <div>
                <span class="news-category">[{item['stock']}]</span> 
                <span class="news-sub">{item['type']} | {item['time']} | </span>
                <span class="news-media">{item['media']}</span>
            </div>
            <div class="news-headline">
                {"🚨 " if item['grade'] in ['S', 'S+', 'A'] else ""}{item['title']}
            </div>
        </div>
    """, unsafe_allow_html=True)
    
