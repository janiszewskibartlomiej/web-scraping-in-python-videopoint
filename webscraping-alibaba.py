import os
import re
import datetime

import requests
from bs4 import BeautifulSoup

urls = [
    "https://www.alibaba.com/product-detail/Laptop-Brand-New-I3-I5-I7_1601737885411.html?spm=a2700.prosearch_quick.normal_offer.d_image.3adc67afOo2cwD&priceId=9532207f5b1f4df290ab343a749199ce",
    "https://www.alibaba.com/product-detail/14-Inch-IPS-Student-Laptop-Intel_1601766430411.html",
    "https://www.alibaba.com/product-detail/Wholesale-Price-Good-Quality-New-Steel_1601595807781.html?spm=a2700.7724857.normalOffer.2.44096162dXnanH"
]

alibaba_directory = "alibaba"
data_directory = "data"

def repair_title(title: str):
    return re.sub(r"[| !?><]", "", title)

def get_html(url, i):
    try:
        response = requests.get(url)
        response.encoding = "UTF-8"
        if response.status_code == 200:
            html_content = response.text
            page = BeautifulSoup(html_content, "html.parser")
            
            filename = get_html_file_path(i=i)
            save_html_to_file(html_content, filename)
            
            return filename, page
        else:
            print(f"Connection problem. Status code: {response.status_code}")
            return None, None
    except requests.RequestException as e:
        print(f"Error fetching URL: {e}")
        return None, None

def get_html_file_path(i):
    return f"alibaba/page{i}.html"

def save_html_to_file(content, filename):
    directory = os.path.dirname(filename)
    if not os.path.exists(directory):
        os.makedirs(directory)

    with open(filename, mode="w", encoding="UTF-8") as file:
        file.write(content)

def extract_price(html_content):
    page = BeautifulSoup(html_content, "html.parser")
    price_items = page.find_all("div", class_="price-item")
    price_div = price_items[0].find("div", class_="price")
    if price_div:
        price_span = price_div.find("span")
        if price_span:
            return price_span.get_text(strip=True)
    return None



for i, url in enumerate(urls, start=1):
    filename, page = get_html(url, i)

if not os.path.exists(data_directory):
    os.makedirs(data_directory)

for filename in os.listdir(alibaba_directory):
    if (filename.endswith(".html")):
        file_path = os.path.join(alibaba_directory, filename)
        with open(file_path, "r", encoding="UTF-8") as file:
            html_content = file.read()
            price = extract_price(html_content)
            if price:
                title = os.path.splitext(filename)
                data_file_path = os.path.join(data_directory, f"{title[0]}.txt")
                current_date = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
                with open(data_file_path, "a", encoding="UTF-8") as data_file:
                    data_file.write(f"{price}, {current_date}\n")