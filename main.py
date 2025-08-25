import os
import time

from bs4 import BeautifulSoup
import requests
import chardet
import json

def get_page(url: str, headers: dict) -> str:
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        encoding = response.encoding
        if response.encoding.lower() == 'iso-8859-1':
            detected_encoding = chardet.detect(response.content)
            encoding = detected_encoding['encoding']

        content = response.content.decode(encoding, errors='replace')

        with open('drom_ru.html', 'w', encoding='utf-8') as file:
            file.write(content)

        print(f"Страница успешно сохранена! Кодировка: {encoding}")
        return content

    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе: {e}")
        return ""
    except Exception as e:
        print(f"Произошла ошибка: {e}")
        return ""

def save_json(url: str, headers: dict):
    page = get_page(url, headers)
    all_cars_dict = {}
    if page:
        soup = BeautifulSoup(page, "lxml")
        all_cars_hrefs = soup.find_all(class_="g6gv8w4 g6gv8w8 _1ioeqy90")
        for item in all_cars_hrefs:
            car_text = item.text
            car_href = item.get("href")
            all_cars_dict[car_text] = car_href

    with open("all_cars_dict.json", "w", encoding='utf-8') as file:
        json.dump(all_cars_dict, file, indent=4, ensure_ascii=False)

url = "https://auto.drom.ru/region52/toyota/chaser/"

headers = {
    "Accept" : "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "User-Agent" : "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36 Edg/139.0.0.0",
}
os.makedirs('data/json', exist_ok=True)
os.makedirs('data/pages', exist_ok=True)
save_json(url, headers)
time.sleep(10)
with open("all_cars_dict.json", encoding='utf-8') as file:
    all_cars = json.load(file)

count=0
for car_name, car_href in all_cars.items():
    rep = [" ", ",", "-"]
    for item in rep:
        if item in car_name:
            car_name = car_name.replace(item, "_")

    req = requests.get(url = car_href, headers = headers)
    encoding = req.encoding
    if req.encoding.lower() == 'iso-8859-1':
        detected_encoding = chardet.detect(req.content)
        encoding = detected_encoding['encoding']
    content = req.content.decode(encoding, errors='replace')

    with open(f"data/pages/{count}_{car_name}.html", "w", encoding='utf-8') as file:
        file.write(content)
    print(f"save {count}_{car_name}.html, encoding = {encoding}")

    with open(f"data/pages/{count}_{car_name}.html", encoding='utf-8') as file:
        src = file.read()

    soup = BeautifulSoup(src, "lxml")
    characteristics = {}
    type_specification = soup.find_all(class_="css-1dzcqnh eka0pcn1")
    specification = soup.find_all(class_="css-1azz3as eka0pcn0")
    ind = 0
    for item in type_specification:
        characteristics[item.text] = specification[ind].text.replace("\xa0", " ")
        ind+=1
    description = ". ".join([item.text.replace("\n", "") for item in soup.find_all(class_="css-1kb7l9z e162wx9x0")])
    characteristics["description"] = description
    with open(f"data/json/{count}_{car_name}.json", "w", encoding="utf-8") as file:
        json.dump(characteristics, file, indent=4, ensure_ascii=False)
    print(f"save {count}_{car_name}")
    count+=1
    time.sleep(10)