import requests
from bs4 import BeautifulSoup
import json

url = "http://bike.passo.co.kr/bike/index.php?part=cybershop&path=cybershop&mode=list"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.content, 'html.parser')

items = []
# 파쏘의 매물 리스트는 보통 #search_result_list 내부에 존재하거나 다른 특정 class에 존재
table = soup.select('table.list_table tr, table.list_shop tr, .list_tr')
if not table:
    table = soup.select('tr')

for tr in table:
    # 텍스트가 의미있게 있는지 확인
    text = tr.text.strip().replace('\n', ' ')
    if '원' in text or '만' in text:
        a_tag = tr.select_one('a')
        if a_tag and 'href' in a_tag.attrs:
            items.append({
                'title': a_tag.text.strip(),
                'link': a_tag['href'],
                'full_text': text[:100]
            })

with open('passo_test.json', 'w', encoding='utf-8') as f:
    json.dump(items[:10], f, ensure_ascii=False, indent=4)
