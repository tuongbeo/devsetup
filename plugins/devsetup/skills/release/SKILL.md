---
name: release
description: Đưa bản đã nghiệm thu trên develop tới người dùng (merge vào nhánh mặc định, deploy hoặc đóng gói app)
disable-model-invocation: true
---

# Release

Chưa có nhánh `develop` hoặc không có gì mới so với nhánh mặc định: nói rõ rồi dừng.

## Kiểm trước
1. `git fetch --prune`, checkout `develop` đã cập nhật.
2. Chạy toàn bộ test; CI của `develop` phải xanh.
3. Sản phẩm có giao diện: làm "Giai đoạn 3" của quy trình giao diện. Còn lỗi P0 hoặc P1 thì dừng.
4. MVP còn `Nghiệm thu: chưa` hoặc mục `[!]` thì nêu ra.

## PR release
1. Review diff theo quy tắc của devsetup, đánh dấu bằng `review-gate.py mark`.
2. Tạo PR `develop` → nhánh mặc định, gồm: version đề xuất, thay đổi cho người dùng, migration và dữ liệu bị ảnh
   hưởng, lệnh deploy lấy từ `docs/architecture.md`, cách rollback từng bước.
3. **Dừng.** Chỉ merge và deploy khi người dùng đồng ý trong chat, sau khi đã thấy danh sách trên.
   Chưa có lệnh deploy trong `docs/architecture.md` thì hỏi, không tự chọn nơi deploy.

## Sau khi được đồng ý
1. Merge PR bằng merge commit, tạo tag bằng `gh release create` (không `git push --tags`), deploy đúng lệnh đã nêu.
2. Kiểm bản đang chạy. Hỏng thì báo ngay kèm cách rollback, không tự rollback dữ liệu.
3. iOS, Android: tạo bản build (`.ipa`; `.apk` để cài thử, `.aab` để lên Play). Tài khoản store, signing, test kín
   và nút phát hành là việc của người dùng: hướng dẫn từng bước. Môi trường không build được (iOS cần Mac có Xcode)
   thì ghi rõ là chưa build.
4. Ghi version và ngày vào `docs/decisions.md` trên một nhánh và PR vào `develop`.
