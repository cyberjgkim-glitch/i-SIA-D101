import streamlit as st
import pandas as pd
from datetime import datetime
import requests

# [D1.1005] 형상 관리 및 결함 수정 버전
st.set_page_config(page_title="i-SIA DEV Console (D1.1005)", layout="wide")

# CSS: 명세서 R1.0 UI 규격 (0.5줄 간격 및 가독성 배색)
st.markdown("""
    <style>
    .news-item { padding: 0.15rem 0; margin-bottom: 0.15rem; border: none; }
    .news-top { font-size: 0.85rem; color: #888; }
    .news-stock { font-weight: bold; color: #333; }
    .news-media { color: #bbb; font-size: 0.8rem; background: #f9f9f9; padding: 0 4px; }
    .headline { font-size: 1.05rem; font-weight: 500; margin-top: 1px; }
    .date-divider { border-top: 1px solid #eee; margin: 12px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -10px; font-size: 0.8rem; color: #aaa; }
    </style>
""", unsafe_allow_html=True)

# 1. ADM 영역 (왼쪽 배치 - 명세서 [82-87])
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    
    # 1) 종목/테마 관리 [cite: 84]
    with st.expander("📊 1. 종목 및 테마 관리", expanded=True):
        stocks_input = st.text_area("종목명 입력 (쉼표 구분)", value="한미반도체, HPSP, 알테오젠, ABL바이오, 삼천당제약, 조선")
        
    # 2) 키워드/분석 기준 (수정/삭제 가능하도록 복원) 
    with st.expander("🔑 2. 키워드 및 분석 기준", expanded=True):
        token = st.text_input("텔레그램 봇 토큰", value="8514321752:AAFBHsuT5AQbNXxQcKeG64Z38dSiOH E7S4E", type="password")
        cid = st.text_input("텔레그램 채팅 ID", value="-1002361186782") # 실제 ID로 변경 필요
        keywords_input = st.text_area("감시 키워드 (수정 가능)", value="수주, 계약, 계약해제, 공시, 특허, 소송제기, 제소")
        keywords_list = [k.strip() for k in keywords_input.split(",") if k.strip()]
        
    # 3) 제외 필터 관리 [cite: 86]
    with st.expander("🚫 3. 제외 필터 관리", expanded=True):
        exclude_input = st.text_area("제외 매체/용어", value="종로, ABC")
        exclude_list = [x.strip() for x in exclude_input.split(",") if x.strip()]

# 2. 메인 화면 (Baseline R1.0)
st.title("🚀 Jonggwon's Integrated Intel v13.6")

if 'db' not in st.session_state: st.session_state.db = []
if 'count' not in st.session_state: st.session_state.count = {}

# UAT 시나리오 주입
with st.expander("📥 통합 테스트 시나리오 주입 (D1.1005)", expanded=True):
    c1, c2, c3 = st.columns([1, 3, 1])
    with c1: in_stock = st.selectbox("종목", [s.strip() for s in stocks_input.split(",")])
    with c2: in_title = st.text_input("뉴스 제목 입력 (원천 일시는 현재 시각 자동 매칭)")
    with c3: in_grade = st.selectbox("판정 등급", ["S", "A", "B", "C", "Ignore"])
    
    if st.button("D1.1005 로직 실행"):
        now = datetime.now()
        source_time = now.strftime("%Y. %m. %d %H:%M") # 원천 뉴스 일시 [cite: 28, 96]
        
        # 중복 체크 로직 (5건 이상 Ignore) 
        key = f"{in_stock}_{in_title}"
        st.session_state.count[key] = st.session_state.count.get(key, 0) + 1
        
        # 제외 키워드 체크 [cite: 30, 86]
        is_excluded = any(ex in in_title for ex in exclude_list)
        
        if st.session_state.count[key] > 5 or is_excluded:
            st.error(f"⚠️ 필터링 작동: {'중복 초과' if not is_excluded else '제외 키워드 포함'}")
        else:
            new_data = {"date": now.strftime("%Y. %m. %d"), "stock": in_stock, "time": source_time, "media": "UAT Test", "title": in_title, "grade": in_grade}
            st.session_state.db.insert(0, new_data)
            
            # 텔레그램 PUSH (S/A 등급 전용) 
            if in_grade in ["S", "A"] and token and cid:
                tg_time = now.strftime("%m. %d %H:%M") # 연도 제외 [cite: 114]
                msg = f"[{in_stock}] {tg_time}\n🔴 **{in_title}** 🔗"
                try: requests.post(f"https://api.telegram.org/bot{token}/sendMessage", data={"chat_id": cid, "text": msg, "parse_mode": "Markdown"}, timeout=5)
                except: st.error("텔레그램 전송 실패")

# 3. 뉴스 게시판 렌더링 (0.5줄 간격 및 일자 구분선) [cite: 92, 94]
curr_date = ""
for item in st.session_state.db:
    if item['date'] != curr_date:
        curr_date = item['date']
        st.markdown(f'<div class="date-divider"><span class="date-label">{curr_date} (수집일 기준)</span></div>', unsafe_allow_html=True)
    
    st.markdown(f"""
        <div class="news-item">
            <div class="news-top">
                <span class="news-stock">[{item['stock']}]</span> 일반뉴스 | {item['time']} <span class="news-media">{item['media']}</span>
            </div>
            <div class="headline">{"🚨 " if item['grade'] in ['S', 'A'] else ""}{item['title']}</div>
        </div>
    """, unsafe_allow_html=True)
    
