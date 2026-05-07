import streamlit as st
import pandas as pd
from scrapers.passo import PassoScraper
from scrapers.bobaedream import BobaedreamScraper
from scrapers.lightbagen import LightBagenScraper
from scrapers.batuemae import BatuemaeScraper

st.set_page_config(page_title="실시간 오토바이 중고 매물 조회", layout="wide")

st.title("🏍️ 실시간 오토바이 통합 중고 매물 조회기")
st.markdown("파쏘, 보배드림 등 다양한 중고 오토바이 거래 플랫폼의 매물을 통합하여 한눈에 확인합니다.")

@st.cache_data(ttl=60) # 1분마다 캐시 갱신
def get_all_listings():
    scrapers = [
        PassoScraper(),
        BobaedreamScraper(),
        LightBagenScraper(),
        BatuemaeScraper()
        # 중검단 등 추후 추가
    ]
    
    all_data = []
    for scraper in scrapers:
        all_data.extend(scraper.fetch_listings())
        
    return pd.DataFrame(all_data)

# 필터 기능 사이드바 배치
st.sidebar.header("검색 필터")
platforms = st.sidebar.multiselect("플랫폼 선택", ['Passo', 'Bobaedream', 'LightBagen', 'Batuemae'], default=['Passo', 'Bobaedream', 'LightBagen'])

# 브랜드 분류
popular_brands = ["전체 탐색", "혼다 (Honda)", "야마하 (Yamaha)", "스즈키 (Suzuki)", "가와사키 (Kawasaki)", "BMW", "할리데이비슨 (Harley)", "두카티 (Ducati)", "베스파 (Vespa)", "KTM"]
selected_brand = st.sidebar.selectbox("브랜드 리스트", popular_brands)

# 세부 모델명 검색 
search_query = st.sidebar.text_input("세부 모델 직접 검색", placeholder="예: 슈퍼커브, R1, 1000RR")

# 추가 필터: 장르, 배기량
genres = ["전체 장르", "스쿠터", "레플리카/R차", "네이키드", "크루저/아메리칸", "투어러", "어드벤처", "클래식/언더본", "기타"]
selected_genre = st.sidebar.selectbox("장르 선택", genres)

ccs = ["전체 배기량", "125cc 이하", "126cc ~ 400cc", "401cc ~ 800cc", "800cc 이상"]
selected_cc = st.sidebar.selectbox("배기량 선택", ccs)

price_range = st.sidebar.slider("가격 범위 (원)", 0, 30000000, (0, 30000000), step=100000)
year_range = st.sidebar.slider("연식 범위", 1990, 2026, (2000, 2026), step=1)

# 검색 버튼 생성
search_button = st.sidebar.button("🔍 실시간 매물 검색하기", use_container_width=True)

if search_button:
    with st.spinner("웹사이트에서 최신 매물 데이터를 실시간으로 가져오는 중입니다... (최대 1~2분 소요)"):
        # 추후 여기에 필터(keyword 등)를 각 스크래퍼에 전달하여 대상 사이트에서의 실제 '검색 결과'만을 긁어오도록 로직을 추가할 예정입니다.
        df = get_all_listings()
        
    # 데이터 전처리: 가격을 숫자(int)로 변환하여 필터링에 사용할 수 있도록 준비
    if not df.empty:
        df['num_price'] = df['price'].astype(str).str.replace(',', '').str.replace('원', '').str.replace('[^0-9]', '', regex=True)
        df['num_price'] = pd.to_numeric(df['num_price'], errors='coerce').fillna(0).astype(int)
        df['num_year'] = pd.to_numeric(df['year'].astype(str).str.replace('[^0-9]', '', regex=True), errors='coerce').fillna(0).astype(int)

    filtered_df = df[df['source'].isin(platforms)]
    
    # 브랜드 필터 적용
    if selected_brand != "전체 탐색":
        # '혼다 (Honda)'에서 '혼다'와 'Honda' 키워드를 모두 추출하여 검색
        brand_kor = selected_brand.split(" (")[0]
        brand_eng = selected_brand.split(" (")[1].replace(")", "")
        filtered_df = filtered_df[filtered_df['title'].str.contains(brand_kor, case=False) | filtered_df['title'].str.contains(brand_eng, case=False)]

    # 키워드 필터 적용
    if search_query:
        filtered_df = filtered_df[filtered_df['title'].str.contains(search_query, case=False)]
        
    # 가격 범위 필터 적용
    filtered_df = filtered_df[(filtered_df['num_price'] >= price_range[0]) & (filtered_df['num_price'] <= price_range[1])]
    
    # 연식 필터 적용 (0으로 채워진 예외 데이터 처리 포함)
    filtered_df = filtered_df[
        (filtered_df['num_year'] == 0) | 
        ((filtered_df['num_year'] >= year_range[0]) & (filtered_df['num_year'] <= year_range[1]))
    ]
    
    # 장르 및 배기량 필터는 수집기가 완성되어 데이터에 'genre', 'cc' 컬럼이 추가된 후 연동될 예정입니다.
    # if selected_genre != "전체 장르":
    #     filtered_df = filtered_df[filtered_df['genre'] == selected_genre]
        
    st.subheader(f"총 {len(filtered_df)}건의 매물이 있습니다.")
    
    # 갤러리 형태로 출력
    cols = st.columns(4)
    for index, row in filtered_df.iterrows():
        col = cols[index % 4]
        with col:
            st.image(row['img_url'] if row['img_url'] else 'https://via.placeholder.com/150', use_column_width=True)
            st.markdown(f"**[{row['source']}] {row['title']}**")
            st.markdown(f"💰 가격: {row['price']}원")
            st.markdown(f"📅 연식: {row['year']} | 🛣️ 주행거리: {row['km']}km")
            st.markdown(f"[매물 사이트로 이동]({row['link']})")
            st.divider()
else:
    # 창을 처음 띄운 상태 (검색을 돌리지 않음)
    st.info("👈 왼쪽에서 브랜드, 가격 등 조건을 선택하신 후 **[🔍 실시간 매물 검색하기]** 버튼을 눌러주세요!")
