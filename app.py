import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import requests
import re
import hashlib

# [D1.30001] Baseline: R1.0 | Intelligence: v1.5 | Credentials: Internalized
st.set_page_config(page_title="i-SIA DEV Console (D1.30001)", layout="wide")

# 1. Credentials 내재화 (R1.0 기반 개발용 정보 고정)
INTERNAL_TOKEN = "8514321752:AAFBHsuT5AQbNXxQcKeG64Z38dSiOHE7S4E"
INTERNAL_CID = "-1002361186782"

# 2. UI 스타일 정의 (R1.0 Baseline: 0.5줄 간격 및 일자 구분선)
st.markdown("""
    <style>
    .news-item { padding: 0.15rem 0; margin-bottom: 0.15rem; border: none; }
    .news-top { font-size: 0.85rem; color: #888; }
    .news-stock { font-weight: bold; color: #333; }
    .news-media { color: #bbb; font-size: 0.8rem; background: #f9f9f9; padding: 0 4px; }
    .headline { font-size: 1.05rem; font-weight: 500; margin-top: 1px; }
    .date-divider { border-top: 1px solid #eee; margin: 15px 0; text-align: center; }
    .date-label { background: white; padding: 0 10px; position: relative; top: -10px; font-size: 0.8rem; color: #aaa; }
    .grade-badge { font-size: 0.75rem; padding: 1px 4px; border-radius: 3px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# 3. 지능형 판정 및 필터링 엔진
def get_content_hash(text):
    return hashlib.md5(text.replace(" ", "").encode()).hexdigest()

def analyze_intelligence(title, source_dt):
    # (A) 24시간 freshness 필터 (24시간 이전 뉴스 무시)
    if datetime.now() - source_dt > timedelta(hours=24):
        return "Ignore", "24시간 경과 노후 뉴스"

    # (B) 지능형 문맥 분석 (S+ 등급: CEO + 구체적 시점)
    ceo_context = r"(CEO|대표이사|회장|사장|경영진)"
    time_context = r"(다음주|이번달|내달|1개월|2주|곧|조만간)"
    if re.search(ceo_context, title) and re.search(time_context, title):
        return "S+", "CEO 시점 암시 (최상위 신뢰)"

    # (C) 민감도 등급 분류 (S, A, B, C)
    if any(k in title for k in ["수주", "계약", "체결", "공시", "제소", "발주", "해지"]):
        return "S", "긴급 실체적 사건"
    if any(k in title for k in ["임상", "IND", "승인", "테스트", "진전"]):
        return "A", "프로그레스 유의미 진전"
    if any(k in title for k in ["임박", "추진", "검토", "논의"]):
        return "B", "중요 사안 전조"
    if any(k in title for k in ["특징주", "급락", "상승", "이유"]):
        return "Ignore", "사후 현상 설명 보도"
    
    return "C", "단순 정보 및 추세"

# 4. ADM 영역 (사이드바)
with st.sidebar:
    st.markdown("### ⚙️ Adm Management (v13.6)")
    with st.expander("📊 1. 종목 및 테마 관리", expanded=True):
        stocks_input = st.text_area("대상 종목", value="한미반도체, HPSP, 알테오젠, ABL바이오, 삼천당제약, 조선")
    with st.expander("🔑 2. 핵심 감시 키워드 관리", expanded=True):
        st.info(f"Telegram ID: {INTERNAL_CID} (Connected)")
        keywords = st.text_area("감시 키워드", value="수주, 계약, 공시, 특허, 제소, 승인, 발주")
    with st.expander("🚫 3. 제외 필터 관리", expanded=True):
        exclude_input = st.text_area("제외 매체/용어", value="종로, ABC, [특징주]")

# 5. 메인 화면 및 실데이터 주입 (최근 5일간 데이터)
st.title("🚀 Jonggwon's Integrated Intel D1.30001")

if 'db' not in st.session_state:
    # UAT용 최근 5일 데이터 초기화 (1/21 ~ 1/25)
    st.session_state.db = []
    st.session_state.dup_map = {}

# UAT 데이터 주입 섹션
with st.expander("📥 통합 테스트(UAT) 시나리오 주입", expanded=True):
    c1, c2, c3 = st.columns([1, 2, 1])
    with c1: in_stock = st.selectbox("종목", [s.strip() for s in stocks_input.split(",")])
    with c2: in_title = st.text_input("뉴스 제목 입력 (예: CEO 발언 포함)")
    with c3: in_time = st.text_input("원천 일시", value=datetime.now().strftime("%Y-%m-%d %H:%M"))

    if st.button("D1.30001 로직 가동"):
        source_dt = datetime.strptime(in_time, "%Y-%m-%d %H:%M")
        grade, reason = analyze_intelligence(in_title, source_dt)
        content_hash = get_content_hash(in_title)
        
        # 중복 체크 (5건 제한, 단 금액 변동 등 AI가 판단 시 예외)
        dup_key = f"{in_stock}_{content_hash}"
        st.session_state.dup_map[dup_key] = st.session_state.dup_map.get(dup_key, 0) + 1
        
        is_val_change = "억" in in_title or "달러" in in_title # 금액 변동 예시 로직
        
        if st.session_state.dup_map[dup_key] > 5 and not is_val_change:
            st.warning(f"⚠️ 중복 필터링: 5건 초과로 저장 배제 (Count: {st.session_state.dup_map[dup_key]})")
        elif grade == "Ignore":
            st.error(f"🚫 분석 결과 무시(Ignore): {reason}")
        else:
            new_entry = {"date": source_dt.strftime("%Y. %m. %d"), "stock": in_stock, "time": source_dt.strftime("%Y. %m. %d %H:%M"), "media": "UAT Engine", "title": in_title, "grade": grade, "reason": reason}
            st.session_state.db.insert(0, new_entry)
            
            # 텔레그램 PUSH (S/A 등급 및 신규 정보)
            if grade in ["S", "S+", "A"]:
                tg_time = source_dt.strftime("%m. %d %H:%M")
                msg = f"[{in_stock}] {tg_time}\n🔴 **{in_title}**\n({grade}: {reason})"
                res = requests.post(f"https://api.telegram.org/bot{INTERNAL_TOKEN}/sendMessage", data={"chat_id": INTERNAL_CID, "text": msg, "parse_mode": "Markdown"})
                if res.status_code == 200: st.success("✅ 텔레그램 속보 전송 성공")

# 6. 뉴스 게시판 렌더링
curr_date = ""
for item in st.session_state.db:
    if item['date'] != curr_date:
        curr_date = item['date']
        st.markdown(f'<div class="date-divider"><span class="date-label">{curr_date} (수집일 기준)</span></div>', unsafe_allow_html=True)
    
    st.markdown(f"""
        <div class="news-item">
            <div class="news-top">
                <span class="news-stock">[{item['stock']}]</span> 
                <span class="grade-badge">{item['grade']}</span> | {item['time']} <span class="news-media">{item['media']}</span>
            </div>
            <div class="headline">{"🚨 " if item['grade'] in ['S', 'S+'] else ""}{item['title']}</div>
        </div>
    """, unsafe_allow_html=True)
