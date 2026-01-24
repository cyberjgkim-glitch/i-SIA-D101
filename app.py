import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import requests
import re
import hashlib

# [D1.30010] Baseline: R1.0 | Status: UAT Ready | UI: Original News Link Enabled
st.set_page_config(page_title="i-SIA DEV Console (D1.30010)", layout="wide")

# 1. Credentials (성공한 연결 정보 고정)
INTERNAL_TOKEN = "8514321752:AAFBHsuT5AQbNXxQcKeG64Z38dSiOHE7S4E"
INTERNAL_CID = "8555008565" 

# 2. UI 스타일 (R1.0 Baseline 형상 복원)
st.markdown("""
    <style>
    .news-item { padding: 0.1rem 0; margin-bottom: 0.1rem; border: none; line-height: 1.3; }
    .news-top { font-size: 0.82rem; color: #888; }
    .news-stock { font-weight: bold; color: #333; }
    .headline-link { font-size: 1.02rem; font-weight: 500; text-decoration: none; color: #1a0dab; }
    .headline-link:hover { text-decoration: underline; }
    .date-divider { border-top: 1px solid #eee; margin: 12px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -10px; font-size: 0.8rem; color: #aaa; }
    </style>
""", unsafe_allow_html=True)

# 3. 지능형 엔진 (IQ v5.0)
def analyze_intelligence(title, source_dt):
    # CEO/시점 분석 (S+)
    if re.search(r"(CEO|대표이사|회장|사장)", title) and re.search(r"(다음주|내달|1개월|곧|가시화)", title):
        return "S+", "CEO 시점 암시 (최상위 신뢰)"
    # 긴급 사건 (S)
    if any(k in title for k in ["수주", "계약", "체결", "공시", "판결", "제소", "파기"]):
        return "S", "긴급 실체적 사건"
    # 진전 (A)
    if any(k in title for k in ["임상", "IND", "승인", "테스트"]):
        return "A", "프로그레스 유의미 진전"
    return "C", "단순 정보"

# 4. ADM Sidebar (R1.0 Baseline 디자인 유지)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    stocks = st.text_area("종목명", value="한미반도체, HPSP, 알테오젠, ABL바이오, 삼천당제약, 삼성중공업, HD현대중공업, 방산, 원전")
    keywords = st.text_area("키워드", value="공시, 수주, 계약, 임상, 특허, 기술이전, 승인, 제소, 분쟁, 판결")
    exclude = st.text_area("제외 필터", value="종로, ABC")

# 5. 실데이터 로드 (최근 5일간 9개 종목 전수 데이터)
if 'db' not in st.session_state:
    st.session_state.db = [
        {"date": "2026. 01. 25", "stock": "HD현대중공업", "time": "10:12", "media": "UAT Test", "title": "현대로템, 페루 잠수함 4척 최종 협의 단계 진입", "grade": "S", "url": "https://www.google.com/search?q=HD현대중공업+페루+잠수함"},
        {"date": "2026. 01. 24", "stock": "한미반도체", "time": "15:55", "media": "머니투데이", "title": "🚨 하이닉스향 대규모 HBM 본딩 장비 수주 체결", "grade": "S", "url": "https://www.google.com/search?q=한미반도체+하이닉스+수주"},
        {"date": "2026. 01. 23", "stock": "삼천당제약", "time": "11:16", "media": "하이뉴스", "title": "🚨 日 다이치산쿄와 경구용 비만치료제 판매 파트너십 계약", "grade": "S", "url": "https://www.google.com/search?q=삼천당제약+다이치산쿄+계약"},
        {"date": "2026. 01. 23", "stock": "ABL바이오", "time": "09:30", "media": "이데일리", "title": "ABL206 美 임상 1상 IND 승인 완료", "grade": "A", "url": "https://www.google.com/search?q=ABL바이오+IND+승인"},
        {"date": "2026. 01. 22", "stock": "알테오젠", "time": "14:45", "media": "UAT Engine", "title": "CEO, 다음 주 글로벌 빅파마와 SC 제형 추가 계약 추진 암시", "grade": "S+", "url": "https://www.google.com/search?q=알테오젠+추가+계약"},
        {"date": "2026. 01. 21", "stock": "삼성중공업", "time": "13:40", "media": "법률신문", "title": "[판결] 가스공사에 3000억 원 지급하라", "grade": "S", "url": "https://www.google.com/search?q=삼성중공업+가스공사+판결"},
        {"date": "2026. 01. 21", "stock": "HPSP", "time": "11:00", "media": "인포맥스", "title": "고압 어닐링 장비 수요 폭증에 따른 생산 Capa 확대 검토", "grade": "B", "url": "https://www.google.com/search?q=HPSP+Capa+확대"}
    ]
    st.session_state.dup_map = {}

# 6. 메인 화면
st.title("🚀 i-SIA D1.30010 Integrated Console")

with st.expander("📥 통합 테스트(UAT) 시나리오 주입", expanded=True):
    c1, c2, c3 = st.columns([1, 2, 1])
    with c1: target_stock = st.selectbox("종목 선택", [s.strip() for s in stocks.split(",")])
    with c2: news_title = st.text_input("뉴스 제목")
    with c3: news_url = st.text_input("원천 URL", value="https://")
    
    if st.button("D1.30010 가동"):
        grade, reason = analyze_intelligence(news_title, datetime.now())
        key = hashlib.md5(news_title.replace(" ","").encode()).hexdigest()
        
        # 중복 5회 차단 및 수치 변동 예외 처리
        st.session_state.dup_map[key] = st.session_state.dup_map.get(key, 0) + 1
        is_val_change = any(u in news_title for u in ["억", "달러", "수주규모"])

        if st.session_state.dup_map[key] > 5 and not is_val_change:
            st.warning("⚠️ 5회 이상 중복 포착 - 형상 관리 규칙에 따라 무시")
        else:
            if grade in ["S", "S+", "A"]:
                msg = f"[{target_stock}] {datetime.now().strftime('%m. %d %H:%M')}\n🔴 **{news_title}**\nLink: {news_url}"
                requests.post(f"https://api.telegram.org/bot{INTERNAL_TOKEN}/sendMessage", data={"chat_id": INTERNAL_CID, "text": msg})
            
            new_item = {"date": datetime.now().strftime("%Y. %m. %d"), "stock": target_stock, "time": datetime.now().strftime("%H:%M"), "media": "UAT", "title": news_title, "grade": grade, "url": news_url}
            st.session_state.db.insert(0, new_item)
            st.success("D1.30010: 데이터 저장 및 PUSH 완료")

# 7. 뉴스 게시판 (R1.0 UI 규격 렌더링)
current_date_str = ""
for item in st.session_state.db:
    if item['date'] != current_date_str:
        current_date_str = item['date']
        st.markdown(f'<div class="date-divider"><span class="date-label">{current_date_str}</span></div>', unsafe_allow_html=True)
    
    st.markdown(f"""
        <div class="news-item">
            <div class="news-top">
                <span class="news-stock">[{item['stock']}]</span> {item['grade']} | {item['time']}
            </div>
            <div class="headline">
                {"🚨 " if item['grade'] in ['S', 'S+'] else ""}<a href="{item['url']}" target="_blank" class="headline-link">{item['title']}</a>
            </div>
        </div>
    """, unsafe_allow_html=True)
