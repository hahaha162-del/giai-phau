import json
import os
import re

IMAGES_DIR = "images"
OUTPUT_JSON = "data.json"

FOLDER_LABELS = {
    "phan_1_dau_va_co": "Phần 1: Đầu và cổ",
    "phan_2_lung_va_tuy_gai": "Phần 2: Lưng và tủy gai",
    "phan_3_nguc": "Phần 3: Ngực",
    "phan_4_bung": "Phần 4: Bụng",
    "phan_5_chau_hong_va_day_chau": "Phần 5: Chậu hông và đáy chậu",
    "phan_6_chi_tren": "Phần 6: Chi trên",
    "phan_7_chi_duoi": "Phần 7: Chi dưới",
}

VALID_EXT = {".jpg", ".jpeg", ".png", ".webp"}


def natural_key(name):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name)]


def main():
    items = []
    idx = 1

    if not os.path.isdir(IMAGES_DIR):
        print(f"Không tìm thấy thư mục '{IMAGES_DIR}/'.")
        return

    for folder in sorted(os.listdir(IMAGES_DIR)):
        folder_path = os.path.join(IMAGES_DIR, folder)
        if not os.path.isdir(folder_path):
            continue

        group_name = FOLDER_LABELS.get(folder, folder)
        files = [
            f for f in os.listdir(folder_path)
            if os.path.splitext(f)[1].lower() in VALID_EXT
        ]
        files.sort(key=natural_key)

        for filename in files:
            rel_path = f"{IMAGES_DIR}/{folder}/{filename}"
            page_name = os.path.splitext(filename)[0].replace("_", " ").title()
            items.append({
                "id": idx,
                "group": group_name,
                "title": f"{group_name} - {page_name}",
                "image": rel_path,
                "masks": []
            })
            idx += 1

    # Sao lưu data.json cũ nếu có
    if os.path.exists(OUTPUT_JSON):
        backup_name = "data_backup.json"
        if not os.path.exists(backup_name):
            os.rename(OUTPUT_JSON, backup_name)
            print(f"Đã sao lưu file cũ thành: {backup_name}")

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)

    print(f"✅ Hoàn tất! Đã ghi {len(items)} ảnh vào '{OUTPUT_JSON}'.")


if __name__ == "__main__":
    main()