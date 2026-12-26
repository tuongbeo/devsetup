
## Web (website, landing page, admin)
- Design system: shadcn/ui và Tailwind. Thêm component bằng `npx shadcn add`; admin dùng Data Table và Chart của shadcn.
- Không dùng thẻ `button`, `input`, `select`, `textarea`, `dialog` thô ngoài thư mục component nền; chặn bằng ESLint `no-restricted-syntax`.
- Cổng máy: test flow chính bằng Playwright, axe (0 lỗi serious hoặc critical), screenshot `toHaveScreenshot` ở 390, 768, 1440, không lỗi console.
- Trước release: review thêm theo [Web Interface Guidelines](https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/434b7f91364665f2f733b310ec54809bf8f37937/command.md).
