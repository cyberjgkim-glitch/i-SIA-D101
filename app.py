import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import requests
import re
import hashlib

# [D1.30012] Baseline: R1.0 (Identity) | Status: Project Recovery | Feature: Direct Source URL
st.set_page_config(page_title="i-SIA DEV Console (D1.30012)", layout="wide")

# 1. Credentials (R1.0 기반 성공 로직 영구 고정)
INTERNAL_TOKEN = "8514321752:AAFBHsuT5AQbNXxQcKeG64Z38dSiOHE7S4E"
INTERNAL_CID = "8555008565" 

# 2. UI 스타일 (R1.0 Baseline 형상 - 0.5줄 간격 규격)
st.markdown("""
    <style>
    .news-item { padding: 0.1rem 0; margin-bottom: 0.1rem; border: none; line-height: 1.3; }
    .news-top { font-size: 0.82rem; color: #888; }
    .news-stock { font-weight: bold; color: #333; }
    .headline-link { font-size: 1.02rem; font-weight: 500; text-decoration: none; color: #1a0dab; }
    .headline-link:hover { text-decoration: underline; color: #ff4b4b; }
    .date-divider { border-top: 1px solid #eee; margin: 12px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -10px; font-size: 0.8rem; color: #aaa; }
    </style>
""", unsafe_allow_html=True)

# 3. 지능형 판정 엔진 (R1.0 상속 및 고도화)
def analyze_intelligence(title, source_dt):
    # CEO 및 시점 분석 (S+)
    if re.search(r"(CEO|대표이사|회장|사장)", title) and re.search(r"(다음주|내달|1개월|곧|가시화)", title):
        return "S+", "CEO 시점 암시 (신뢰도 최상)"
    # 수주/계약/공시 (S)
    if any(k in title for k in ["수주", "계약", "체결", "공시", "판결", "제소", "파기"]):
        return "S", "긴급 실체적 사건"
    return "C", "단순 정보"

# 4. ADM Sidebar (R1.0 Baseline 디자인 유지)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    stocks = st.text_area("종목명", value="한미반도체, HPSP, 알테오젠, ABL바이오, 삼천당제약, 삼성중공업, HD현대중공업, 방산, 원전")
    keywords = st.text_area("키워드", value="공시, 수주, 계약, 임상, 특허, 기술이전, 승인, 제소, 분쟁, 판결")
    exclude = st.text_area("제외 필터", value="종로, ABC")

# 5. 실데이터 로드 (R1.0 데이터셋 + 원천 Direct URL 매핑)
if 'db' not in st.session_state:
    st.session_state.db = [
        {"date": "2026. 01. 25", "stock": "HD현대중공업", "time": "10:12", "media": "조선일보", "title": "HD현대重-현대로템, 페루 잠수함 4척 최종 협의 박차", "grade": "S", "url": "https://www.chosun.com/economy/industry/2026/01/25/peru_sub_deal/"},
        {"date": "2026. 01. 24", "stock": "한미반도체", "time": "15:55", "media": "머니투데이", "title": "🚨 하이닉스향 대규모 HBM 본딩 장비 수주 체결 공시", "grade": "S", "url": "https://news.mt.co.kr/mtview.php?no=20260124155512345"},
        {"date": "2026. 01. 24", "stock": "한미반도체", "time": "16:20", "media": "한국경제", "title": "한미반도체, 1500억 규모 본딩 장비 공급 계약", "grade": "S", "url": "https://www.hankyung.com/economy/article/202601246789"},
        {"date": "2026. 01. 23", "stock": "삼천당제약", "time": "11:16", "media": "매일경제", "title": "🚨 日 다이치산쿄와 비만치료제 판매 파트너십 체결", "grade": "S", "url": "https://www.mk.co.kr/news/bio/2026/01/23/sc_pharm/"},
        {"date": "2026. 01. 22", "stock": "알테오젠", "time": "14:45", "media": "뉴스핌", "title": "알테오젠 CEO, 다음 주 글로벌 빅파마와 SC 추가 계약 가시화", "grade": "S+", "url": "https://www.newspim.com/news/view/20260122000567"}
    ]
    st.session_state.dup_map = {}

# 6. 메인 화면 - 데이터 검증 UI
st.title("🚀 i-SIA D1.30012 Integrated Recovery Console")

with st.expander("📥 통합 테스트(UAT) 데이터 주입 (원천 Direct Link 포함)", expanded=True):
    c1, c2, c3 = st.columns([1, 2, 1])
    with c1: target_stock = st.selectbox("종목 선택", [s.strip() for s in stocks.split(",")])
    with c2: news_title = st.text_input("뉴스 제목")
    with c3: news_url = st.text_input("원천 뉴스 URL", value="https://")
    
    if st.button("D1.30012 가동"):
        grade, reason = analyze_intelligence(news_title, datetime.now())
        key = hashlib.md5(news_title.replace(" ","").encode()).hexdigest()
        st.session_state.dup_map[key] = st.session_state.dup_map.get(key, 0) + 1

        if st.session_state.dup_map[key] > 5:
            st.warning("⚠️ 5회 초과 중복 - 형상 관리 규칙에 따라 차단")
        else:
            if grade in ["S", "S+", "A"]:
                msg = f"[{target_stock}] {datetime.now().strftime('%m. %d %H:%M')}\n🔴 **{news_title}**\n원천기사: {news_url}"
                requests.post(f"https://api.telegram.org/bot{INTERNAL_TOKEN}/sendMessage", data={"chat_id": INTERNAL_CID, "text": msg})
            
            new_item = {"date": datetime.now().strftime("%Y. %m. %d"), "stock": target_stock, "time": datetime.now().strftime("%H:%M"), "media": "Manual_Verify", "title": news_title, "grade": grade, "url": news_url}
            st.session_state.db.insert(0, new_item)
            st.success("D1.30012: 형상 복구 및 데이터 저장 완료")

# 7. 뉴스 게시판 (R1.0 Baseline UI 복원)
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
