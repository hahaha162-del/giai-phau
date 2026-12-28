import json
import os
import re

IMAGES_DIR = "images"
BACKUP_JSON = "data_backup.json"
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


def collect_new_images():
    imgs = []
    if not os.path.isdir(IMAGES_DIR):
        return imgs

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
            imgs.append((rel_path, f"{group_name} - {page_name}"))
    return imgs


def main():
    new_images = collect_new_images()
    if not new_images:
        print(f"Không tìm thấy ảnh nào trong '{IMAGES_DIR}/'.")
        return

    if not os.path.exists(BACKUP_JSON):
        print(f"Không tìm thấy '{BACKUP_JSON}'.")
        return

    with open(BACKUP_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    pages = data.get("pages", [])
    print(f"Đọc được {len(pages)} trang cũ và {len(new_images)} ảnh Netter mới.")

    updated_pages = []
    for idx, (rel_path, title) in enumerate(new_images):
        if idx < len(pages):
            page = dict(pages[idx])
            # Cập nhật TẤT CẢ các trường chứa đường dẫn ảnh (cả ảnh nhỏ lẫn ảnh lớn)
            for k, v in list(page.items()):
                if k in ("id", "name", "title"):
                    continue
                if isinstance(v, str) and (
                    "images/" in v
                    or "data:image" in v
                    or v.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
                ):
                    page[k] = rel_path
            if "name" in page:
                page["name"] = title
            elif "title" in page:
                page["title"] = title
            updated_pages.append(page)
        else:
            updated_pages.append({
                "id": f"netter-{idx + 1}",
                "name": title,
                "imageData": rel_path,
                "thumbDataUrl": rel_path,
                "masks": []
            })

    data["pages"] = updated_pages

    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"✅ Hoàn tất! Đã ghi {len(updated_pages)} trang chuẩn CheChuThich vào '{OUTPUT_JSON}'.")


if __name__ == "__main__":
    main()