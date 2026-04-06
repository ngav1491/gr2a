let apiKey = '';
let currentConfig = {};
let modelRoutingMeta = { models: [], pools: ['ssoBasic', 'ssoSuper'] };
let modelRoutingAssignments = {};
let modelRoutingDragId = '';
const byId = (id) => document.getElementById(id);
const NUMERIC_FIELDS = new Set([
  'timeout',
  'max_retry',
  'retry_backoff_base',
  'retry_backoff_factor',
  'retry_backoff_max',
  'retry_budget',
  'refresh_interval_hours',
  'super_refresh_interval_hours',
  'fail_threshold',
  'limit_mb',
  'save_delay_ms',
  'upload_concurrent',
  'upload_timeout',
  'download_concurrent',
  'download_timeout',
  'list_concurrent',
  'list_timeout',
  'list_batch_size',
  'delete_concurrent',
  'delete_timeout',
  'delete_batch_size',
  'reload_interval_sec',
  'stream_timeout',
  'final_timeout',
  'final_min_bytes',
  'medium_min_bytes',
  'concurrent',
  'batch_size'
]);

const LOCALE_MAP = {
  "app": {
    "label": "Cài đặt ứng dụng",
    "api_key": { title: "Khóa API", desc: "Token dùng để gọi dịch vụ Grok2API (không bắt buộc)." },
    "app_key": { title: "Mật khẩu quản trị", desc: "Mật khẩu đăng nhập trang quản trị Grok2API (bắt buộc)." },
    "public_enabled": { title: "Bật tính năng công khai", desc: "Bật hoặc tắt lối vào tính năng công khai (tắt thì không thể truy cập trang tính năng công khai)." },
    "public_key": { title: "Mật khẩu Public", desc: "Mật khẩu truy cập trang tính năng công khai (không bắt buộc)." },
    "app_url": { title: "Địa chỉ ứng dụng", desc: "URL truy cập bên ngoài của dịch vụ Grok2API hiện tại, dùng cho liên kết tệp." },
    "image_format": { title: "Định dạng ảnh", desc: "Định dạng ảnh tạo mặc định (`url` hoặc `base64`)." },
    "video_format": { title: "Định dạng video", desc: "Định dạng video tạo mặc định (`html` hoặc `url`, trong đó `url` là liên kết đã xử lý)." },
    "temporary": { title: "Hội thoại tạm thời", desc: "Có bật chế độ hội thoại tạm thời theo mặc định hay không." },
    "disable_memory": { title: "Tắt bộ nhớ", desc: "Có tắt tính năng ghi nhớ của Grok theo mặc định hay không." },
    "stream": { title: "Phản hồi luồng", desc: "Có bật đầu ra dạng luồng theo mặc định hay không." },
    "thinking": { title: "Chuỗi suy nghĩ", desc: "Có bật đầu ra chuỗi suy nghĩ theo mặc định hay không." },
    "dynamic_statsig": { title: "Dấu vân tay động", desc: "Có bật tạo dấu vân tay Statsig động theo mặc định hay không." },
    "filter_tags": { title: "Lọc thẻ", desc: "Thiết lập tự động lọc các thẻ đặc biệt trong phản hồi Grok." },
    "app_log_enabled": { title: "Nhật ký chạy ứng dụng", desc: "Kiểm soát việc ghi nhật ký chạy dịch vụ vào `logs/app_YYYY-MM-DD.log` để hỗ trợ chẩn đoán lỗi khởi động, lỗi API và sự cố hệ thống." },
    "chat_capture_enabled": { title: "Nhật ký bắt gói hội thoại", desc: "Kiểm soát việc ghi phản hồi gốc từ upstream của hội thoại vào tệp bắt gói để chẩn đoán nguồn ảnh, tệp đính kèm thẻ và các vấn đề liên quan đến kết quả tìm kiếm." },
    "chat_capture_file": { title: "Tệp bắt gói hội thoại", desc: "Đường dẫn ghi nhật ký bắt gói hội thoại; nên giữ trong thư mục `logs` để quản lý tập trung." }
  },


  "proxy": {
    "label": "Cấu hình proxy",
    "base_proxy_url": { title: "URL proxy cơ sở", desc: "Địa chỉ dịch vụ cơ sở dùng để proxy các yêu cầu tới trang Grok chính thức." },
    "asset_proxy_url": { title: "URL proxy tài nguyên", desc: "Địa chỉ dùng để proxy tài nguyên tĩnh (ảnh/video) từ trang Grok chính thức." },
    "enabled": { title: "Bật làm mới CF tự động", desc: "Sau khi bật, hệ thống sẽ tự động lấy `cf_clearance` qua FlareSolverr." },
    "flaresolverr_url": { title: "Địa chỉ FlareSolverr", desc: "Địa chỉ HTTP của dịch vụ FlareSolverr (ví dụ `http://flaresolverr:8191`)." },
    "refresh_interval": { title: "Khoảng làm mới (giây)", desc: "Khoảng thời gian tự động làm mới `cf_clearance`, khuyến nghị không thấp hơn 300 giây." },
    "timeout": { title: "Thời gian chờ thử thách (giây)", desc: "Thời gian tối đa chờ FlareSolverr giải thử thách CF." },
    "cf_clearance": { title: "CF Clearance", desc: "Cookie Cloudflare Clearance dùng để vượt qua xác minh chống bot. Khi bật làm mới tự động, hệ thống sẽ tự quản lý giá trị này." },
    "browser": { title: "Dấu vân tay trình duyệt", desc: "Mã dấu vân tay trình duyệt `curl_cffi` (ví dụ `chrome136`). Khi bật làm mới tự động, hệ thống sẽ tự quản lý giá trị này." },
    "user_agent": { title: "User-Agent", desc: "Chuỗi User-Agent của yêu cầu HTTP. Khi bật làm mới tự động, hệ thống sẽ tự quản lý giá trị này." }
  },


  "retry": {
    "label": "Chiến lược thử lại",
    "max_retry": { title: "Số lần thử lại tối đa", desc: "Số lần thử lại tối đa khi yêu cầu tới dịch vụ Grok thất bại." },
    "retry_status_codes": { title: "Mã trạng thái thử lại", desc: "Danh sách mã trạng thái HTTP sẽ kích hoạt thử lại." },
    "retry_backoff_base": { title: "Độ trễ backoff cơ sở", desc: "Độ trễ cơ sở của backoff khi thử lại (giây)." },
    "retry_backoff_factor": { title: "Hệ số backoff", desc: "Hệ số khuếch đại theo hàm mũ cho backoff khi thử lại." },
    "retry_backoff_max": { title: "Giới hạn backoff", desc: "Độ trễ tối đa cho một lần chờ thử lại (giây)." },
    "retry_budget": { title: "Ngân sách thử lại", desc: "Tổng thời gian thử lại tối đa cho một yêu cầu (giây)." }
  },


  "chat": {
    "label": "Cấu hình hội thoại",
    "concurrent": { title: "Giới hạn đồng thời", desc: "Giới hạn số yêu cầu đồng thời của API reverse." },
    "timeout": { title: "Thời gian chờ yêu cầu", desc: "Thời gian chờ của API reverse (giây)." },
    "stream_timeout": { title: "Thời gian chờ luồng rảnh", desc: "Thời gian chờ khi luồng không có dữ liệu (giây)." }
  },


  "video": {
    "label": "Cấu hình video",
    "concurrent": { title: "Giới hạn đồng thời", desc: "Giới hạn số yêu cầu đồng thời của API reverse." },
    "timeout": { title: "Thời gian chờ yêu cầu", desc: "Thời gian chờ của API reverse (giây)." },
    "stream_timeout": { title: "Thời gian chờ luồng rảnh", desc: "Thời gian chờ khi luồng không có dữ liệu (giây)." }
  },


  "image": {
    "label": "Cấu hình hình ảnh",
    "timeout": { title: "Thời gian chờ yêu cầu", desc: "Thời gian chờ của yêu cầu WebSocket (giây)." },
    "stream_timeout": { title: "Thời gian chờ luồng rảnh", desc: "Thời gian chờ khi luồng WebSocket không có dữ liệu (giây)." },
    "final_timeout": { title: "Thời gian chờ ảnh cuối", desc: "Số giây chờ ảnh cuối sau khi đã nhận được ảnh chất lượng trung bình." },
    "nsfw": { title: "Chế độ NSFW", desc: "Có bật NSFW cho yêu cầu WebSocket hay không." },
    "medium_min_bytes": { title: "Số byte tối thiểu cho ảnh trung bình", desc: "Số byte tối thiểu để coi là ảnh chất lượng trung bình." },
    "final_min_bytes": { title: "Số byte tối thiểu cho ảnh cuối", desc: "Số byte tối thiểu để coi là ảnh cuối (thường JPG > 100KB)." }
  },


  "asset": {
    "label": "Cấu hình tài sản",
    "upload_concurrent": { title: "Đồng thời tải lên", desc: "Số yêu cầu đồng thời tối đa cho API tải lên. Khuyến nghị 30." },
    "upload_timeout": { title: "Thời gian chờ tải lên", desc: "Thời gian chờ của API tải lên (giây). Khuyến nghị 60." },
    "download_concurrent": { title: "Đồng thời tải xuống", desc: "Số yêu cầu đồng thời tối đa cho API tải xuống. Khuyến nghị 30." },
    "download_timeout": { title: "Thời gian chờ tải xuống", desc: "Thời gian chờ của API tải xuống (giây). Khuyến nghị 60." },
    "list_concurrent": { title: "Đồng thời truy vấn", desc: "Số yêu cầu đồng thời tối đa cho API truy vấn tài sản. Khuyến nghị 10." },
    "list_timeout": { title: "Thời gian chờ truy vấn", desc: "Thời gian chờ của API truy vấn tài sản (giây). Khuyến nghị 60." },
    "list_batch_size": { title: "Kích thước lô truy vấn", desc: "Số lượng Token có thể xử lý trong một lần truy vấn. Khuyến nghị 10." },
    "delete_concurrent": { title: "Đồng thời xóa", desc: "Số yêu cầu đồng thời tối đa cho API xóa tài sản. Khuyến nghị 10." },
    "delete_timeout": { title: "Thời gian chờ xóa", desc: "Thời gian chờ của API xóa tài sản (giây). Khuyến nghị 60." },
    "delete_batch_size": { title: "Kích thước lô xóa", desc: "Số lượng Token có thể xử lý trong một lần xóa. Khuyến nghị 10." }
  },


  "voice": {
    "label": "Cấu hình thoại",
    "timeout": { title: "Thời gian chờ yêu cầu", desc: "Thời gian chờ của yêu cầu thoại (giây)." },
    "livekit_url": { title: "Địa chỉ LiveKit", desc: "Địa chỉ tín hiệu LiveKit được ưu tiên sử dụng; để trống thì dùng giá trị trả về từ upstream." },
    "livekit_urls": { title: "Danh sách địa chỉ LiveKit", desc: "Có thể cấu hình nhiều địa chỉ tín hiệu và sẽ lần lượt fallback theo thứ tự khi kết nối." },
    "signal_proxy_enabled": { title: "Proxy signal", desc: "Sau khi bật sẽ trả về địa chỉ proxy WebSocket cùng miền; thiết bị di động có thể ưu tiên thử trước." },
    "signal_proxy_url": { title: "Địa chỉ proxy", desc: "Địa chỉ tùy chỉnh cho proxy signal cùng miền; để trống sẽ tự tạo theo tên miền hiện tại." }
  },


  "token": {
    "label": "Quản lý pool Token",
    "auto_refresh": { title: "Làm mới tự động", desc: "Có bật cơ chế làm mới Token tự động hay không." },
    "refresh_interval_hours": { title: "Khoảng làm mới", desc: "Khoảng thời gian làm mới Token thường (giờ)." },
    "super_refresh_interval_hours": { title: "Khoảng làm mới Super", desc: "Khoảng thời gian làm mới Super Token (giờ)." },
    "fail_threshold": { title: "Ngưỡng thất bại", desc: "Một Token sẽ bị đánh dấu không khả dụng sau bao nhiêu lần thất bại liên tiếp." },
    "save_delay_ms": { title: "Độ trễ lưu", desc: "Độ trễ hợp nhất và ghi thay đổi Token (mili giây)." },
    "reload_interval_sec": { title: "Khoảng đồng bộ", desc: "Khoảng làm mới trạng thái Token trong môi trường nhiều worker (giây)." }
  },


  "model_routing": {
    "label": "Định tuyến pool mô hình",
    "model_pools": { title: "Ánh xạ mô hình sang pool Token", desc: "Chỉ định thủ công mỗi mô hình sẽ dùng pool Token nào. Giá trị hỗ trợ chuỗi hoặc mảng chuỗi, ví dụ {\"grok-4.20-expert\":\"ssoSuper\",\"grok-4.20-auto\":[\"ssoBasic\",\"ssoSuper\"]}." }
  },


  "cache": {
    "label": "Quản lý bộ nhớ đệm",
    "enable_auto_clean": { title: "Tự động dọn dẹp", desc: "Có bật dọn dẹp bộ nhớ đệm tự động hay không; sau khi bật sẽ tự thu hồi theo ngưỡng." },
    "limit_mb": { title: "Ngưỡng dọn dẹp", desc: "Ngưỡng kích thước bộ nhớ đệm (MB); vượt ngưỡng sẽ kích hoạt dọn dẹp." }
  },


  "nsfw": {
    "label": "Cấu hình NSFW",
    "concurrent": { title: "Giới hạn đồng thời", desc: "Giới hạn yêu cầu đồng thời khi bật NSFW hàng loạt. Khuyến nghị 10." },
    "batch_size": { title: "Kích thước lô", desc: "Số lượng xử lý trong mỗi lô khi bật NSFW hàng loạt. Khuyến nghị 50." },
    "timeout": { title: "Thời gian chờ yêu cầu", desc: "Thời gian chờ cho các yêu cầu liên quan đến bật NSFW (giây). Khuyến nghị 60." }
  },


  "usage": {
    "label": "Cấu hình Usage",
    "concurrent": { title: "Giới hạn đồng thời", desc: "Giới hạn yêu cầu đồng thời khi làm mới usage hàng loạt. Khuyến nghị 10." },
    "batch_size": { title: "Kích thước lô", desc: "Số lượng xử lý trong mỗi lô khi làm mới usage hàng loạt. Khuyến nghị 50." },
    "timeout": { title: "Thời gian chờ yêu cầu", desc: "Thời gian chờ của API truy vấn usage (giây). Khuyến nghị 60." }
  }
};

// Mô tả cho từng phần cấu hình (tuỳ chọn)
const SECTION_DESCRIPTIONS = {
  "proxy": "Cấu hình sai sẽ gây lỗi 403. IP dùng cho yêu cầu Grok đầu tiên của dịch vụ phải trùng với IP dùng để lấy CF Clearance; các thay đổi IP ở những yêu cầu sau của máy chủ sẽ không gây ra 403.",
  "model_routing": "Tại đây bạn có thể chỉ định thủ công pool Token ưu tiên cho từng mô hình. Những mô hình chưa cấu hình vẫn sẽ đi theo định tuyến mặc định của hệ thống."
};

// Các trường bị khoá theo liên động làm mới CF tự động (đều nằm trong phần `proxy`)
const CF_MANAGED_PROXY_KEYS = ['cf_clearance', 'browser', 'user_agent'];
const CF_REFRESH_SUB_KEYS = ['flaresolverr_url', 'refresh_interval', 'timeout'];

const SECTION_ORDER = new Map(Object.keys(LOCALE_MAP).map((key, index) => [key, index]));
const HIDDEN_CONFIG_KEYS = new Map([
  ['chat', new Set(['capture_enabled', 'capture_file'])],
]);

function getText(section, key) {
  if (LOCALE_MAP[section] && LOCALE_MAP[section][key]) {
    return LOCALE_MAP[section][key];
  }
  return {
    title: key.replace(/_/g, ' '),
    desc: 'Chưa có mô tả, vui lòng tham khảo tài liệu cấu hình.'
  };
}

function getSectionLabel(section) {
  return (LOCALE_MAP[section] && LOCALE_MAP[section].label) || `${section} cài đặt`;
}

function sortByOrder(keys, orderMap) {
  if (!orderMap) return keys;
  return keys.sort((a, b) => {
    const ia = orderMap.get(a);
    const ib = orderMap.get(b);
    if (ia !== undefined && ib !== undefined) return ia - ib;
    if (ia !== undefined) return -1;
    if (ib !== undefined) return 1;
    return 0;
  });
}

function setInputMeta(input, section, key) {
  input.dataset.section = section;
  input.dataset.key = key;
}

function createOption(value, text, selectedValue) {
  const option = document.createElement('option');
  option.value = value;
  option.text = text;
  if (selectedValue !== undefined && selectedValue === value) option.selected = true;
  return option;
}

function buildBooleanInput(section, key, val) {
  const label = document.createElement('label');
  label.className = 'relative inline-flex items-center cursor-pointer';

  const input = document.createElement('input');
  input.type = 'checkbox';
  input.checked = val;
  input.className = 'sr-only peer';
  setInputMeta(input, section, key);

  const slider = document.createElement('div');
  slider.className = "w-9 h-5 bg-[var(--accents-2)] peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-4 after:w-4 after:transition-all peer-checked:bg-black";

  label.appendChild(input);
  label.appendChild(slider);

  return { input, node: label };
}

function buildSelectInput(section, key, val, options) {
  const input = document.createElement('select');
  input.className = 'geist-input h-[34px]';
  setInputMeta(input, section, key);
  options.forEach(opt => {
    input.appendChild(createOption(opt.val, opt.text, val));
  });
  return { input, node: input };
}

function buildJsonInput(section, key, val) {
  const input = document.createElement('textarea');
  input.className = 'geist-input font-mono text-xs';
  input.rows = 4;
  input.value = JSON.stringify(val, null, 2);
  setInputMeta(input, section, key);
  input.dataset.type = 'json';
  return { input, node: input };
}

function buildTextInput(section, key, val) {
  const input = document.createElement('input');
  input.type = 'text';
  input.className = 'geist-input';
  input.value = val;
  setInputMeta(input, section, key);
  return { input, node: input };
}

function buildSecretInput(section, key, val) {
  const input = document.createElement('input');
  input.type = 'text';
  input.className = 'geist-input flex-1 h-[34px]';
  input.value = val;
  setInputMeta(input, section, key);

  const wrapper = document.createElement('div');
  wrapper.className = 'flex items-center gap-2';

  const genBtn = document.createElement('button');
  genBtn.className = 'flex-none w-[32px] h-[32px] flex items-center justify-center bg-black text-white rounded-md hover:opacity-80 transition-opacity';
  genBtn.type = 'button';
  genBtn.title = 'Tạo';
  genBtn.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-3-6.7"/><polyline points="21 3 21 9 15 9"/></svg>`;
  genBtn.onclick = () => {
    input.value = randomKey(16);
  };

  const copyBtn = document.createElement('button');
  copyBtn.className = 'flex-none w-[32px] h-[32px] flex items-center justify-center bg-black text-white rounded-md hover:opacity-80 transition-opacity';
  copyBtn.type = 'button';
  copyBtn.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>`;
  copyBtn.onclick = () => copyToClipboard(input.value, copyBtn);

  wrapper.appendChild(input);
  wrapper.appendChild(genBtn);
  wrapper.appendChild(copyBtn);

  return { input, node: wrapper };
}

function randomKey(len) {
  const chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
  const out = [];
  if (window.crypto && window.crypto.getRandomValues) {
    const buf = new Uint8Array(len);
    window.crypto.getRandomValues(buf);
    for (let i = 0; i < len; i++) {
      out.push(chars[buf[i] % chars.length]);
    }
    return out.join('');
  }
  for (let i = 0; i < len; i++) {
    out.push(chars[Math.floor(Math.random() * chars.length)]);
  }
  return out.join('');
}

async function init() {
  apiKey = await ensureAdminKey();
  if (apiKey === null) return;
  await loadModelRoutingMeta();
  loadData();
}

async function loadModelRoutingMeta() {
  try {
    const res = await fetch('/v1/admin/model-routing/meta', {
      headers: buildAuthHeaders(apiKey)
    });
    if (!res.ok) return;
    const data = await res.json();
    if (Array.isArray(data.models)) {
      modelRoutingMeta.models = data.models;
    }
    if (Array.isArray(data.pools) && data.pools.length) {
      modelRoutingMeta.pools = data.pools;
    }
  } catch (e) {
    console.warn('Không thể tải metadata định tuyến pool mô hình', e);
  }
}

async function loadData() {
  try {
    const res = await fetch('/v1/admin/config', {
      headers: buildAuthHeaders(apiKey)
    });
    if (res.ok) {
      currentConfig = await res.json();
      renderConfig(currentConfig);
    } else if (res.status === 401) {
      logout();
    }
  } catch (e) {
    showToast('Kết nối thất bại', 'error');
  }
}

function renderConfig(data) {
  const container = byId('config-container');
  if (!container) return;
  container.replaceChildren();

  const fragment = document.createDocumentFragment();
  const sections = sortByOrder(Object.keys(data), SECTION_ORDER);

  sections.forEach(section => {
    const items = data[section];
    const localeSection = LOCALE_MAP[section];
    const keyOrder = localeSection ? new Map(Object.keys(localeSection).map((k, i) => [k, i])) : null;

    const allKeys = sortByOrder(Object.keys(items), keyOrder);
    const hiddenKeys = HIDDEN_CONFIG_KEYS.get(section) || new Set();
    const visibleKeys = allKeys.filter(key => !(section === 'proxy' && key === 'cf_cookies') && !hiddenKeys.has(key));

    if (visibleKeys.length > 0) {
      const card = document.createElement('div');
      card.className = 'config-section';

      const header = document.createElement('div');
      header.innerHTML = `<div class="config-section-title">${getSectionLabel(section)}</div>`;

      if (section === 'proxy') {
        const actionRow = document.createElement('div');
        actionRow.className = 'config-section-actions';

        const refreshBtn = document.createElement('button');
        refreshBtn.type = 'button';
        refreshBtn.id = 'cf-refresh-btn';
        refreshBtn.className = 'geist-button-outline gap-2';
        refreshBtn.innerHTML = `
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 2v6h-6"></path>
            <path d="M3 12a9 9 0 0 1 15-6.7L21 8"></path>
            <path d="M3 22v-6h6"></path>
            <path d="M21 12a9 9 0 0 1-15 6.7L3 16"></path>
          </svg>
          Làm mới CF thủ công
        `;
        refreshBtn.addEventListener('click', manualRefreshCfClearance);
        actionRow.appendChild(refreshBtn);
        header.appendChild(actionRow);
      }

      // Thêm mô tả phần nếu có
      if (SECTION_DESCRIPTIONS[section]) {
        const descP = document.createElement('p');
        descP.className = 'text-[var(--accents-4)] text-sm mt-1 mb-4';
        descP.textContent = SECTION_DESCRIPTIONS[section];
        header.appendChild(descP);
      }
      
      card.appendChild(header);

      const grid = document.createElement('div');
      grid.className = 'config-grid';

      visibleKeys.forEach(key => {
        const fieldCard = buildFieldCard(section, key, items[key]);
        grid.appendChild(fieldCard);
      });

      card.appendChild(grid);
      if (section === 'app') {
        const footerActions = document.createElement('div');
        footerActions.className = 'config-footer-actions';
        const clearLogsBtn = document.createElement('button');
        clearLogsBtn.type = 'button';
        clearLogsBtn.id = 'clear-logs-btn';
        clearLogsBtn.className = 'geist-button-danger gap-2';
        clearLogsBtn.innerHTML = `
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M3 6h18"></path>
            <path d="M8 6V4h8v2"></path>
            <path d="M19 6l-1 14H6L5 6"></path>
            <path d="M10 11v6"></path>
            <path d="M14 11v6"></path>
          </svg>
          Xóa thư mục log
        `;
        clearLogsBtn.addEventListener('click', clearLogsDirectory);
        card.appendChild(footerActions);
        footerActions.appendChild(clearLogsBtn);
      }
      if (grid.children.length > 0) {
        fragment.appendChild(card);
      }
    }
  });

  container.appendChild(fragment);

  // Khởi tạo trạng thái liên động làm mới CF tự động
  const cfEnabled = data.proxy && data.proxy.enabled;
  applyCfRefreshState(cfEnabled);
}

async function manualRefreshCfClearance() {
  const btn = byId('cf-refresh-btn');
  if (!btn) return;
  const originalHtml = btn.innerHTML;
  btn.disabled = true;
  btn.innerHTML = `
    <svg class="animate-spin" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <path d="M21 12a9 9 0 1 1-6.219-8.56"></path>
    </svg>
    Đang làm mới...
  `;
  try {
    const res = await fetch('/v1/admin/config/cf-refresh', {
      method: 'POST',
      headers: buildAuthHeaders(apiKey)
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.detail || data.message || `HTTP ${res.status}`);
    }
    showToast(data.message || 'Đã làm mới CF Clearance', 'success');
    await loadData();
  } catch (e) {
    showToast(`Làm mới thất bại: ${e.message || e}`, 'error');
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalHtml;
  }
}

function formatBytes(bytes) {
  const size = Number(bytes || 0);
  if (!size) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB', 'TB'];
  let value = size;
  let unitIndex = 0;
  while (value >= 1024 && unitIndex < units.length - 1) {
    value /= 1024;
    unitIndex += 1;
  }
  return `${value >= 10 || unitIndex === 0 ? value.toFixed(0) : value.toFixed(1)} ${units[unitIndex]}`;
}

async function clearLogsDirectory() {
  const btn = byId('clear-logs-btn');
  if (!btn) return;
  const confirmed = window.confirm('Tất cả tệp nhật ký trong thư mục `logs` sẽ bị xóa. Bạn có muốn tiếp tục không?');
  if (!confirmed) return;

  const originalHtml = btn.innerHTML;
  btn.disabled = true;
  btn.innerHTML = `
    <svg class="animate-spin" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <path d="M21 12a9 9 0 1 1-6.219-8.56"></path>
    </svg>
    Đang dọn dẹp...
  `;

  try {
    const res = await fetch('/v1/admin/config/clear-logs', {
      method: 'POST',
      headers: buildAuthHeaders(apiKey)
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.detail || data.message || `HTTP ${res.status}`);
    }
    const info = data.data || {};
    const filesText = Number(info.deleted_files || 0);
    const dirsText = Number(info.deleted_dirs || 0);
    const bytesText = formatBytes(info.released_bytes || 0);
    showToast(`Đã xóa nhật ký: ${filesText} tệp, ${dirsText} thư mục, giải phóng ${bytesText}`, 'success');
  } catch (e) {
    showToast(`Xóa thất bại: ${e.message || e}`, 'error');
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalHtml;
  }
}

function normalizeModelRoutingAssignments(raw) {
  const next = {};
  const source = raw && typeof raw === 'object' ? raw : {};
  Object.entries(source).forEach(([modelId, value]) => {
    if (typeof value === 'string' && value.trim()) {
      next[modelId] = value.trim();
      return;
    }
    if (Array.isArray(value)) {
      const first = value.map(item => String(item).trim()).find(Boolean);
      if (first) next[modelId] = first;
    }
  });
  return next;
}

function buildModelRoutingInput(section, key, val) {
  modelRoutingAssignments = normalizeModelRoutingAssignments(val);

  const wrapper = document.createElement('div');
  wrapper.className = 'routing-board';
  wrapper.dataset.type = 'model-routing';
  wrapper.dataset.section = section;
  wrapper.dataset.key = key;

  const leftPane = document.createElement('div');
  leftPane.className = 'routing-pane routing-pane-models';
  leftPane.innerHTML = `
    <div class="routing-pane-header">
      <div class="routing-pane-title">Danh sách mô hình</div>
      <div class="routing-pane-subtitle">Kéo sang pool bên phải để chỉ định định tuyến, kéo lại đây để dùng pool mặc định của hệ thống.</div>
    </div>
  `;

  const unassignedZone = document.createElement('div');
  unassignedZone.className = 'routing-dropzone routing-dropzone-source';
  unassignedZone.dataset.pool = '';
  registerRoutingDropzone(unassignedZone, '');

  const rightPane = document.createElement('div');
  rightPane.className = 'routing-pane routing-pane-pools';
  rightPane.innerHTML = `
    <div class="routing-pane-header">
      <div class="routing-pane-title">Pool Token</div>
      <div class="routing-pane-subtitle">Mô hình nằm trong pool nào thì backend sẽ ưu tiên dùng pool đó.</div>
    </div>
  `;

  const poolGrid = document.createElement('div');
  poolGrid.className = 'routing-pool-grid';
  const pools = Array.isArray(modelRoutingMeta.pools) && modelRoutingMeta.pools.length
    ? modelRoutingMeta.pools
    : ['ssoBasic', 'ssoSuper'];

  pools.forEach(poolName => {
    const card = document.createElement('div');
    card.className = 'routing-pool-card';

    const header = document.createElement('div');
    header.className = 'routing-pool-header';
    header.innerHTML = `
      <div class="routing-pool-title">${poolName}</div>
      <div class="routing-pool-hint">Kéo mô hình vào đây</div>
    `;

    const zone = document.createElement('div');
    zone.className = 'routing-dropzone routing-dropzone-pool';
    zone.dataset.pool = poolName;
    registerRoutingDropzone(zone, poolName);

    card.appendChild(header);
    card.appendChild(zone);
    poolGrid.appendChild(card);
  });

  leftPane.appendChild(unassignedZone);
  rightPane.appendChild(poolGrid);
  wrapper.appendChild(leftPane);
  wrapper.appendChild(rightPane);

  renderModelRoutingBoard(wrapper);
  return { input: wrapper, node: wrapper };
}

function registerRoutingDropzone(zone, poolName) {
  zone.addEventListener('dragover', (event) => {
    event.preventDefault();
    zone.classList.add('is-over');
  });
  zone.addEventListener('dragleave', () => {
    zone.classList.remove('is-over');
  });
  zone.addEventListener('drop', (event) => {
    event.preventDefault();
    zone.classList.remove('is-over');
    const modelId = event.dataTransfer.getData('text/plain') || modelRoutingDragId;
    if (!modelId) return;
    if (poolName) {
      modelRoutingAssignments[modelId] = poolName;
    } else {
      delete modelRoutingAssignments[modelId];
    }
    const board = zone.closest('.routing-board');
    if (board) renderModelRoutingBoard(board);
    modelRoutingDragId = '';
  });
}

function createModelChip(model) {
  const chip = document.createElement('button');
  chip.type = 'button';
  chip.className = 'routing-chip';
  chip.draggable = true;
  chip.dataset.modelId = model.id;
  chip.innerHTML = `
    <span class="routing-chip-name">${model.display_name || model.id}</span>
    <span class="routing-chip-id">${model.id}</span>
  `;

  chip.addEventListener('dragstart', (event) => {
    modelRoutingDragId = model.id;
    event.dataTransfer.setData('text/plain', model.id);
    event.dataTransfer.effectAllowed = 'move';
    chip.classList.add('is-dragging');
  });
  chip.addEventListener('dragend', () => {
    chip.classList.remove('is-dragging');
    modelRoutingDragId = '';
    document.querySelectorAll('.routing-dropzone.is-over').forEach((node) => {
      node.classList.remove('is-over');
    });
  });

  return chip;
}

function renderModelRoutingBoard(board) {
  const models = Array.isArray(modelRoutingMeta.models) ? [...modelRoutingMeta.models] : [];
  models.sort((a, b) => String(a.id).localeCompare(String(b.id)));

  const sourceZone = board.querySelector('.routing-dropzone-source');
  const poolZones = Array.from(board.querySelectorAll('.routing-dropzone-pool'));
  if (!sourceZone) return;

  sourceZone.replaceChildren();
  poolZones.forEach(zone => zone.replaceChildren());

  const assignedModelIds = new Set();
  poolZones.forEach(zone => {
    const poolName = zone.dataset.pool || '';
    const assigned = models.filter(model => modelRoutingAssignments[model.id] === poolName);
    assigned.forEach(model => {
      assignedModelIds.add(model.id);
      zone.appendChild(createModelChip(model));
    });
    if (!assigned.length) {
      zone.appendChild(createRoutingEmptyState('Kéo mô hình vào đây'));
    }
  });

  const unassigned = models.filter(model => !assignedModelIds.has(model.id));
  unassigned.forEach(model => {
    sourceZone.appendChild(createModelChip(model));
  });
  if (!unassigned.length) {
    sourceZone.appendChild(createRoutingEmptyState('Tất cả mô hình đã được gán vào pool'));
  }
}

function createRoutingEmptyState(text) {
  const empty = document.createElement('div');
  empty.className = 'routing-empty';
  empty.textContent = text;
  return empty;
}

function applyCfRefreshState(enabled) {
  // Hàm trợ giúp để thiết lập trạng thái bị vô hiệu hoá của trường
  function setFieldDisabled(section, key, disabled) {
    const input = document.querySelector(
      `input[data-section="${section}"][data-key="${key}"],` +
      `textarea[data-section="${section}"][data-key="${key}"],` +
      `select[data-section="${section}"][data-key="${key}"]`
    );
    if (!input) return;
    input.disabled = disabled;
    // Tìm phần tử cha `.config-field` gần nhất để áp dụng kiểu
    const field = input.closest('.config-field');
    if (field) {
      field.style.opacity = disabled ? '0.45' : '';
      field.style.pointerEvents = disabled ? 'none' : '';
    }
  }

  // `enabled=true` -> làm mờ `cf_clearance`/`browser`/`user_agent`
  CF_MANAGED_PROXY_KEYS.forEach(k => setFieldDisabled('proxy', k, !!enabled));
  // `enabled=false` -> làm mờ `flaresolverr_url`/`refresh_interval`/`timeout`
  CF_REFRESH_SUB_KEYS.forEach(k => setFieldDisabled('proxy', k, !enabled));
}

function buildFieldCard(section, key, val) {
  const text = getText(section, key);

  const fieldCard = document.createElement('div');
  fieldCard.className = 'config-field';

  // Title
  const titleEl = document.createElement('div');
  titleEl.className = 'config-field-title';
  titleEl.textContent = text.title;
  fieldCard.appendChild(titleEl);

  // Description (muted) - chỉ hiển thị khi có mô tả
  if (text.desc) {
    const descEl = document.createElement('p');
    descEl.className = 'config-field-desc';
    descEl.textContent = text.desc;
    fieldCard.appendChild(descEl);
  }

  // Input Wrapper
  const inputWrapper = document.createElement('div');
  inputWrapper.className = 'config-field-input';

  // Input Logic
  let built;
  if (typeof val === 'boolean') {
    built = buildBooleanInput(section, key, val);
  }
  else if (key === 'image_format') {
    built = buildSelectInput(section, key, val, [
      { val: 'url', text: 'URL' },
      { val: 'base64', text: 'Base64' }
    ]);
  }
  else if (key === 'video_format') {
    built = buildSelectInput(section, key, val, [
      { val: 'html', text: 'HTML' },
      { val: 'url', text: 'URL' }
    ]);
  }
  else if (section === 'imagine_fast' && key === 'size') {
    built = buildSelectInput(section, key, val, [
      { val: '1024x1024', text: '1024x1024 (1:1)' },
      { val: '1280x720', text: '1280x720 (16:9)' },
      { val: '720x1280', text: '720x1280 (9:16)' },
      { val: '1792x1024', text: '1792x1024 (3:2)' },
      { val: '1024x1792', text: '1024x1792 (2:3)' }
    ]);
  }
  else if (section === 'imagine_fast' && key === 'response_format') {
    built = buildSelectInput(section, key, val, [
      { val: 'url', text: 'URL' },
      { val: 'b64_json', text: 'B64 JSON' },
      { val: 'base64', text: 'Base64' }
    ]);
  }
  else if (Array.isArray(val) || typeof val === 'object') {
    if (section === 'model_routing' && key === 'model_pools') {
      built = buildModelRoutingInput(section, key, val);
    } else {
      built = buildJsonInput(section, key, val);
    }
  }
  else {
    if (key === 'api_key' || key === 'app_key' || key === 'public_key') {
      built = buildSecretInput(section, key, val);
    } else {
      built = buildTextInput(section, key, val);
    }
  }

  if (built) {
    inputWrapper.appendChild(built.node);
  }
  fieldCard.appendChild(inputWrapper);

  // Liên động của `proxy.enabled` (làm mới CF tự động), riêng toggle vẫn luôn có thể tương tác
  if (section === 'proxy' && key === 'enabled' && built && built.input) {
    fieldCard.style.pointerEvents = 'auto';
    fieldCard.style.opacity = '';
    built.input.addEventListener('change', () => {
      applyCfRefreshState(built.input.checked);
    });
  }

  if (section === 'app' && key === 'public_enabled') {
    fieldCard.classList.add('has-action');
    const link = document.createElement('a');
    link.href = '/login';
    link.className = 'config-field-action flex-none w-[32px] h-[32px] flex items-center justify-center bg-black text-white rounded-md hover:opacity-80 transition-opacity';
    link.title = 'Tính năng công khai';
    link.setAttribute('aria-label', 'Tính năng công khai');
    link.innerHTML = `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17L17 7"/><path d="M7 7h10v10"/></svg>`;
    link.style.display = val ? 'inline-flex' : 'none';
    fieldCard.appendChild(link);
    if (built && built.input) {
      built.input.addEventListener('change', () => {
        link.style.display = built.input.checked ? 'inline-flex' : 'none';
      });
    }
  }

  return fieldCard;
}

async function saveConfig() {
  const btn = byId('save-btn');
  const originalText = btn.innerText;
  btn.disabled = true;
  btn.innerText = 'Đang lưu...';

  try {
    const newConfig = typeof structuredClone === 'function'
      ? structuredClone(currentConfig)
      : JSON.parse(JSON.stringify(currentConfig));
    const inputs = document.querySelectorAll('input[data-section], textarea[data-section], select[data-section], [data-type="model-routing"][data-section]');

    inputs.forEach(input => {
      const s = input.dataset.section;
      const k = input.dataset.key;
      if (input.dataset.type === 'model-routing') {
        if (!newConfig[s]) newConfig[s] = {};
        newConfig[s][k] = { ...modelRoutingAssignments };
        return;
      }
      let val = input.value;

      if (input.type === 'checkbox') {
        val = input.checked;
      } else if (input.dataset.type === 'json') {
        try { val = JSON.parse(val); } catch (e) { throw new Error(`JSON không hợp lệ: ${getText(s, k).title}`); }
      } else if (k === 'app_key' && val.trim() === '') {
        throw new Error('`app_key` không được để trống (mật khẩu quản trị)');
      } else if (NUMERIC_FIELDS.has(k)) {
        if (val.trim() !== '' && !Number.isNaN(Number(val))) {
          val = Number(val);
        }
      }

      if (!newConfig[s]) newConfig[s] = {};
      newConfig[s][k] = val;
    });

    if (newConfig.proxy && newConfig.proxy.enabled) {
      const url = String(newConfig.proxy.flaresolverr_url || '').trim();
      if (!url) {
        showToast('Phải nhập địa chỉ FlareSolverr khi bật làm mới tự động', 'error');
        btn.disabled = false;
        btn.innerText = originalText;
        return;
      }
    }

    const res = await fetch('/v1/admin/config', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...buildAuthHeaders(apiKey)
      },
      body: JSON.stringify(newConfig)
    });

    if (res.ok) {
      btn.innerText = 'Thành công';
      showToast('Đã lưu cấu hình', 'success');
      setTimeout(() => {
        btn.innerText = originalText;
        btn.style.backgroundColor = '';
      }, 2000);
    } else {
      showToast('Lưu thất bại', 'error');
    }
  } catch (e) {
    showToast('Lỗi: ' + e.message, 'error');
  } finally {
    if (btn.innerText === 'Đang lưu...') {
      btn.disabled = false;
      btn.innerText = originalText;
    } else {
      btn.disabled = false;
    }
  }
}

async function copyToClipboard(text, btn) {
  if (!text) return;
  try {
    await navigator.clipboard.writeText(text);

    btn.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>`;
    btn.style.backgroundColor = '#10b981';
    btn.style.borderColor = '#10b981';

    setTimeout(() => {
      btn.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>`;
      btn.style.backgroundColor = '';
      btn.style.borderColor = '';
    }, 2000);
  } catch (err) {
    console.error('Failed to copy', err);
  }
}

window.onload = init;
