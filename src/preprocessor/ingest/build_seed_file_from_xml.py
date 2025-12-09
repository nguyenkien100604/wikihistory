import json
from pathlib import Path

import mwparserfromhell
import xml.etree.cElementTree as ET

# --- Tập hạt giống: Page ID của 13 vua triều Nguyễn ---
NGUYEN_KINGS_PAGES = {
    11680: "Gia Long",
    11667: "Minh Mạng",
    41716: "Thiệu Trị",
    41279: "Tự Đức",
    41729: "Dục Đức",
    357286: "Hiệp Hòa",
    41740: "Kiến Phúc",
    41820: "Hàm Nghi",
    41744: "Đồng Khánh",
    41630: "Thành Thái",
    41862: "Duy Tân",
    42008: "Khải Định",
    15247: "Bảo Đại"
}

ROOT_DIR = Path(__file__).resolve().parents[3]
DATA_RAW = ROOT_DIR / "data" / "raw"
DATA_PROCESSED = ROOT_DIR / "data" / "processed"
XML_DUMP_PATH = DATA_RAW / "viwiki-latest-pages-articles.xml"
OUTPUT_SEED_PATH = DATA_PROCESSED / "seed_data_nguyen_kings.json"


def extract_infobox_data(wikicode):
    """Trích xuất dữ liệu từ template Infobox đầu tiên tìm thấy."""
    infoboxes = wikicode.filter_templates(matches=lambda t: 'infobox' in t.name.lower())
    if not infoboxes:
        return None

    infobox = infoboxes[0]
    data = {}
    for param in infobox.params:
        key = param.name.strip()
        value = param.value.strip_code().strip()
        if value:
            data[key] = value
    return data


def create_seed_list_from_xml(dump_path: Path, seed_ids, output_path: Path):
    """Quét file XML, tìm bài viết theo Page ID và lưu vào JSON."""
    print("👑 Bắt đầu quét file XML để xây dựng tập hạt giống (phiên bản ID đã cập nhật)...")

    target_ids = set(seed_ids.keys())
    seed_data = []

    with open(dump_path, 'r', encoding='utf-8') as f:
        context = ET.iterparse(f, events=('end',))
        namespace = '{http://www.mediawiki.org/xml/export-0.10/}'

        for _event, elem in context:
            if elem.tag == f'{namespace}page':
                id_elem = elem.find(f'{namespace}id')
                page_id = int(id_elem.text)

                if page_id in target_ids:
                    title_elem = elem.find(f'{namespace}title')
                    text_elem = elem.find(f'{namespace}revision/{namespace}text')

                    if title_elem is None or text_elem is None or text_elem.text is None:
                        elem.clear()
                        continue

                    title = title_elem.text
                    print(f"  -> Tìm thấy: {title} (ID: {page_id})")

                    wikicode = mwparserfromhell.parse(text_elem.text)
                    infobox = extract_infobox_data(wikicode)
                    links = [link.title.strip() for link in wikicode.filter_wikilinks()]

                    seed_data.append({
                        'page_id': page_id,
                        'title': title,
                        'infobox': infobox,
                        'links': links
                    })

                    target_ids.remove(page_id)

                elem.clear()

                if not target_ids:
                    print("\n🎉 Đã tìm thấy tất cả các vị vua trong tập hạt giống! Dừng xử lý.")
                    break

    print(f"\n✅ Hoàn thành! Tìm thấy {len(seed_data)}/{len(NGUYEN_KINGS_PAGES)} nhân vật.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(seed_data, f, indent=4, ensure_ascii=False)
    print(f"Danh sách hạt giống ban đầu đã được lưu tại: '{output_path}'")


def main():
    if not XML_DUMP_PATH.exists():
        print(f"❌ Lỗi: Không tìm thấy file XML tại '{XML_DUMP_PATH}'.")
        print("Hãy chắc chắn rằng bạn đã giải nén file dump vào đúng thư mục.")
    else:
        create_seed_list_from_xml(XML_DUMP_PATH, NGUYEN_KINGS_PAGES, OUTPUT_SEED_PATH)


if __name__ == '__main__':
    main()

