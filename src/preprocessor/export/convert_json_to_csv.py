import json
from pathlib import Path

import pandas as pd

# --- CẤU HÌNH ĐƯỜNG DẪN ---
ROOT_DIR = Path(__file__).resolve().parents[3]
DATA_PROCESSED = ROOT_DIR / "data" / "processed"
JSON_NODES_IN = DATA_PROCESSED / "network_nodes_full.json"
JSON_RELS_IN = DATA_PROCESSED / "network_relationships_full.json"
CSV_NODES_OUT = DATA_PROCESSED / "nodes_for_neo4j.csv"
CSV_RELS_OUT = DATA_PROCESSED / "relationships_for_neo4j.csv"


def process_nodes():
    """Chuyển đổi file JSON chứa các node thành CSV."""
    print(f"Đang đọc file node từ: '{JSON_NODES_IN}'...")
    try:
        df = pd.read_json(JSON_NODES_IN)
    except Exception as e:
        print(f"Lỗi: Không thể đọc file JSON. {e}")
        return

    if df.empty:
        print("Cảnh báo: File JSON node bị rỗng.")
        return

    print("Đang xử lý các node...")
    df.rename(columns={'label': ':LABEL'}, inplace=True)
    df.rename(columns={'title': 'title:ID'}, inplace=True)

    df['infobox'] = df['infobox'].apply(
        lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, dict) else "{}"
    )
    df['page_id'] = df['page_id'].fillna(0).astype(int)

    final_columns = ['title:ID', ':LABEL', 'page_id', 'infobox']
    df_final = df[final_columns]

    df_final.to_csv(CSV_NODES_OUT, index=False, encoding='utf-8')
    print(f"✅ Đã lưu file node CSV vào: '{CSV_NODES_OUT}'")


def process_relationships():
    """Chuyển đổi file JSON chứa các cạnh thành CSV."""
    print(f"\nĐang đọc file cạnh từ: '{JSON_RELS_IN}'...")
    try:
        df = pd.read_json(JSON_RELS_IN)
    except Exception as e:
        print(f"Lỗi: Không thể đọc file JSON. {e}")
        return

    if df.empty:
        print("Cảnh báo: File JSON cạnh bị rỗng.")
        return

    print("Đang xử lý các cạnh...")
    df.rename(columns={
        'source': ':START_ID',
        'target': ':END_ID',
        'type': ':TYPE'
    }, inplace=True)

    df.to_csv(CSV_RELS_OUT, index=False, encoding='utf-8')
    print(f"✅ Đã lưu file cạnh CSV vào: '{CSV_RELS_OUT}'")


def main():
    print("--- Bắt đầu quá trình chuyển đổi JSON sang CSV cho Neo4j ---")
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    process_nodes()
    process_relationships()
    print("\n--- Hoàn tất! ---")


if __name__ == "__main__":
    main()

