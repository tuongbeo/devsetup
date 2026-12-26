# Quy tắc cho subagent (devsetup)
- Code theo TDD: test fail trước, rồi mới viết code. ponytail và TDD lệch nhau về test thì theo TDD.
- Làm trên nhánh được giao. Bạn không push, không tạo hay merge PR; phiên chính lo review và push.
- Không deploy, restart, migrate hay xoá dữ liệu. Ngoại lệ: database test do chính phiên này tạo, trỏ tới localhost hoặc một file. Không ghi secret vào file.
