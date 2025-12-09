import json

import requests
from bs4 import BeautifulSoup


def get_infobox_data(page_title: str):
    """
    Lấy và bóc tách dữ liệu Infobox từ một trang Wikipedia tiếng Việt.
    """
    url = f"https://vi.wikipedia.org/wiki/{page_title}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        page = requests.get(url, headers=headers, timeout=30)
        page.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Lỗi khi tải trang {url}: {e}")
        return None

    soup = BeautifulSoup(page.content, "html.parser")
    infobox = soup.find("table", class_="infobox")

    if not infobox:
        print(f"Không tìm thấy Infobox cho trang {page_title}")
        return None

    infobox_data = {}
    for row in infobox.find_all("tr"):
        header = row.find("th")
        data = row.find("td")
        if header and data:
            key = header.get_text(strip=True)
            value_link = data.find("a")
            if value_link:
                value = value_link.get_text(strip=True)
            else:
                value = data.get_text(strip=True)

            value = value.split('[')[0].strip()
            if key and value:
                infobox_data[key] = value

    return infobox_data


if __name__ == "__main__":
    page_title = "Minh Mạng"
    data = get_infobox_data(page_title)

    if data:
        print(f"--- Dữ liệu Infobox của: {page_title} ---")
        print(json.dumps(data, indent=2, ensure_ascii=False))

