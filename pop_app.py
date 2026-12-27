import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.font_manager as fm

# 한글 폰트 설정 (나눔고딕)
font_path = 'fonts/NanumGothic.ttf'
fm.fontManager.addfont(font_path)
if os.path.exists(font_path):
    font_name = fm.FontProperties(fname=font_path).get_name()
    plt.rc('font', family=font_name)
    plt.rcParams['axes.unicode_minus'] = False # 마이너스 기호 깨짐 방지
else:
    plt.rc('font', family='sans-serif')

# 데이터 로드 및 결측치 처리
@st.cache_data
def load_data():
    df = pd.read_excel("https://github.com/hsw8555/balance/raw/main/pop_data.xlsx", sheet_name='데이터')
    # 2016년 세종특별자치시 고용률 결측치를 2021년 값으로 대체
    sejong_2021_val = df.loc[(df['area'] == '세종특별자치시') & (df['year'] == 2021), 'employRate'].values[0]
    df.loc[(df['area'] == '세종특별자치시') & (df['year'] == 2016), 'employRate'] = sejong_2021_val
    return df

df = load_data()

# Streamlit 앱 UI 구성
st.title("📌 지역별 주요 지표 비교 대시보드 (2025년 기준)")
st.sidebar.header("⚙️ 시각화 설정")

# 변수 선택 매핑
metric_dict = {
    "인구 (pop)": "pop",
    "고령화율 (olderRate)": "olderRate",
    "1인당 GRDP (grdp)": "grdp",
    "재정자립도 (FinancialRate)": "FinancialRate",
    "고용률 (employRate)": "employRate",
    "경제성장률 (economicRate)": "economicRate"
}

selected_label = st.sidebar.selectbox("분석할 지표를 선택하세요:", list(metric_dict.keys()))
selected_metric = metric_dict[selected_label]

# 2025년 데이터 필터링 및 정렬
df_2025 = df[df['year'] == 2025].copy()
df_2025_sorted = df_2025.sort_values(by=selected_metric, ascending=False)

# 평균값 계산
avg_total = df_2025[selected_metric].mean()
avg_capital = df_2025[df_2025['isCapital'] == '수도권'][selected_metric].mean()
avg_non_capital = df_2025[df_2025['isCapital'] == '비수도권'][selected_metric].mean()

# 상단에 요약 Metric 표시
st.subheader(f"📈 2025년 {selected_label} 요약 통계")
col1, col2, col3 = st.columns(3)

# 천 단위 구분 기호와 소수점 둘째 자리까지 포맷팅
if selected_metric in ['pop', 'grdp']:
    col1.metric("전체 평균", f"{avg_total:,.1f}")
    col2.metric("수도권 평균", f"{avg_capital:,.1f}")
    col3.metric("비수도권 평균", f"{avg_non_capital:,.1f}")
else:
    col1.metric("전체 평균", f"{avg_total:.2f}%")
    col2.metric("수도권 평균", f"{avg_capital:.2f}%")
    col3.metric("비수도권 평균", f"{avg_non_capital:.2f}%")

st.markdown("---")

# 시각화
st.subheader(f"📊 지역별 {selected_label} 비교")

fig, ax = plt.subplots(figsize=(12, 6))
sns.barplot(
    data=df_2025_sorted,
    x='area',
    y=selected_metric,
    hue='isCapital',
    palette='coolwarm',
    ax=ax
)

# 막대 위에 값 표시
for container in ax.containers:
    ax.bar_label(container, fmt='%.1f', padding=3, fontsize=9)

ax.set_title(f'2025년 지역별 {selected_label}', fontsize=14, pad=15)
ax.set_xlabel('지역', fontsize=11)
ax.set_ylabel(selected_label, fontsize=11)
plt.xticks(rotation=45)
ax.grid(True, axis='y', linestyle='--', alpha=0.5)
ax.set_ylim(0, df_2025_sorted[selected_metric].max() * 1.15)
plt.tight_layout()

st.pyplot(fig)

# 데이터프레임 출력
if st.checkbox("데이터 원본 보기"):
    st.dataframe(df_2025_sorted[['area', 'isCapital', selected_metric]])
