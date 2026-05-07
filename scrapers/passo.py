import requests
from bs4 import BeautifulSoup
from .base import BaseScraper
import re
import math

class PassoScraper(BaseScraper):
    def __init__(self):
        super().__init__()
        # 파쏘 사이버샵 (전체 매물 리스트) 기본 URL
        self.url = "http://bike.passo.co.kr/bike/index.php"

    def fetch_listings(self):
        listings = []
        try:
            # 기본 검색 파라미터 (최신순)
            params = {
                'part': 'cybershop',
                'path': 'cybershop',
                'mode': 'list'
            }
            
            response = requests.get(self.url, headers=self.headers, params=params, timeout=10)
            response.encoding = 'utf-8' # 인코딩 명시
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 파쏘의 매물은 주로 tr.list_tr 이나 특정한 table 구조에 배치됩니다.
                # 임시로 모든 a 태그 중 매물 상세페이지로 가는 링크를 찾아 매칭합니다.
                links = soup.find_all('a', href=True)
                detail_links = [a for a in links if 'mode=detail' in a['href'] and 'idx=' in a['href']]
                
                # 중복 링크 제거 (순서 유지)
                seen_hrefs = set()
                unique_items = []
                for a in detail_links:
                    if a['href'] not in seen_hrefs and a.text.strip():
                        seen_hrefs.add(a['href'])
                        unique_items.append(a)
                
                # 최대 첫 페이지 분량(보통 50~100개) 파싱
                for item in unique_items[:50]:
                    try:
                        title = item.text.strip()
                        # 보통 이미지나 기타 태그가 섞여 제목이 비어있는 경우 스킵
                        if not title or len(title) < 3:
                            continue
                            
                        # 상대 경로를 절대 경로로 변환
                        raw_href = item['href']
                        link = raw_href if raw_href.startswith("http") else "http://bike.passo.co.kr/bike/" + raw_href
                        
                        # 파쏘 목록 특성상 텍스트만으로 가격이나 연식을 명확히 분리하기 난해한 부분이 있어, 
                        # 초기에는 제목에서 유추하거나 기본값으로 세팅하고, 추후 DOM 구조를 정밀 분석하여 보정합니다.
                        # (테스트로 가격은 제목이나 주변 텍스트에서 숫자를 찾아 매핑)
                        
                        # 임시로 제목 주변 텍스트에서 가격 추출 시도
                        parent_row = item.find_parent('tr')
                        price_text = "0"
                        year_text = "0"
                        km_text = "0"
                        
                        if parent_row:
                            row_text = parent_row.text.replace(',', '')
                            # 가격 (만원, 원 등의 글자가 있는 숫자)
                            price_match = re.search(r'([0-9]+)\s*(만원|원)', row_text)
                            if price_match:
                                val = int(price_match.group(1))
                                if price_match.group(2) == '만원':
                                    val *= 10000
                                price_text = str(val)
                                
                            # 연식 (199x ~ 202x)
                            year_match = re.search(r'(199[0-9]|20[0-2][0-9])', row_text)
                            if year_match:
                                year_text = year_match.group(1)
                                
                            # 주행거리
                            km_match = re.search(r'([0-9,]+)\s*km', row_text, re.IGNORECASE)
                            if km_match:
                                km_text = km_match.group(1).replace(',', '')
                        
                        listings.append({
                            'title': '[파쏘] ' + title,
                            'price': price_text,
                            'year': year_text,
                            'km': km_text,
                            'link': link,
                            'img_url': 'https://via.placeholder.com/150', # 파쏘 썸네일은 구조 확인 필요
                            'source': 'Passo',
                            'cc': '알수없음',
                            'genre': '알수없음'
                        })
                    except Exception as inner_e:
                        continue
        except Exception as e:
            print(f"Passo Scraper Error: {e}")
            listings.append({'title': '로드 실패 (IP차단 가능성)', 'price': '0', 'year': '0', 'km': '0', 'link': '-', 'img_url': '', 'source': 'Passo', 'cc': '', 'genre': ''})
            
        return listings
