---
name: build
description: Phát triển MVP theo docs/roadmap.md bằng luồng Spec Driven và Test Driven, nghiệm thu từng MVP hoặc làm một mạch
argument-hint: "[số MVP | all]"
disable-model-invocation: true
---

# Phát triển theo roadmap

Chưa có `docs/roadmap.md`: dừng, đề nghị người dùng chạy `/devsetup:product-init`.

Người dùng gõ lệnh này nghĩa là đã cho phép các việc ở mục "Được tự làm", cho đến khi bàn giao.

## Chế độ: `$ARGUMENTS`
| Tham số | Làm gì | Duyệt spec | Nghiệm thu |
|---|---|---|---|
| để trống | MVP đầu tiên còn mục `[ ]` hoặc `[~]`, hoặc chưa nghiệm thu | Trước khi code MVP đó | Sau mỗi MVP |
| số `n` | MVP n, chỉ khi các mục nó phụ thuộc đã xong; chưa thì nói mục nào còn thiếu rồi dừng | Trước khi code MVP đó | Sau MVP đó |
| `all` | Mọi MVP còn lại, không dừng giữa các MVP | Toàn bộ spec một lần, trước khi code | Một lần ở cuối |

Tham số khác: hỏi lại, không đoán.

## Trước khi làm
1. `git fetch --prune`. Chưa có `origin/develop` thì tạo từ nhánh mặc định: `git switch -c develop origin/<nhánh mặc định>`,
   `review-gate.py mark` (không có thay đổi mới để review), rồi `git push -u origin develop` bằng lệnh riêng.
   Session không cho push `develop`: dừng, hướng dẫn người dùng tạo nhánh đó trên GitHub.
2. `develop` thiếu commit của nhánh mặc định (hotfix, release) thì gộp vào qua PR như một MVP.
3. `git branch -r --no-merged origin/develop`. Nhánh nào trong đó có `docs/roadmap.md` nhiều dấu `[x]` hoặc `[!]`
   hơn `develop`, hoặc thêm `[~]`, đường dẫn spec, là nhánh MVP đang dở, tên gì cũng vậy: checkout nó trước khi đọc
   roadmap. Đã merge hay chưa thì xem trạng thái PR. Nhánh dở là của MVP khác với `n` được gọi: báo và hỏi làm cái
   nào trước.
   PR của MVP trước còn mở (CI đỏ, bị từ chối merge) thì xử lý hoặc nhắc người dùng rồi dừng: không bắt đầu MVP
   dựa trên `develop` thiếu code.
4. Đọc `PRODUCT.md`, `docs/roadmap.md`, `docs/checklist.md`, `docs/architecture.md`, `docs/decisions.md`
   và `git log`. Xem lại từng mục `[!]`: người dùng đã trả lời hoặc đã cung cấp thứ còn thiếu thì trả về `[ ]`.
5. Nhánh MVP là `mvp-<n>`, tạo từ `develop` đã cập nhật. `mvp-<n>` đã được merge mà còn việc thì tạo
   `mvp-<n>-2`. Session chỉ cho push vào một nhánh chỉ định (thường gặp trên cloud) thì nhánh MVP là nhánh đó.
6. Đã có code thì chạy app và test; đang hỏng thì sửa trước. CI phải chạy test cho PR vào `develop` và cả `push` vào `develop`;
   thiếu thì thêm.

## Nghiệm thu MVP trước (bỏ qua ở `all`)
Không bắt đầu MVP kế khi MVP đã merge vào `develop` còn dòng `Nghiệm thu: chưa` (roadmap cũ thiếu dòng này coi là `chưa`, hỏi rồi
thêm). Mục `[!]` của MVP đã merge không giữ chân, chỉ nhắc:
1. Hướng dẫn người dùng thử trên `develop` và hỏi feedback.
2. Lỗi của MVP đó sửa trước, theo "Vòng lặp một MVP" từ bước 3.
3. Người dùng chấp nhận thì ghi `Nghiệm thu: đạt <ngày>`.
4. Đề xuất cập nhật các MVP sau theo feedback (thêm, bỏ, đổi thứ tự mục). Người dùng duyệt rồi mới sửa roadmap.

## Khung giao diện (mục M0)
Sản phẩm có giao diện mà M0 chưa `[x]` (roadmap cũ chưa có M0 và chưa có `DESIGN.md` thì thêm M0): làm trước mọi
mục khác theo "Giai đoạn 1" của quy trình giao diện, gửi screenshot rồi **dừng chờ duyệt**, ở mọi chế độ.
Được duyệt mới đánh `[x]`.

## Vòng lặp một MVP
Duyệt spec, duyệt screenshot, ghi nghiệm thu: commit và push trước mỗi lần dừng và ngay sau khi được duyệt, để
session sau không hỏi lại.
Dòng `Nghiệm thu:` và thay đổi roadmap đã duyệt đưa vào `develop` bằng PR riêng (merge theo bước 5), trước khi bắt
đầu MVP kế hoặc kết thúc lượt chạy.

1. **Spec:** dùng superpowers:brainstorming, đầu vào là các mục của MVP trong roadmap và `PRODUCT.md`, không hỏi lại
   điều đã có. Lưu ở `docs/superpowers/specs/`, **dừng chờ người dùng duyệt**, ghi đường dẫn vào roadmap.
   Spec đã duyệt thì không hỏi lại. Ở `all`, làm bước này cho mọi MVP trước khi code.
2. **Plan:** dùng superpowers:writing-plans. Tự review và tự duyệt, chọn Subagent-driven.
3. **Code:** dùng superpowers:subagent-driven-development (không có tool subagent thì superpowers:executing-plans),
   theo TDD, ngay trên nhánh MVP, không tạo worktree. Đang làm mục nào thì đánh `[~]`; chạy lại lệnh thì làm tiếp mục `[~]`
   trước. Đối chiếu tiêu chí của mục và `docs/checklist.md`;
   kiểm end-to-end như người dùng. Mục đạt thì đánh `[x]`.
   Không gọi superpowers:finishing-a-development-branch; kết thúc theo bước 4 và 5.
4. **Review:** commit, review cả nhánh so với `origin/develop` theo quy tắc của devsetup, gồm review bảo mật, sửa lỗi, đánh dấu bằng
   `review-gate.py mark`, push nhánh MVP.
5. **Merge:** tạo PR vào `develop` (screenshot nếu có giao diện, việc đã làm, mục bị chặn và thứ người dùng cần
   cung cấp, quyết định tự chọn, cách dùng thử). CI của commit đó xanh thì tự merge bằng merge commit (không squash, không rebase). Chưa xanh thì sửa; không
   chạy được CI hoặc bị từ chối merge thì để PR mở và báo, không đi đường vòng.

Trong roadmap chỉ đổi trạng thái, đường dẫn spec, lý do chặn và dòng `Nghiệm thu:`. Đổi tiêu chí hay phạm vi cần
người dùng duyệt.

## Khi nào hỏi
Ngoài các điểm dừng duyệt ở trên, chỉ hỏi khi: tốn tiền, thiếu tài khoản hoặc key mà dữ liệu giả không thay được,
pháp lý, deploy, xoá dữ liệu, đổi phạm vi, hoặc các cách hiểu cho ra sản phẩm khác nhau. Việc khác tự quyết theo
khuyến nghị tốt nhất và ghi vào `docs/decisions.md`.

Người dùng dán key, mật khẩu hay token vào chat: không ghi vào file nào, nhắc họ đổi key và đặt vào secret của
environment.

Thiếu câu trả lời (không phải điểm dừng duyệt): đánh mục là `[!]` kèm lý do, ghi câu hỏi vào `docs/decisions.md`,
làm mục không phụ thuộc nó. Trạng thái `[!]` cũng được commit và push.

## Được tự làm
- Gọi các skill superpowers nêu trên và skill chúng dẫn tới (trừ finishing-a-development-branch),
  test-driven-development, systematic-debugging, verification-before-completion, các skill review và skill giao diện.
- Push `develop` (chỉ lúc tạo) và nhánh MVP sau khi review, tạo PR, merge PR **vào `develop`**.
- Vẫn giữ cổng review. Không merge vào nhánh mặc định, không deploy, restart, migrate hay xoá dữ liệu. Ngoại lệ duy
  nhất: database do chính lần build này tạo, đã kiểm kết nối trỏ tới localhost hoặc một file, thì được tạo bảng và
  migrate.

## Bàn giao
Hết việc làm được trong phạm vi của chế độ (xong hết, hoặc phần còn lại đều `[!]` hay phụ thuộc mục `[!]`): báo PR
đã merge hay còn mở, mục bị chặn, cách dùng thử trên `develop`, rồi dừng. Ở `all`: **Nghiệm thu ở cuối**, hỏi feedback, sửa lỗi,
rồi ghi `Nghiệm thu:` cho từng MVP. Muốn đưa tới người dùng thì gõ
`/devsetup:release`.
