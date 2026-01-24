import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import requests
import re
import hashlib

# [D1.30005] Landscape: DEV | Baseline: R1.0 | QA Verified
st.set_page_config(page_title="i-SIA DEV Console (D1.30005)", layout="wide")

# 1. Credentials 내재화 (사용자 제공 정보 고정)
INTERNAL_TOKEN = "8514321752:AAFBHsuT5AQbNXxQcKeG64Z38dSiOHE7S4E"
INTERNAL_CID = "-1002361186782"

# 2. UI 스타일 정의 (R1.0 Baseline: 0.5줄 간격 및 일자 구분선) [cite: 2026-01-18]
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

# 3. 지능형 엔진 (24H 필터, 중복 체크, 문맥 분석) [cite: 2026-01-18, 2026-01-16]
def analyze_intelligence(title, source_dt):
    # 24시간 유효성 필터 (노후 뉴스 무시)
    if datetime.now() - source_dt > timedelta(hours=24):
        return "Ignore", "24시간 경과 노후 뉴스"

    # CEO 발언 및 시점 분석 (S+ 등급)
    if re.search(r"(CEO|대표이사|회장|사장)", title) and re.search(r"(다음주|이번달|내달|1개월|곧)", title):
        return "S+", "CEO 시점 암시 (최상위 신뢰)"

    # 민감도 레벨 적용
    if any(k in title for k in ["수주", "계약", "공시", "특허", "제소", "체결", "발주"]):
        return "S", "긴급 실체적 사건"
    if any(k in title for k in ["임상", "IND", "승인", "테스트"]):
        return "A", "프로그레스 유의미 진전"
    
    return "C", "단순 정보 및 추세"

# 4. ADM 영역 (사이드바)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    with st.expander("📊 1. 종목 및 테마 관리", expanded=True):
        stocks_input = st.text_area("종목명", value="한미반도체, HPSP, 알테오젠, ABL바이오, 삼천당제약, 조선")
    with st.expander("🔑 2. 핵심 감시 키워드 관리", expanded=True):
        st.info(f"Telegram Connected: {INTERNAL_CID}")
        keywords = st.text_area("감시 키워드", value="수주, 계약, 공시, 특허, 제소, 승인, 발주")
    with st.expander("🚫 3. 제외 필터 관리", expanded=True):
        exclude_input = st.text_area("제외 매체/용어", value="종로, ABC")

# 5. 메인 화면 및 실데이터 로드 (최근 5일간)
st.title("🚀 Jonggwon's Integrated Intel v13.6")

if 'db' not in st.session_state:
    st.session_state.db = [
        {"date": "2026. 01. 24", "stock": "조선", "time": "10:12", "media": "UAT Test", "title": "페루 잠수함 4척 발주를 위한 최종 협의 진행", "grade": "S"},
        {"date": "2026. 01. 23", "stock": "삼천당제약", "time": "11:16", "media": "하이뉴스", "title": "🚨 [속보] 일본 제약사와 경구용 비만치료제 판매 계약 체결", "grade": "S"},
        {"date": "2026. 01. 22", "stock": "알테오젠", "time": "14:45", "media": "UAT Engine", "title": "CEO, 다음 주 글로벌 빅파마와 SC 제형 추가 계약 추진 가시화", "grade": "S+"},
        {"date": "2026. 01. 21", "stock": "한미반도체", "time": "15:30", "media": "머니S", "title": "AI 메모리 대응 싱가포르 현지 법인 설립 완료", "grade": "B"}
    ]
    st.session_state.dup_map = {}

# 6. 통합 테스트(UAT) 시나리오 주입
with st.expander("📥 실시간 데이터 주입 및 품질 검증 (D1.30005)", expanded=True):
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1: in_stock = st.selectbox("종목", [s.strip() for s in stocks_input.split(",")])
    with col2: in_title = st.text_input("뉴스 제목")
    with col3: in_time = st.text_input("원천 일시", value=datetime.now().strftime("%Y-%m-%d %H:%M"))

    if st.button("D1.30005 로직 가동"):
        source_dt = datetime.strptime(in_time, "%Y-%m-%d %H:%M")
        grade, reason = analyze_intelligence(in_title, source_dt)
        hash_key = hashlib.md5(in_title.replace(" ","").encode()).hexdigest()
        
        # 중복 체크 (금액 변동 시 예외) [cite: 2026-01-18]
        dup_count = st.session_state.dup_map.get(hash_key, 0) + 1
        st.session_state.dup_map[hash_key] = dup_count
        is_update = any(u in in_title for u in ["억", "달러", "규모변동"])

        if dup_count > 5 and not is_update:
            st.warning("⚠️ 5회 이상 중복 포착으로 리스트 제외")
        elif grade == "Ignore":
            st.error(f"🚫 필터링(Ignore): {reason}")
        else:
            # 텔레그램 PUSH (S/A 등급 전용)
            if grade in ["S", "S+", "A"]:
                tg_time = source_dt.strftime("%m. %d %H:%M")
                msg = f"[{in_stock}] {tg_time}\n🔴 **{in_title}**\n({grade}: {reason})"
                res = requests.post(f"https://api.telegram.org/bot{INTERNAL_TOKEN}/sendMessage", data={"chat_id": INTERNAL_CID, "text": msg, "parse_mode": "Markdown"})
                if res.status_code == 200: st.success("✅ 텔레그램 푸시 성공")
                else: st.error(f"❌ 푸시 실패: {res.text}")
            
            new_item = {"date": source_dt.strftime("%Y. %m. %d"), "stock": in_stock, "time": source_dt.strftime("%Y. %m. %d %H:%M"), "media": "UAT Engine", "title": in_title, "grade": grade}
            st.session_state.db.insert(0, new_item)

# 7. 뉴스 게시판 렌더링 (NameError 방지 로직 적용)
current_date_str = ""
for item in st.session_state.db:
    if item['date'] != current_date_str:
        current_date_str = item['date']
        st.markdown(f'<div class="date-divider"><span class="date-label">{current_date_str} (수집일 기준)</span></div>', unsafe_allow_html=True)
    st.markdown(f"""<div class="news-item"><div class="news-top"><span class="news-stock">[{item['stock']}]</span> {item['grade']} | {item['time']}</div><div class="headline">{"🚨 " if item['grade'] in ['S', 'S+'] else ""}{item['title']}</div></div>""", unsafe_allow_html=True)
