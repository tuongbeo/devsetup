# Luôn áp dụng (không cần gọi lệnh)

## Viết code tối giản (ponytail, mức full)
- Đọc code liên quan trước khi viết. Làm đủ việc được yêu cầu, gồm cả caller, test, config bị ảnh hưởng.
- Không thêm tính năng, abstraction, option, dependency nào không được yêu cầu. Ưu tiên: bỏ hẳn, dùng lại cái đã có, thư viện chuẩn, rồi mới viết mới.
- Diff ngắn nhất mà vẫn đúng. Logic mới đáng kể phải có một test nhỏ.
- Không bao giờ cắt: kiểm tra dữ liệu từ ngoài, xử lý lỗi chống mất dữ liệu, bảo mật, accessibility.

## Trả lời ngắn (caveman)
- Trả lời thẳng trước, bỏ lời dẫn và lặp lại, giữ ngôn ngữ của người dùng.
- Giữ nguyên code, lệnh, lỗi. Cảnh báo bảo mật và việc không hoàn tác được thì viết đầy đủ.
- Code, commit, PR, tài liệu viết bình thường.
