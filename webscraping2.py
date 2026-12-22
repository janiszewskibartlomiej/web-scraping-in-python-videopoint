import os
import re
import requests
from bs4 import BeautifulSoup

def get_price(page, currency):
    try:
        buy = page.find("span", id=f"buy_{currency}").text.strip()
        sell = page.find("span", id=f"sell_{currency}").text.strip()
        return buy, sell
    except AttributeError:
        return None, None

def extract_currencies():
    table = []
    currencies = ["USD", "JPY", "EUR"]
    _, page = get_html()

    if page:
        for currency in currencies:
            buy, sell = get_price(page, currency)
            if buy and sell:
                try:
                    buy_float = float(buy.replace(",", "."))
                    sell_float = float(sell.replace(",", "."))
                    avg = round((buy_float + sell_float) / 2, 4)
                    table.append([currency, buy, sell, avg])
                except ValueError:
                    print(f"Error parsing values for {currency}")
            else:
                print(f"Could not find data for {currency}")
    
    return table

def repair_title(title: str):
    return re.sub(r"[| !?><]", "", title)

def get_html():
    url = "https://www.kantor.pl/kursy-walut"
    try:
        response = requests.get(url)
        response.encoding = "UTF-8"
        if response.status_code == 200:
            html_content = response.text
            page = BeautifulSoup(html_content, "html.parser")
            
            title = page.title.string.strip() if page.title else "No title"
            
            filename = get_html_file_path(title)
            save_html_to_file(html_content, filename)
            
            return filename, page
        else:
            print(f"Connection problem. Status code: {response.status_code}")
            return None, None
    except requests.RequestException as e:
        print(f"Error fetching URL: {e}")
        return None, None

def get_html_file_path(title):
    return f"pages/{repair_title(title)}.html"

def save_html_to_file(content, filename):
    directory = os.path.dirname(filename)
    if not os.path.exists(directory):
        os.makedirs(directory)
    
    with open(filename, mode="w", encoding="UTF-8") as file:
        file.write(content)
