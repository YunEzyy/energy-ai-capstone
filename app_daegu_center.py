import streamlit as st
import pandas as pd
import joblib
import numpy as np
import time

# --------------------------------------------------------
# 1. 페이지 설정 (Centered 모드)
# --------------------------------------------------------
st.set_page_config(
    page_title="Daegu Zero-Energy AI",
    page_icon="🍎",
    layout="centered", # 여기가 핵심입니다! (가운데 정렬)
    initial_sidebar_state="expanded"
)

# --------------------------------------------------------
# 2. CSS 스타일링 (고급스러운 카드 뉴스 스타일)
# --------------------------------------------------------
st.markdown("""
    <style>
        /* 전체 배경: 아주 연한 회색으로 차분하게 */
        .stApp {
            background-color: #F9FAFB;
        }
        
        /* 메인 컨테이너: 흰색 종이 질감 부여 */
        div.block-container {
            background-color: #FFFFFF;
            padding: 2rem 3rem;
            border-radius: 15px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
            margin-top: 2rem;
            max-width: 800px; /* 폭 제한 */
        }

        /* 제목 스타일 */
        h1 {
            color: #0068C3;
            font-family: 'Pretendard', sans-serif;
            font-weight: 800;
            letter-spacing: -1px;
            font-size: 2.2rem;
        }
        
        /* 카드 박스 디자인 (Metric) */
        .metric-box {
            background-color: #F8F9FA;
            border: 1px solid #E9ECEF;
            border-radius: 12px;
            padding: 15px;
            text-align: center;
            margin-bottom: 10px;
        }
        .metric-label {
            font-size: 0.85rem;
            color: #6C757D;
            font-weight: 600;
            margin-bottom: 5px;
        }
        .metric-value {
            font-size: 1.5rem;
            font-weight: 800;
            color: #212529;
        }

        /* 버튼 스타일 */
        div.stButton > button {
            background: linear-gradient(90deg, #0068C3 0%, #0056b3 100%);
            color: white;
            border: none;
            border-radius: 10px;
            height: 3.5em;
            font-weight: bold;
            width: 100%;
            transition: 0.2s;
        }
        div.stButton > button:hover {
            transform: scale(1.02);
            box-shadow: 0 4px 12px rgba(0, 104, 195, 0.3);
        }
    </style>
""", unsafe_allow_html=True)

# --------------------------------------------------------
# 3. 데이터 및 모델 로드
# --------------------------------------------------------
@st.cache_resource
def load_resources():
    try:
        model = joblib.load('daegu_model.pkl')
    except:
        model = None
    try:
        real_data = pd.read_csv("daegu_energy_data.csv")
    except:
        real_data = pd.DataFrame()
    return model, real_data

model, real_data = load_resources()

# --------------------------------------------------------
# 4. 사이드바 (입력)
# --------------------------------------------------------
with st.sidebar:
    st.header("🎛️ 설계 조건 입력")
    
    gu = st.selectbox("📍 대상지 (구/군)", ["대구 수성구", "대구 중구", "대구 동구", "대구 서구", 
                              "대구 남구", "대구 북구", "대구 달서구", "대구 달성군"])
    usage = st.selectbox("🏢 주용도", ["업무시설", "교육연구시설", "판매시설", "근린생활시설"])
    
    area = st.number_input("📐 연면적 (m²)", 500, 100000, 5000, step=100)
    floors = st.number_input("🏗️ 지상 층수", 1, 50, 10)
    
    st.markdown("---")
    st.subheader("💡 에너지 요소")
    wwr = st.slider("🪟 창면적비 (%)", 10, 90, 40)
    insulation = st.select_slider("🧱 단열 등급", options=[1, 2, 3, 4, 5], value=2)
    
    st.markdown("<br>", unsafe_allow_html=True)
    predict_btn = st.button("🚀 분석 실행하기")

# --------------------------------------------------------
# 5. 메인 화면 (가운데 집중형)
# --------------------------------------------------------
# 로고나 아이콘을 중앙에 배치
# --------------------------------------------------------
# 5. 메인 화면 (HTML/CSS로 직접 디자인하여 줄바꿈 방지)
# --------------------------------------------------------
# 로고와 제목을 Flexbox로 한 줄에 배치
st.markdown("""
    <div style="display: flex; align-items: center; justify-content: center; margin-bottom: 20px;">
        <div style="text-align: left;">
            <h1 style="margin: 0; font-size: 2.2rem; line-height: 1.2; color: #0068C3;">대구 에너지 AI</h1>
            <p style="margin: 0; font-size: 0.9rem; color: #7F8C8D;">Daegu Metropolitan City Building Energy Predictor</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

st.divider()


if predict_btn:
    if model is None:
        st.error("모델 파일이 없습니다.")
    else:
        with st.spinner("분석 중..."):
            time.sleep(0.6)

        # 예측
        input_df = pd.DataFrame({'지역':[gu], '용도':[usage], '연면적':[area], 
                                 '지상층수':[floors], '창면적비':[wwr], '단열등급':[insulation]})
        pred = model.predict(input_df)[0]

        # 등급 판정
        if pred < 140: grade, color = "1++등급", "#2ECC71"
        elif pred < 200: grade, color = "1+등급", "#3498DB"
        elif pred < 260: grade, color = "1등급", "#F39C12"
        else: grade, color = "2등급 이하", "#E74C3C"

        # ----------------------------------------------------
        # [결과 섹션] 깔끔하게 가로 3등분
        # ----------------------------------------------------
        st.markdown("#### 📊 분석 결과 리포트")
        
        c1, c2, c3 = st.columns(3)
        
        with c1:
            st.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">예상 에너지 소요량</div>
                <div class="metric-value">{pred:.1f}</div>
                <div style="font-size:0.8rem; color:#999">kWh/m²y</div>
            </div>
            """, unsafe_allow_html=True)
        
        with c2:
            st.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">예상 효율 등급</div>
                <div class="metric-value" style="color:{color}">{grade}</div>
                <div style="font-size:0.8rem; color:#999">Energy Grade</div>
            </div>
            """, unsafe_allow_html=True)
            
        with c3:
            carbon = pred * area * 0.424 / 1000
            st.markdown(f"""
            <div class="metric-box">
                <div class="metric-label">연간 탄소 배출량</div>
                <div class="metric-value">{int(carbon)}</div>
                <div style="font-size:0.8rem; color:#999">tCO₂/yr</div>
            </div>
            """, unsafe_allow_html=True)

        # ----------------------------------------------------
        # [탭 메뉴] 지도와 그래프를 탭으로 분리 (깔끔함의 핵심)
        # ----------------------------------------------------
        st.markdown("<br>", unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["🗺️ 유사 건물 지도", "📈 성능 비교 그래프"])
        
        # 데이터 필터링 (검증용)
        if not real_data.empty:
            peer_group = real_data[
                (real_data['지역'].str.contains(gu.split()[1])) & 
                (real_data['용도'] == usage) &
                (real_data['지상층수'] >= floors - 5) & 
                (real_data['지상층수'] <= floors + 5)
            ].copy()
        else:
            peer_group = pd.DataFrame()

        with tab1:
            if len(peer_group) > 0:
                # 지도 좌표 생성
                coords = {
                    "대구 중구": [35.869, 128.606], "대구 동구": [35.886, 128.635],
                    "대구 서구": [35.872, 128.559], "대구 남구": [35.846, 128.597],
                    "대구 북구": [35.885, 128.583], "대구 수성구": [35.858, 128.630],
                    "대구 달서구": [35.829, 128.532], "대구 달성군": [35.774, 128.431]
                }
                base_lat, base_lon = coords.get(gu, [35.8714, 128.6014])
                
                np.random.seed(42)
                peer_group['lat'] = base_lat + np.random.randn(len(peer_group)) / 150
                peer_group['lon'] = base_lon + np.random.randn(len(peer_group)) / 150
                
                st.info(f"📍 {gu} 내 유사 규모(±5층) 건물 **{len(peer_group)}개**가 발견되었습니다.")
                st.map(peer_group[['lat', 'lon']], zoom=12)
            else:
                st.warning("비교할만한 유사 데이터가 부족합니다.")

        with tab2:
            if len(peer_group) > 0:
                avg_energy = peer_group['연간에너지소요량'].mean()
                st.markdown("##### 📉 지역 평균 대비 나의 에너지 성능 위치")
                
                # [수정] Altair를 사용한 커스텀 차트 (막대별 색상 지정 가능)
                import altair as alt

                # 차트용 데이터 만들기
                chart_df = pd.DataFrame({
                    '구분': ['지역 평균', '내 설계안'],
                    '에너지': [avg_energy, pred],
                    # 여기서 색상을 지정할 순 없지만 순서를 맞춤
                })

                # Altair 차트 정의 (여기서 색상을 강제로 매핑합니다)
                bar_chart = alt.Chart(chart_df).mark_bar(cornerRadiusTopLeft=10, cornerRadiusTopRight=10).encode(
                    x=alt.X('구분', sort=None, title=None, axis=alt.Axis(labelAngle=0)), # X축 레이블 회전 방지
                    y=alt.Y('에너지', title='에너지 소요량 (kWh/m²)'),
                    # 색상 매핑: 지역평균=회색(#BDC3C7), 내 설계안=파랑(#3498DB)
                    color=alt.Color('구분', scale=alt.Scale(domain=['지역 평균', '내 설계안'], range=['#BDC3C7', '#3498DB']), legend=None),
                    tooltip=['구분', '에너지']
                ).properties(
                    height=300 # 차트 높이 적절하게 조절
                ).configure_axis(
                    grid=False # 배경 격자 없애서 깔끔하게
                ).configure_view(
                    strokeWidth=0 # 테두리 없애기
                )

                # 화면에 그리기
                st.altair_chart(bar_chart, use_container_width=True)
                
                # 분석 멘트 박스
                diff = pred - avg_energy
                if diff < 0:
                    st.success(f"""
                    **[분석 결과] 우수함** 지역 평균보다 **{abs(diff):.1f} kWh/m²** 에너지를 덜 쓰고 있습니다.  
                    효율적인 설계를 유지하세요!
                    """)
                else:
                    st.error(f"""
                    **[분석 결과] 개선 필요** 지역 평균보다 **{diff:.1f} kWh/m²** 에너지를 더 소비하고 있습니다.  
                    창면적비를 줄이거나 단열 성능을 높여보세요.
                    """)
            else:
                st.warning("비교할만한 유사 데이터가 부족합니다.")

else:
    # 초기 화면 (깔끔한 안내)
    st.info("👈 왼쪽 메뉴에서 정보를 입력하고 [분석 실행하기]를 눌러주세요.")
    st.markdown(
        """
        <div style="text-align: center; color: #ccc; padding: 50px;">
            AI가 대구 지역의 기후 데이터와<br>
            공공데이터포털의 건축물 정보를 분석합니다.
        </div>
        """, unsafe_allow_html=True
    )