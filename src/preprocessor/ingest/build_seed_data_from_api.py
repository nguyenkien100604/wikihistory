import json
import time
from pathlib import Path
from typing import List

import mwparserfromhell
import requests

NGUYEN_DYNASTY_KINGS_NAMES: List[str] = [
    "Gia Long", "Minh Mạng", "Thiệu Trị", "Tự Đức", "Dục Đức",
    "Hiệp Hòa", "Kiến Phúc", "Hàm Nghi", "Đồng Khánh", "Thành Thái",
    "Duy Tân", "Khải Định", "Bảo Đại"
]

API_URL = "https://vi.wikipedia.org/w/api.php"
HEADERS = {
    "User-Agent": "VietnameseHistoryNetwork/1.0 (Project for university; contact: 22024527@vnu.edu.vn)"
}

ROOT_DIR = Path(__file__).resolve().parents[3]
DATA_PROCESSED = ROOT_DIR / "data" / "processed"
OUTPUT_SEED_PATH = DATA_PROCESSED / "seed_data_nguyen_kings_from_api.json"


def extract_infobox_data(wikicode, title: str):
    """Trích xuất dữ liệu từ template Infobox đầu tiên tìm thấy."""
    templates = wikicode.filter_templates()
    print(f"Templates found in {title}: {[t.name for t in templates]}")

    infoboxes = wikicode.filter_templates(matches=lambda t: 'infobox' in t.name.lower() or 'thông tin nhân vật hoàng gia' in t.name.lower())
    if not infoboxes:
        print(f"⚠️ Không tìm thấy Infobox trong trang '{title}'.")
        return {}

    infobox = infoboxes[0]
    data = {}
    for param in infobox.params:
        key = param.name.strip()
        value = param.value.strip_code().strip()
        if value:
            data[key] = value
    return data


def build_seed_data_from_api(king_names: List[str], output_path: Path):
    """Lấy nội dung chi tiết từ API, phân tích và lưu file seed."""
    print("--- Bước 1: Dùng tên các vị vua để lấy nội dung chi tiết từ API ---")

    params_get_content = {
        "action": "query",
        "format": "json",
        "titles": "|".join(king_names),
        "prop": "revisions|info",
        "rvprop": "content",
        "formatversion": "2"
    }

    try:
        response = requests.get(API_URL, params=params_get_content, headers=HEADERS, timeout=30)
        response.raise_for_status()
        pages_content = response.json().get("query", {}).get("pages", [])
        valid_pages = [p for p in pages_content if "missing" not in p]
        print(f"✅ Lấy thành công nội dung cho {len(valid_pages)}/{len(king_names)} trang.")
    except requests.exceptions.RequestException as e:
        print(f"❌ Lỗi mạng: {e}")
        return

    print("\n--- Bước 2: Phân tích nội dung và tạo file JSON ---")
    seed_data = []

    for page in valid_pages:
        wikitext = page.get("revisions", [{}])[0].get("content", "")
        if not wikitext:
            print(f"⚠️ Trang '{page.get('title')}' không có nội dung.")
            continue

        page_id = page.get("pageid")
        title = page.get("title")

        wikicode = mwparserfromhell.parse(wikitext)
        infobox = extract_infobox_data(wikicode, title)
        links = [link.title.strip() for link in wikicode.filter_wikilinks()]

        seed_data.append({
            'page_id': page_id,
            'title': title,
            'infobox': infobox if infobox else {},
            'links': links
        })
        print(f"  -> Đã xử lý: {title} (ID: {page_id})")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(seed_data, f, indent=4, ensure_ascii=False)

    print(f"\n🎉 Hoàn thành! Đã tìm và xử lý {len(seed_data)} nhân vật.")
    print(f"Danh sách hạt giống ban đầu đã được lưu tại: '{output_path}'")


def main():
    build_seed_data_from_api(NGUYEN_DYNASTY_KINGS_NAMES, OUTPUT_SEED_PATH)


if __name__ == "__main__":
    main()

