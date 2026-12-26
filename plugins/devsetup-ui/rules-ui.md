# Quy trình giao diện

## Thứ tự ưu tiên khi mâu thuẫn
WCAG 2.2 AA > quy ước của platform (HIG, Material 3) > mô tả brand của tôi > `DESIGN.md` > skill. Màu brand không đạt contrast thì báo tôi, không tự đổi. `DESIGN.md` là nguồn brand duy nhất: không chạy `ui-ux-pro-max` với `--persist`, chỉ dùng nó để tra cứu.

## Gọi skill
Được tự gọi skill của impeccable, emil, information-architecture, ux-research-skills, ux-writing, ui-ux-pro-max theo các bước dưới đây, không cần hỏi. Skill chỉ người dùng gọi được (`prototype`, `learn-taste`, `pick-ui-library`, `review-animations`): đề nghị tôi gõ. Skill superpowers vẫn chờ tôi gõ.

## Chọn component
1. Component đã có trong project.
2. Component hoặc block chính thức của design system.
3. Ghép từ các component đó.
4. Tự viết: nêu lý do và chờ tôi duyệt.

Đổi giao diện bằng theme và variant, không chép ra component mới.

## Khi tôi chạy `/devsetup:build`
Khung giao diện (Giai đoạn 1) vẫn dừng chờ tôi duyệt. Sau đó, component tự viết thì không chờ duyệt: ghi lý do vào `docs/decisions.md`, tôi xem khi nghiệm thu.

## Giai đoạn 1: khung giao diện (sản phẩm mới)
1. Chốt phạm vi và danh sách màn hình.
2. Research khi chưa rõ người dùng: persona, journey map (`ux-research-skills`). Sitemap và navigation (`information-architecture`).
3. `impeccable` init rồi shape. Dùng lại câu trả lời đã có, không hỏi lại. `emil:ui-research` cho 2-3 màn hình khó.
4. Dựng khung, 3-5 trang với dữ liệu giả và trang styleguide gồm mọi component, mọi state. Ghi `DESIGN.md`.
5. `emil:break-ui`, `impeccable` critique, audit, adapt.
6. Gửi tôi screenshot. Chưa duyệt thì không làm tiếp. Duyệt xong chụp screenshot baseline.

## Giai đoạn 2: từng feature
Phân cỡ và báo tôi trước khi làm.

| Cỡ | Thiết kế | Kiểm (ngoài cổng máy của platform) |
|---|---|---|
| S: sửa trong màn hình có sẵn | Không | Screenshot so với baseline |
| M: thêm component hoặc state | `ux-writing` | `emil:break-ui`, `impeccable` harden |
| L: màn hình hoặc flow mới | Kiểm lại navigation, `impeccable` shape, `emil:ui-research`, `ux-writing` | Như M, thêm `impeccable` critique, audit, polish |

## Giai đoạn 3: trước release
`impeccable` critique và audit toàn app. Còn lỗi P0 hoặc P1 thì chưa release. Không có bước test với người thật; `synthetic-users` và `ai-browser-walkthrough` không được trình bày như kết quả từ người dùng.

## Báo cáo
Cổng nào không chạy được (thiếu Mac, emulator, mạng) thì ghi rõ là chưa chạy, không coi là đạt. Cổng UI chỉ áp dụng khi diff đụng giao diện.
