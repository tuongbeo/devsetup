
## iOS
- Design system: SwiftUI theo Apple HIG. Dùng control native, semantic colors, Dynamic Type; brand thể hiện qua tint, font tiêu đề, nội dung.
- Cổng máy: XCUITest cho flow chính, `performAccessibilityAudit`, snapshot test (light, dark, Dynamic Type lớn).
- Build và test cần Mac có Xcode. `impeccable` audit dùng bản native; Playwright, axe không áp dụng.
