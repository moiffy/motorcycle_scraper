from abc import ABC, abstractmethod
import pandas as pd
from typing import List, Dict

class BaseScraper(ABC):
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

    @abstractmethod
    def fetch_listings(self) -> List[Dict]:
        """
        플랫폼에서 매물 목록을 가져옵니다.
        응답 형식: [{'title': '...', 'price': '...', 'year': '...', 'km': '...', 'link': '...', 'img_url': '...', 'source': '...'}]
        """
        pass
        
    def get_dataframe(self) -> pd.DataFrame:
        data = self.fetch_listings()
        return pd.DataFrame(data)
