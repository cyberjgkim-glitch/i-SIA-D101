import streamlit as st
from datetime import datetime

# [i-SIA D1.01] 시스템 설정
st.set_page_config(page_title="i-SIA D1.01 UAT Console", layout="wide")

# 사이드바: ADM 관리 영역 (명세서 레이아웃 반영)
with st.sidebar:
    st.header("🛠️ i-SIA ADM 영역")
    st.subheader("감시 종목 및 테마")
    target_stocks = st.multiselect(
        "대상 종목 선택", 
        ["한미반도체", "HPSP", "HK이노엔", "체코 원전", "삼성전자"],
        default=["한미반도체", "HPSP", "HK이노엔"]
    )
    
    st.divider()
    st.subheader("알고리즘 설정 (v1.01)")
    dup_days = st.slider("중복 체크 기간 (일)", 1, 14, 7)
    ignore_count = st.number_input("반복 배제 횟수", value=5)
    ceo_window = st.checkbox("CEO 시점 분석 활성화 (1개월)", value=True)

# 메인 화면: 뉴스 리스트 및 UAT 테스트 영역
st.title("🖥️ i-SIA D1.01 UAT 대시보드")
st.info("이 화면은 D1.01 개발 버전입니다. 직접 뉴스를 입력하여 판정 로직을 테스트하세요.")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📥 테스트 뉴스 주입 (Input)")
    test_title = st.text_input("뉴스 제목 입력", placeholder="예: [한미반도체] 200억 규모 신규 계약 체결")
    test_content = st.text_area("뉴스 본문 분석 데이터", placeholder="CEO가 '다음 달'에 성과가 나온다고 언급함...")
    input_btn = st.button("지능형 판정 실행")

with col2:
    st.subheader("📊 지능형 판정 결과 (Output)")
    if input_btn:
        # 가상 판정 로직 (명세서 기준)
        grade = "B"
        logic_reason = "분석 중..."
        
        if "체결" in test_title or "수주" in test_title:
            grade = "S"
            logic_reason = "구체적 수치 및 실체 사건 포착 (명세서 3.1-1)"
        if "다음 달" in test_content and ceo_window:
            grade = "S+"
            logic_reason = "CEO/당사자의 1개월 이내 구체적 시점 언급 (명세서 3.1-2)"
        
        st.metric("판정 등급", grade)
        st.write(f"**판정 근거:** {logic_reason}")
        
        # 텔레그램 프리뷰 (명세서 UI 규격)
        st.divider()
        st.subheader("📲 텔레그램 PUSH 프리뷰")
        now = datetime.now()
        timestamp = now.strftime("%m.%d %H:%M")
        st.markdown(f"**[종목명] 공시** <span style='color:gray; font-size:small;'>{timestamp}</span>", unsafe_allow_html=True)
        st.markdown(f"🔴 **{test_title} 🔗**")

st.divider()
st.subheader("📁 전체 수집 뉴스 리스트 (UAT View)")
# 실제 DB 연동 시 리스트 출력 영역
st.table([
    {"일시": "01.22 14:15", "종목": "한미반도체", "제목": "TC본더 200억 수주", "등급": "S", "상태": "Push 완료"},
    {"일시": "01.22 16:15", "종목": "한미반도체", "제목": "TC본더 200억 수주 (재탕)", "등급": "Ignore", "상태": "제외 완료"},
])
