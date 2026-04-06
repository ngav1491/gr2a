# Hướng dẫn phát triển i18n cho Grok2API

## Kiến trúc

Hệ thống i18n là một module một tệp, không phụ thuộc (`i18n.js`) và sẽ:

1. **Phát hiện** ngôn ngữ của người dùng: tham số URL `?lang=` > `localStorage` > `navigator.language` của trình duyệt > giá trị dự phòng (`vi`)
2. **Tải** file JSON ngôn ngữ phù hợp (`/static/i18n/locales/{lang}.json`)
3. **Áp dụng** bản dịch vào DOM thông qua các thuộc tính `data-i18n-*`
4. **Cung cấp** hàm toàn cục `t(key, params)` cho các chuỗi được tạo trong JS

Script tự khởi tạo khi DOM sẵn sàng. Không có import/export; nó gán `window.I18n` và `window.t`.

## Cấu trúc tệp

```
app/static/i18n/
  i18n.js                  # Module cot loi (IIFE, ~110 dong)
  locales/
    vi.json                # Tiếng Việt (ngôn ngữ mặc định)
    zh.json                # Nguồn locale tiếng Trung
    en.json                # Tiếng Anh
  README.md                # Tệp này
```

Mỗi trang HTML đều nạp script này trước JS riêng của trang:

```html
<script src="/static/i18n/i18n.js"></script>
<script src="/static/public/js/chat.js"></script>
```

## Quy ước key bản dịch

Các key sử dụng **dot-notation** với namespace hai tầng: `{page}.{name}`

| Namespace | Phạm vi |
|-----------|-------|
| `common`  | Chuỗi dùng chung (lưu, hủy, đang tải, lỗi) |
| `nav`     | Liên kết điều hướng và nhãn trên header |
| `login`   | Trang đăng nhập (admin + public) |
| `config`  | Trang cấu hình admin |
| `token`   | Trang quản lý token |
| `cache`   | Trang quản lý cache |
| `chat`    | Trang chat |
| `imagine` | Trang tạo ảnh |
| `video`   | Trang tạo video |
| `voice`   | Trang voice/LiveKit |

Mẫu đặt tên:
- `page.pageTitle` — the browser tab `<title>`
- `page.title` / `page.subtitle` — tiêu đề / phụ đề
- `page.placeholder` — placeholder cho ô nhập chính
- `common.{verb}Failed` / `common.{verb}Error` — thông báo lỗi
- `page.confirm{Action}` — nội dung hộp thoại xác nhận

## Dịch một phần tử HTML tĩnh

Thêm một trong các thuộc tính sau vào phần tử HTML:

### `data-i18n` — đặt `textContent`

```html
<h2 data-i18n="chat.title">Chat trò chuyện</h2>
```

### `data-i18n-placeholder` — đặt `placeholder`

```html
<textarea data-i18n-placeholder="chat.placeholder" placeholder="Hỏi bất cứ điều gì"></textarea>
```

### `data-i18n-title` — đặt `title` (tooltip)

```html
<button data-i18n-title="chat.send" title="Gửi">▶</button>
```

### `data-i18n-aria-label` — đặt `aria-label`

```html
<button data-i18n-aria-label="chat.send" aria-label="Gửi">▶</button>
```

### `data-i18n-html` — đặt `innerHTML` (có sẵn nhưng hiện không dùng)

```html
<span data-i18n-html="chat.richContent"></span>
```

> Chỉ dùng khi chuỗi bản dịch có chứa HTML. Ưu tiên `data-i18n` cho văn bản thường để tránh rủi ro XSS.

> Giữ nội dung/thuộc tính mặc định của phần tử đồng bộ với ngôn ngữ tác giả chính của trang để trang vẫn hiển thị đúng trước khi bản dịch được tải. Đối với trang mới hoặc trang được cập nhật, ưu tiên fallback inline bằng tiếng Việt.

## Dịch chuỗi động trong JS

Sử dụng hàm toàn cục `t(key, params?)`:

```js
showToast(t('cache.clearSuccess', { size: data.result.size_mb }), 'success');
```

Đối tượng `params` sẽ thay thế các placeholder `{var}` trong chuỗi locale:

```json
{ "clearSuccess": "Cleared successfully, freed {size} MB" }
```

### Mẫu guard cho module dùng chung

Mã dùng chung (ví dụ `toast.js`, `admin-auth.js`) có thể chạy trước khi `i18n.js` được tải. Guard bằng `typeof t`:

```js
const label = typeof t === 'function' ? t('common.notice') : 'Thông báo';
```

## Dịch HTML được chèn động

Khi HTML được chèn vào lúc runtime (ví dụ tải header fragment), hãy gọi `I18n.applyToDOM(container)` sau khi chèn:

```js
container.innerHTML = await res.text();

if (window.I18n) {
  I18n.applyToDOM(container);
}
```

Hàm này sẽ quét container tìm các thuộc tính `data-i18n-*` và áp dụng bản dịch. Văn bản của nút chuyển ngôn ngữ được đặt riêng vì nó không phải translation key:

```js
var toggle = container.querySelector('#lang-toggle');
if (toggle) {
  var labels = { vi: 'ZH', zh: 'EN', en: 'VI' };
  toggle.textContent = labels[I18n.getLang()] || 'EN';
}
```

## Tham chiếu API

| Method | Mô tả |
|--------|-------------|
| `t(key, params?)` | Dịch một key. Nếu không tìm thấy thì trả về chính key đó. |
| `I18n.applyToDOM(root?)` | Quét `root` (mặc định: `document`) tìm `data-i18n-*` và áp dụng bản dịch. |
| `I18n.setLang(lang)` | Đặt ngôn ngữ, lưu vào `localStorage`, cập nhật tham số URL `?lang=` và tải lại trang. |
| `I18n.toggleLang()` | Chuyển vòng qua `vi`, `zh`, `en`, sau đó tải lại trang. |
| `I18n.getLang()` | Trả về mã ngôn ngữ hiện tại (`'vi'`, `'zh'` hoặc `'en'`). |
| `I18n.onReady(cb)` | Chạy `cb` sau khi bản dịch được tải. Nếu đã sẵn sàng thì chạy ngay. |

## Cách thêm ngôn ngữ mới

1. Tạo `app/static/i18n/locales/{code}.json` — copy `vi.json` hoặc `en.json` làm mẫu
2. Dịch tất cả key (545+ key trên 10 namespace)
3. Trong `i18n.js`, thêm mã ngôn ngữ vào mảng `SUPPORTED`:
   ```js
   var SUPPORTED = ['vi', 'zh', 'en', 'ja'];
   ```
4. Sắp xếp lại mảng `SUPPORTED` nếu bạn muốn thứ tự xoay mặc định khác với `vi -> zh -> en`
5. Cập nhật logic nút `#lang-toggle` trong `header.js` / `public-header.js` nếu UI cần nhãn ngôn ngữ tiếp theo khác

## Cách thêm trang mới

Checklist:

- [ ] Thêm namespace mới trong `vi.json`, `zh.json` và `en.json` (ví dụ `"mypage": { ... }`)
- [ ] Trong HTML: thêm `<script src="/static/i18n/i18n.js"></script>` trước JS của trang
- [ ] Trong HTML: thêm `data-i18n` / `data-i18n-placeholder` / `data-i18n-title` cho tất cả phần tử hiển thị với người dùng
- [ ] Trong JS: dùng `t('mypage.keyName')` cho mọi chuỗi được tạo trong code
- [ ] Nếu chèn HTML động: gọi `I18n.applyToDOM(container)` sau khi chèn
- [ ] Nếu trang được tải trước `i18n.js`: dùng guard `typeof t === 'function'`

## Các mẫu phổ biến

### Nút có icon + văn bản đã dịch

```html
<button class="btn" type="button">
  <svg>...</svg>
  <span data-i18n="voice.startSession">Bắt đầu phiên</span>
</button>
```

Bọc văn bản trong `<span>` để giữ nguyên icon.

### Option của select được dịch bằng JS

```js
const option = document.createElement('option');
option.value = 'value';
option.textContent = t('voice.optionLabel');
select.appendChild(option);
```

### Nội suy cho giá trị động

```js
// Locale: "lastClear": "Last cleared: {time}"
setText(el, t('cache.lastClear', { time: timeText }));
```

### Dòng bảng có chuỗi đã dịch inline

```js
body.innerHTML = `<tr><td colspan="5">${t('common.loading')}</td></tr>`;
```

## Lưu ý để tránh lỗi

1. **Thứ tự script rất quan trọng.** `i18n.js` phải được nạp trước JS của trang nếu JS của trang gọi `t()` ở top level. Nếu không, hãy dùng guard `typeof t === 'function'`.

2. **`t()` trả về key khi không tìm thấy.** Nếu bạn thấy key thuần như `chat.title` trong UI, key đó đang thiếu trong locale JSON hoặc bị viết sai.

3. **Giữ các file locale đồng bộ.** Mọi key trong `vi.json`, `zh.json` và `en.json` nên giống nhau. Key bị thiếu sẽ rơi về việc hiện chuỗi key gốc.

4. **`innerHTML` và `textContent`.** Chỉ dùng `data-i18n-html` khi chuỗi bản dịch có HTML. Với văn bản thường, luôn dùng `data-i18n` để tránh rủi ro XSS.

5. **Nội dung mặc định nên khớp với locale fallback được tác giả chọn.** Các trang cũ vẫn có thể còn fallback inline tiếng Trung, nhưng trang mới hoặc trang cập nhật nên ưu tiên tiếng Việt để bản render trước khi bản dịch được tải phù hợp với hướng Vietnamese-first. Trang có thể thoáng hiện fallback inline đó trước khi bản dịch tải xong, đây là chủ ý có chủ đích và giúp trang không bao giờ trống.

6. **`setLang()` cập nhật URL trước khi tải lại.** Chuyển ngôn ngữ không phải live update; nó lưu vào `localStorage`, ghi ngôn ngữ được chọn vào tham số `?lang=` rồi mới tải lại để đảm bảo cơ chế phát hiện luôn nhất quán.

7. **`applyToDOM()` là idempotent.** Có thể gọi an toàn nhiều lần trên cùng một container.

8. **Module dùng chung cần guard.** Các tệp trong `common/js/` (`toast`, `header`, `admin-auth`) có thể được nạp bởi các trang không nhúng `i18n.js`. Luôn guard các lời gọi `t()` trong mã dùng chung.
