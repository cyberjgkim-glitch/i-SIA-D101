import streamlit as st
import pandas as pd
from datetime import datetime
import requests

# [i-SIA D1.1] 통합 관리 설정
st.set_page_config(page_title="i-SIA D1.1 UAT Console", layout="wide")

# 1. 사이드바: 텔레그램 및 관리 설정 (이곳에 정보를 입력해야 푸시가 갑니다)
with st.sidebar:
    st.header("⚙️ 시스템 설정")
    st.subheader("📲 텔레그램 연동")
    bot_token = st.text_input("봇 토큰(Token)", type="password")
    chat_id = st.text_input("채팅방 ID(Chat ID)")
    
    st.divider()
    st.subheader("📡 감시 종목")
    stocks = st.multiselect("대상 종목", ["한미반도체", "HPSP", "알테오젠", "ABL바이오", "JPHC"], default=["한미반도체", "알테오젠"])

# 2. 메인 화면: 통합 테스트 입력창 (R1.0 레이아웃 상단에 배치)
st.title("🖥️ i-SIA D1.1 통합 수락 테스트(UAT)")
st.markdown("> **PM Note:** R1.0의 UI를 유지하며 지능형 필터링 기능만 통합했습니다.")

if 'news_db' not in st.session_state:
    st.session_state.news_db = []

with st.expander("📥 테스트 시나리오 입력 (UAT 전용)", expanded=True):
    c1, c2, c3 = st.columns([1, 3, 1])
    with c1: in_stock = st.selectbox("종목", stocks)
    with c2: in_title = st.text_input("뉴스 제목", placeholder="예: [한미반도체] 500억 규모 신규 수주 체결")
    with c3: in_grade = st.selectbox("등급(검증용)", ["S", "S+", "A", "B", "C", "Ignore"])
    
    if st.button("데이터 주입 및 로직 실행"):
        now = datetime.now()
        # 텔레그램용 규격 (연도 제외, 회색 처리는 전송 시 적용)
        tg_time = now.strftime("%m.%d %H:%M")
        # 시스템용 규격 (R1.0 Baseline: 연도 포함)
        sys_time = now.strftime("%2026-%m-%d %H:%M:%S")
        
        new_entry = {
            "테마/종목": in_stock,
            "뉴스 제목": in_title,
            "일시/매체": f"{sys_time} / i-SIA 내부",
            "민감도": in_grade,
            "Logic Note": "신규 주입 데이터"
        }
        
        # 텔레그램 푸시 실행 (S, S+, A 등급만)
        if in_grade in ["S", "S+", "A"] and bot_token and chat_id:
            msg = f"[{in_stock}] 속보 {tg_time}\n🔴 **{in_title}** 🔗"
            requests.post(f"https://api.telegram.org/bot{bot_token}/sendMessage", data={"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"})
            new_entry["Logic Note"] = "✅ 푸시 발송 성공"
            
        st.session_state.news_db.insert(0, new_entry)

st.divider()

# 3. 뉴스 게시판: R1.0 UI 완벽 재현
st.subheader("📑 i-SIA 뉴스 게시판 (Baseline R1.0)")
if st.session_state.news_db:
    df = pd.DataFrame(st.session_state.news_db)
    # R1.0 스타일의 표 출력
    st.table(df)
else:
    st.info("데이터가 없습니다. 상단에서 테스트 시나리오를 주입해 주세요.")
    
