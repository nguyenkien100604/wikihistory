import csv
import json
import re
import sys
from pathlib import Path

# Bổ sung path để import helper
SRC_DIR = Path(__file__).resolve().parents[3] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from preprocessor.utils.parse_infobox import get_infobox_data  # noqa: E402

# === CẤU HÌNH ===
ROOT_DIR = Path(__file__).resolve().parents[3]
JSON_FILE = ROOT_DIR / "data" / "processed" / "seed_data_nguyen_kings_from_api.json"
NODES_CSV = ROOT_DIR / "data" / "processed" / "nodes.csv"
EDGES_CSV = ROOT_DIR / "data" / "processed" / "edges.csv"

RELATIONSHIP_MAP = {
    # (Tên quan hệ, Nhãn node đích)
    "Tiền nhiệm": ("TIEN_NHIEM", "NhanVat"),
    "Kế nhiệm": ("KE_NHIEM", "NhanVat"),
    "Thân phụ": ("CHA_CUA", "NhanVat"),
    "Thân mẫu": ("ME_CUA", "NhanVat"),
    "Phối ngẫu": ("PHOI_NGAU_VOI", "NhanVat"),
    "An táng": ("AN_TANG_TAI", "DiaDiem"),
    "Sinh": ("SINH_TAI", "DiaDiem"),
    "Hoàng tộc": ("THUOC_HOANG_TOC", "ToChuc"),
    "Tôn giáo": ("THEO_TON_GIAO", "TonGiao"),
}


def classify_node(node_title):
    """Phân loại node dựa trên Regex và từ khóa."""
    node_lower = node_title.lower()

    if re.fullmatch(r'\d{1,2}\s+tháng\s+\d{1,2}', node_lower):
        return "NgayThang"
    if re.fullmatch(r'tháng\s+\d{1,2}', node_lower):
        return "NgayThang"
    if re.fullmatch(r'\d{4}', node_lower):
        return "Nam"

    places = ['huế', 'việt nam', 'pháp quốc', 'hưng hóa', 'đại nam', 'hà nội', 'sài gòn']
    if node_lower in places:
        return "DiaDiem"

    orgs = ['sứ học', 'nhà nguyễn', 'hội', 'quân đội']
    for org in orgs:
        if org in node_lower:
            return "ToChuc"

    return "NhanVat"


def main():
    nodes_dict = {}
    edges_list = []

    print("Bắt đầu xử lý tệp JSON và thu thập dữ liệu Infobox...")

    try:
        with open(JSON_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy tệp {JSON_FILE}")
        return
    if not isinstance(data, list):
        print(f"Lỗi: Tệp {JSON_FILE} không chứa một danh sách (list).")
        return

    for item in data:
        source_title = item.get('title')
        if not source_title:
            continue

        print(f"Đang xử lý: {source_title}")

        if source_title not in nodes_dict:
            nodes_dict[source_title] = "NhanVat"

        infobox = get_infobox_data(source_title)
        if infobox:
            for key, value in infobox.items():
                if key in RELATIONSHIP_MAP:
                    relationship_type, target_label = RELATIONSHIP_MAP[key]
                    target_title = re.sub(r'\[.*?\]', '', value).strip()

                    if not target_title:
                        continue

                    if target_title not in nodes_dict:
                        nodes_dict[target_title] = target_label

                    edges_list.append({
                        "sourceId": source_title,
                        "targetId": target_title,
                        "type": relationship_type
                    })

        links = item.get('links', [])
        if links:
            for link_title in links:
                if not link_title or link_title == source_title:
                    continue

                target_label = classify_node(link_title)
                if link_title not in nodes_dict:
                    nodes_dict[link_title] = target_label

                edges_list.append({
                    "sourceId": source_title,
                    "targetId": link_title,
                    "type": "LIEN_QUAN_TOI"
                })

    print("\nXử lý hoàn tất. Bắt đầu ghi ra tệp CSV...")

    try:
        NODES_CSV.parent.mkdir(parents=True, exist_ok=True)
        with open(NODES_CSV, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["nodeId", "label"])
            for node_id, label in nodes_dict.items():
                writer.writerow([node_id, label])
        print(f"Đã ghi {len(nodes_dict)} nodes vào {NODES_CSV}")
    except IOError as e:
        print(f"Lỗi khi ghi tệp {NODES_CSV}: {e}")

    try:
        if edges_list:
            with open(EDGES_CSV, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=edges_list[0].keys())
                writer.writeheader()
                writer.writerows(edges_list)
            print(f"Đã ghi {len(edges_list)} edges vào {EDGES_CSV}")
        else:
            print("Không có edges nào để ghi.")
    except IOError as e:
        print(f"Lỗi khi ghi tệp {EDGES_CSV}: {e}")

    print("\nHoàn thành! Bạn đã có 2 tệp 'nodes.csv' và 'edges.csv' với nhãn đúng.")


if __name__ == "__main__":
    main()

