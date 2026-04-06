# cf_refresh - Tự động làm mới Cloudflare `cf_clearance`

Tự động lấy cookie Cloudflare `cf_clearance` và `user_agent` thông qua [FlareSolverr](https://github.com/FlareSolverr/FlareSolverr), sau đó cập nhật vào cấu hình dịch vụ Grok2API.

Hoàn toàn tự động, không cần GUI, thân thiện với máy chủ.

## Nguyên lý hoạt động

1. FlareSolverr (container Docker độc lập) chạy Chrome bên trong và tự động vượt qua thử thách CF
2. `cf_refresh` chạy như một tác vụ nền của `grok2api`, gọi FlareSolverr HTTP API để lấy `cf_clearance` và `user_agent`
3. Gọi trực tiếp `config.update()` trong tiến trình để cập nhật cấu hình runtime và lưu vào `data/config.toml`
4. Lặp lại các bước trên theo khoảng thời gian đã cấu hình

## Cách cấu hình

Tất cả cấu hình đều có thể thiết lập trong khu vực **CF tự động làm mới** tại bảng quản trị `/admin/config`, hoặc khởi tạo bằng biến môi trường:

| Mục cấu hình | Biến môi trường | Mặc định | Mô tả |
|--------|----------|--------|------|
| Bật tự động làm mới | `FLARESOLVERR_URL` (khác rỗng là bật) | `false` | Có bật tự động làm mới hay không |
| Địa chỉ FlareSolverr | `FLARESOLVERR_URL` | — | Địa chỉ HTTP của dịch vụ FlareSolverr |
| Khoảng làm mới (giây) | `CF_REFRESH_INTERVAL` | `600` | Chu kỳ làm mới định kỳ |
| Thời gian chờ thử thách (giây) | `CF_TIMEOUT` | `60` | Giới hạn chờ thử thách CF |

> **Proxy**: Tự động sử dụng "Cấu hình proxy -> Basic Proxy URL", không cần cấu hình riêng, để đảm bảo IP đầu ra nhất quán.

## Cách sử dụng

### Triển khai Docker Compose

Đã được tích hợp sẵn trong `docker-compose.yml` ở thư mục gốc dự án. Chỉ cần đặt `FLARESOLVERR_URL` trong biến môi trường của dịch vụ `grok2api` và thêm dịch vụ `flaresolverr`:

```yaml
services:
  grok2api:
    environment:
      FLARESOLVERR_URL: http://flaresolverr:8191

  flaresolverr:
    image: ghcr.io/flaresolverr/flaresolverr:latest
    restart: unless-stopped
```

## Lưu ý

- `cf_clearance` được gắn với IP nguồn của yêu cầu; FlareSolverr tự động sử dụng Basic Proxy URL trong cấu hình proxy để giữ IP đầu ra nhất quán
- Sau khi bật tự động làm mới, CF Clearance, browser fingerprint và User-Agent trong cấu hình proxy sẽ do hệ thống tự động quản lý (bị làm mờ trên bảng điều khiển)
- Nên để khoảng làm mới tối thiểu 5 phút để tránh kích hoạt giới hạn tần suất của Cloudflare
- FlareSolverr cần khoảng 500MB RAM vì bên trong có chạy Chrome
