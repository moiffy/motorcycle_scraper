import requests
from bs4 import BeautifulSoup
from .base import BaseScraper

class BobaedreamScraper(BaseScraper):
    def __init__(self):
        super().__init__()
        self.url = "http://www.bobaedream.co.kr/cyber/CyberCar.php?gubun=I"

    def fetch_listings(self):
        listings = []
        try:
            response = requests.get(self.url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                # 보배드림 임시 더미 매물
                listings.append({
                    'title': '[보배드림] 야마하 XMAX 300', 
                    'price': '5,200,000', 
                    'year': '2022', 
                    'km': '8000', 
                    'link': self.url, 
                    'img_url': 'https://via.placeholder.com/150', 
                    'source': 'Bobaedream'
                })
        except Exception as e:
            print(f"Bobaedream Scraper Error: {e}")
            listings.append({'title': '로드 실패 (보배드림)', 'price': '-', 'year': '-', 'km': '-', 'link': '-', 'img_url': '', 'source': 'Bobaedream'})
            
        return listings
