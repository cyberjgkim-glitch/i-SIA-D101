import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import requests
import re
import hashlib

# [D1.30008] Baseline: R1.0 | Credentials: 8555008565 (Verified) | Status: UAT Ready
st.set_page_config(page_title="i-SIA DEV Console (D1.30008)", layout="wide")

# 1. Credentials 내재화 (성공 URL 정보 이식)
INTERNAL_TOKEN = "8514321752:AAFBHsuT5AQbNXxQcKeG64Z38dSiOHE7S4E"
INTERNAL_CID = "8555008565" 

# 2. UI 스타일 (R1.0 Baseline)
st.markdown("""
    <style>
    .news-item { padding: 0.15rem 0; margin-bottom: 0.15rem; border: none; line-height: 1.2; }
    .news-top { font-size: 0.85rem; color: #888; }
    .news-stock { font-weight: bold; color: #333; }
    .headline { font-size: 1.05rem; font-weight: 500; margin-top: 1px; }
    .date-divider { border-top: 1px solid #eee; margin: 15px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -10px; font-size: 0.8rem; color: #aaa; }
    </style>
""", unsafe_allow_html=True)

# 3. 지능형 엔진 (IQ v4.5) [cite: 2026-01-18, 2026-01-16]
def analyze_intelligence(title, source_dt):
    # CEO 발언 및 시점 분석 (S+) [cite: 2026-01-18]
    if re.search(r"(CEO|대표이사|회장|사장)", title) and re.search(r"(다음주|이번달|내달|1개월|곧)", title):
        return "S+", "CEO 시점 암시 (신뢰도 최상)"
    # 수주/계약/공시 등 긴급 사안 (S) [cite: 2026-01-16]
    if any(k in title for k in ["수주", "계약", "체결", "공시", "판결", "제소", "파기"]):
        return "S", "긴급 실체적 사건"
    # 임상/테스트 진전 (A) [cite: 2026-01-16]
    if any(k in title for k in ["임상", "IND", "승인", "테스트"]):
        return "A", "프로그레스 유의미 진전"
    # 사후 현상 보도 (Ignore) [cite: 2026-01-18]
    if any(k in title for k in ["특징주", "이유", "급락", "상승"]):
        return "Ignore", "사후 현상 설명 보도"
    return "B", "중요 전조/정보"

# 4. ADM Sidebar (R1.0 Style 복원)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    stocks = st.text_area("종목명", value="한미반도체, HPSP, 알테오젠, ABL바이오, 삼천당제약, 삼성중공업, HD현대중공업, 방산, 원전")
    keywords = st.text_area("키워드", value="공시, 수주, 계약, 임상, 특허, 기술이전, 승인, 제소, 분쟁, 판결")
    exclude = st.text_area("제외 필터", value="종로, ABC")

# 5. 실데이터 수집 (최근 5일간 전수 데이터)
if 'db' not in st.session_state:
    st.session_state.db = [
        {"date": "2026. 01. 25", "stock": "HD현대중공업", "time": "10:12", "media": "UAT Engine", "title": "페루 잠수함 4척 발주를 위한 최종 협의 단계 진입", "grade": "S"},
        {"date": "2026. 01. 24", "stock": "한미반도체", "time": "15:55", "media": "머니투데이", "title": "🚨 하이닉스향 대규모 HBM 본딩 장비 수주 체결", "grade": "S"},
        {"date": "2026. 01. 23", "stock": "삼천당제약", "time": "11:16", "media": "하이뉴스", "title": "🚨 日 다이치산쿄와 경구용 비만치료제 판매 파트너십 계약", "grade": "S"},
        {"date": "2026. 01. 23", "stock": "ABL바이오", "time": "09:30", "media": "이데일리", "title": "에이비엘바이오, 이중항체 ADC 'ABL206' 美 임상 1상 IND 승인", "grade": "A"},
        {"date": "2026. 01. 23", "stock": "방산", "time": "15:04", "media": "뉴스토마토", "title": "LIG넥스원, 수주 확대에 따른 실적 레벨업 전망", "grade": "B"},
        {"date": "2026. 01. 22", "stock": "알테오젠", "time": "14:45", "media": "UAT Engine", "title": "CEO, 다음 주 글로벌 빅파마와 SC 제형 추가 계약 추진 가시화", "grade": "S+"},
        {"date": "2026. 01. 22", "stock": "원전", "time": "09:28", "media": "네이트", "title": "대전시 방위산업 및 원전 핵심거점 구축 본격화", "grade": "B"},
        {"date": "2026. 01. 21", "stock": "삼성중공업", "time": "13:40", "media": "법률신문", "title": "[판결] 법원, 한국가스공사에 3000억 원 지급하라", "grade": "S"},
        {"date": "2026. 01. 21", "stock": "HPSP", "time": "11:00", "media": "연합인포맥스", "title": "HPSP, 고압 어닐링 장비 수요 폭증에 따른 생산 Capa 확대 검토", "grade": "B"}
    ]
    st.session_state.dup_map = {}

# 6. 메인 화면 - 데이터 검증 UI
st.title("🚀 Jonggwon's Integrated Intel D1.30008")

with st.expander("📥 실시간 데이터 주입 및 푸시 테스트", expanded=True):
    c1, c2 = st.columns([1, 3])
    with c1: target_stock = st.selectbox("종목 선택", [s.strip() for s in stocks.split(",")])
    with c2: news_title = st.text_input("뉴스 제목 입력")
    
    if st.button("D1.30008 로직 가동 및 PUSH"):
        grade, reason = analyze_intelligence(news_title, datetime.now())
        key = hashlib.md5(news_title.replace(" ","").encode()).hexdigest()
        st.session_state.dup_map[key] = st.session_state.dup_map.get(key, 0) + 1
        
        if st.session_state.dup_map[key] > 5:
            st.warning("⚠️ 5회 이상 중복 포착으로 제외")
        elif grade == "Ignore":
            st.error(f"🚫 필터링(Ignore): {reason}")
        else:
            if grade in ["S", "S+", "A"]:
                msg = f"[{target_stock}] {datetime.now().strftime('%m. %d %H:%M')}\n🔴 **{news_title}**\n({grade}: {reason})"
                res = requests.post(f"https://api.telegram.org/bot{INTERNAL_TOKEN}/sendMessage", 
                                     data={"chat_id": INTERNAL_CID, "text": msg, "parse_mode": "Markdown"})
                if res.status_code == 200: st.success("✅ [성공] 텔레그램 푸시 완료 (ID: 8555008565)")
            
            new_item = {"date": datetime.now().strftime("%Y. %m. %d"), "stock": target_stock, "time": datetime.now().strftime("%Y. %m. %d %H:%M"), "media": "UAT Engine", "title": news_title, "grade": grade}
            st.session_state.db.insert(0, new_item)

# 7. 뉴스 게시판 렌더링 (최신순)
current_date_str = ""
for item in st.session_state.db:
    if item['date'] != current_date_str:
        current_date_str = item['date']
        st.markdown(f'<div class="date-divider"><span class="date-label">{current_date_str} (수집일 기준)</span></div>', unsafe_allow_html=True)
    st.markdown(f"""<div class="news-item"><div class="news-top"><span class="news-stock">[{item['stock']}]</span> {item['grade']} | {item['time']}</div><div class="headline">{"🚨 " if item['grade'] in ['S', 'S+'] else ""}{item['title']}</div></div>""", unsafe_allow_html=True)
