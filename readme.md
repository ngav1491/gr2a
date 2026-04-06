# Grok2API

Du an Grok API / Web workbench duoc xay dung tren FastAPI, huong den cac tinh huong tu trien khai ca nhan, tuy bien mo rong va tich hop API.
> [!NOTE]
> Du an nay chi danh cho hoc tap va nghien cuu. Hay su dung trong khuon kho Grok Terms of Use va cac quy dinh phap ly tai dia phuong.


## Goi y trien khai

- Uu tien `Render`: phu hop de trien khai truc tuyen nhanh, cau hinh don gian, on dinh hon Vercel khi dung lau dai
- Uu tien `Docker / Docker Compose`: phu hop cho may cuc bo, NAS, may chu dam may va moi truong tu luu tru
- `Vercel` phu hop hon cho kieu trien khai nhe, khong trang thai; neu dung lau dai thi nen cau hinh luu tru tu xa

## Bat dau nhanh

### 1. Chay cuc bo

Yeu cau:

- Python `3.13+`
- Nen dung `uv`

Khoi dong:

```bash
git clone https://github.com/XianYuDaXian/grok2api
cd grok2api

uv sync
uv run main.py
```

Dia chi mac dinh:

- Trang Web: `http://127.0.0.1:8000`
- Bang quan tri: `http://127.0.0.1:8000/admin`

### 2. Khoi tao cau hinh

Cau hinh mac dinh cua du an nam trong [config.defaults.toml](config.defaults.toml).

Nen uu tien dat cac bien moi truong sau:

| Ten bien | Mo ta | Mac dinh |
| :-- | :-- | :-- |
| `APP_KEY` / `app.app_key` | Mat khau bang quan tri | `grok2api` |
| `API_KEY` / `app.api_key` | OpenAI compatible API Key | Rong |
| `PUBLIC_ENABLED` / `app.public_enabled` | Co bat trang Public phia frontend hay khong | `false` |
| `PUBLIC_KEY` / `app.public_key` | Khoa goi cho trang Public | Rong |
| `DATA_DIR` | Thu muc du lieu | `./data` |
| `LOG_LEVEL` | Muc log | `INFO` |
| `LOG_FILE_ENABLED` | Co bat log ra file hay khong | `true` |
| `SERVER_STORAGE_TYPE` | Kieu luu tru: `local` / `redis` / `mysql` / `pgsql` | `local` |
| `SERVER_STORAGE_URL` | Chuoi ket noi luu tru ngoai | Rong |

Vi du chuoi ket noi pho bien:

- Redis: `redis://:password@host:6379/0`
- MySQL: `mysql+aiomysql://user:password@host:3306/db`
- PostgreSQL: `postgresql+asyncpg://user:password@host:5432/db`

## Trien khai Docker Compose

Du an di kem [docker-compose.yml](docker-compose.yml) va [Dockerfile](Dockerfile).

### Cach 0: dung truc tiep `docker run`

Neu chi muon keo image va khoi dong nhanh, ban co the chay truc tiep:

```bash
docker run --rm -p 8000:8000   -e LOG_LEVEL=INFO   -e SERVER_STORAGE_TYPE=local   -v $(pwd)/data:/app/data   -v $(pwd)/logs:/app/logs   ghcr.io/xianyudaxian/grok2api:latest
```

Vi du tren Windows PowerShell:

```powershell
docker run --rm -p 8000:8000 `
  -e LOG_LEVEL=INFO `
  -e SERVER_STORAGE_TYPE=local `
  -v ${PWD}\data:/app/data `
  -v ${PWD}\logs:/app/logs `
  ghcr.io/xianyudaxian/grok2api:latest
```

Neu dung lau dai, nen doi `SERVER_STORAGE_TYPE` sang `redis/mysql/pgsql` thay vi phu thuoc vao trang thai local trong container.

### Cach 1: dung truc tiep repository hien tai

```bash
git clone https://github.com/XianYuDaXian/grok2api
cd grok2api
docker compose up -d
```

`docker-compose.yml` hien tai mac dinh dung san image va mount:

- `ghcr.io/xianyudaxian/grok2api:latest`
- `./data:/app/data`
- `./logs:/app/logs`

### Cach 2: tu build image tu ma nguon cua ban

Neu muon Compose luon chay theo ma nguon hien tai, hay doi `image:` thanh `build:` trong `docker-compose.yml`:

```yaml
services:
  grok2api:
    build:
      context: .
      dockerfile: Dockerfile
```

Sau do chay:

```bash
docker compose up -d --build
```

### Tuy chon: tu dong lam moi Cloudflare

Neu moi truong cua ban can xu ly Cloudflare, co the bat trong Compose:

- `FLARESOLVERR_URL`
- `CF_REFRESH_INTERVAL`
- `CF_TIMEOUT`

Dong thoi can bat dich vu `flaresolverr`.

## Trien khai Vercel

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/XianYuDaXian/grok2api&env=LOG_LEVEL,LOG_FILE_ENABLED,DATA_DIR,SERVER_STORAGE_TYPE,SERVER_STORAGE_URL,PUBLIC_ENABLED,PUBLIC_KEY&envDefaults=%7B%22DATA_DIR%22%3A%22%2Ftmp%2Fdata%22%2C%22LOG_FILE_ENABLED%22%3A%22false%22%2C%22LOG_LEVEL%22%3A%22INFO%22%2C%22SERVER_STORAGE_TYPE%22%3A%22local%22%2C%22SERVER_STORAGE_URL%22%3A%22%22%2C%22PUBLIC_ENABLED%22%3A%22true%22%2C%22PUBLIC_KEY%22%3A%22%22%7D)

Du an da bao gom [vercel.json](vercel.json).

Khuyen nghi khi trien khai Vercel:

- Bat buoc dat `DATA_DIR=/tmp/data`
- Nen dat `LOG_FILE_ENABLED=false`
- Khong nen dung `local` de luu trang thai lau dai
- Nen dung truc tiep `redis/mysql/pgsql` ben ngoai de luu cau hinh, Token va trang thai van hanh
- Neu can frontend workbench, nen dat dong thoi `PUBLIC_ENABLED=true` va `PUBLIC_KEY`

Bien moi truong khuyen nghi:

```env
LOG_LEVEL=INFO
LOG_FILE_ENABLED=false
DATA_DIR=/tmp/data
SERVER_STORAGE_TYPE=redis
SERVER_STORAGE_URL=redis://:password@host:6379/0
PUBLIC_ENABLED=true
PUBLIC_KEY=your-own-long-random-key
```

Neu ban dung PostgreSQL, co the doi thanh:

```env
SERVER_STORAGE_TYPE=pgsql
SERVER_STORAGE_URL=postgresql+asyncpg://user:password@host:5432/db
```

Phu hop cho:

- Chuyen tiep API nhe
- Demo tam thoi
- Khong can luu log/cache tren dia phuong lau dai

Luu y:

- Dia local cua Vercel la tam thoi
- Cau hinh luu trong bang quan tri neu phu thuoc `local` co the tro ve gia tri mac dinh sau cold start hoac khi instance bi thay
- Luong lon cache video/hinh anh khong phu hop de giu lau trong `local`
- Neu ban muon dung lau dai bang quan tri, trang Public va workbench, hay cau hinh luu tru tu xa ngay tu dau

## Trien khai Render

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/XianYuDaXian/grok2api)

Du an da bao gom [render.yaml](render.yaml).

Mac dinh la trien khai bang Docker, cau hinh khuyen nghi:

- `TZ=Asia/Shanghai`
- `SERVER_HOST=0.0.0.0`
- `SERVER_PORT=8000`
- `PUBLIC_ENABLED=true`
- `PUBLIC_KEY=<you-own-public-key>`

Neu dung lau dai, nen:

- Doi `SERVER_STORAGE_TYPE` thanh `redis/mysql/pgsql`
- Cau hinh database hoac cache co luu tru ben vung
- Khong phu thuoc vao dia local de giu trang thai lau dai

Luu y voi Render free:

- Se ngu neu khong co truy cap trong thoi gian dai
- File local co the bi mat sau khi tao lai instance

Day la nhanh ma toi duy tri, voi cac nang cap chinh theo cac huong sau:

## Nang cap chinh

### 1. Cai tien luong thac nuoc WS

![Demo luồng thác nước Imagine](asset/imagine瀑布流演示.webp)

Tong ket tinh nang:

- Anh trong luong thac nuoc WS co the bam de vao che do xem truoc va chinh sua, giup lap nhanh cac thanh phan hinh anh
- Co the sao chep `parentPostId`
- Co the ghi `parentPostId` vao bo nho toan cuc de tai su dung cho tao video va chinh sua anh ve sau
- Che do sinh anh ho tro chuyen `Nhanh / Chat luong`, anh xa voi `enable_pro` cua he thong upstream

### 2. Workbench chinh sua anh

![Demo workbench chỉnh sửa ảnh](asset/图片工作台演示.webp)

Tong ket tinh nang:

- Ho tro tai anh lan dau bang chon tep / keo tha / dan
- Ho tro vong lap chinh sua tiep theo ma khong can tai lai anh
- Cot ben phai hien thi lich su chinh sua, co the "dat lam hien tai" va "sao chep ID"
- Ho tro dan `parentPostId` de tai ve va tiep tuc chinh sua ngay lap tuc
- Ho tro toi da ba anh tham chieu de chinh sua
- Vung prompt ho tro chen nhan dang `@Image 1`, `@Image 2`

### 3. Tang cuong trang tao video / noi dai video

![Demo workbench video](asset/视频工作台演示.webp)

![Demo nối dài video](asset/视频延长演示.webp)

Tong ket tinh nang:

- Ho tro text-to-video
- Ho tro image-to-video
- Ho tro tao video dua tren `parentPostId`
- Ho tro dan truc tiep `parentPostId` va tu dong dien lai phan xem truoc anh tham chieu
- Ho tro chon tep / keo tha / dan hinh anh
- Co the chon so luong video chay song song
- Hỗ trợ tạo video với nhiều ảnh tham chiếu, có thể gắn chính xác `@Image` trong prompt
- Noi video / keo dai video su dung logic cua trang chinh thuc, cho ket qua tot hon noi local
- Ho tro keo dai lap, toi da 30 giay

### 4. Luong NSFW day du

![Demo quy trình NSFW đầy đủ](asset/nsfw全流程.webp)

Tong ket tinh nang:

- Quy trinh la tao anh ung vien truoc, sau do chon anh de tao video song song
- Ly do la NSFW intensity thuong manh hon khi tao video tu anh da sinh so voi mot cau mo ta duy nhat
- Anh ung vien co the duoc chinh sua tiep, tai su dung cung tuong tac va lich su nhu workbench chinh sua anh
- So video chay song song ho tro `1~4`
- Tac vu co the dung bat cu luc nao
- Anh ung vien ho tro chuyen `Nhanh / Chat luong`

### 5. Kha nang dung chung giua cac trang

Tong ket tinh nang:

- Bo nho `parentPostId` toan cuc
- Nguon: luong thac nuoc WS, workbench chinh sua anh, anh ung vien / ket qua chinh sua NSFW
- Dich den: trang tao video va workbench chinh sua anh co the dan truc tiep de su dung
- Muc tieu la de nguoi dung di tron quy trinh "tao anh -> chon anh -> chinh sua -> tao video" ma khong phai tai len lap di lap lai

### 6. Toi uu tuong tac va thiet bi di dong

<p align="left">
  <img src="asset/移动端演示1.webp" alt="Demo di động 1" width="19%">
  <img src="asset/移动端演示2.webp" alt="Demo di động 2" width="19%">
  <img src="asset/移动端演示3.webp" alt="Demo di động 3" width="19%">
  <img src="asset/移动端演示4.png" alt="Demo di động 4" width="19%">
  <img src="asset/移动端演示5.webp" alt="Demo di động 5" width="19%">
</p>

Bo sung:

- Tich hop san tinh nang tang cuong prompt
- Toi uu giao dien di dong
- Ho tro dang ky thanh PWA de vao tu desktop thuan tien hon
- Ho tro che do toi
- Sua van de su dung LiveKit tren di dong

## Nhat ky cap nhat

- `2026-02-27`: Dong bo cap nhat dich vu Chat tu upstream `02d4f91` va cac thay doi lien quan
- `2026-02-28`: Chinh sua anh ho tro toi da ba anh tham chieu
- `2026-03-03`: Chuyen sang logic noi dai video cua trang chinh thuc, cho ket qua tot hon noi local
- `2026-03-13`: Hỗ trợ tạo video và ảnh với nhiều ảnh tham chiếu; vùng prompt có thể gắn chính xác `@Image`

## Cau truc thu muc

```text
app/
  api/                Diem vao route va page
  services/           Logic cot loi cho Grok / Token / Upload / Reverse
  static/             Trang frontend, script va style
asset/                Anh minh hoa trong README
data/                 Thu muc du lieu local
logs/                 Thu muc log
docker-compose.yml    Trien khai Docker Compose
Dockerfile            Build image Docker
vercel.json           Cau hinh trien khai Vercel
render.yaml           Cau hinh trien khai Render
config.defaults.toml  Cau hinh mac dinh
main.py               Diem vao ung dung
```

## Trang frontend

Sau khi bat `public_enabled=true`, ban co the dung truc tiep cac trang sau:

- `/chat`
- `/imagine`
- `/imagine-workbench`
- `/video`
- `/nsfw`
- `/login`

Nen dat toi thieu:

- `app.public_enabled = true`
- `app.public_key = "<your-custom-key>"`

## Bang quan tri

Dia chi:

- `http://<host>:8000/admin`

Mat khau mac dinh:

- `grok2api`

Nen doi ngay sau khi trien khai:

- `app.app_key`

Bang quan tri bao gom:

- Nhap / xoa Token / xem trang thai
- Chinh sua cau hinh truc tuyen
- Xem va xoa cache
- Cac thao tac ho tro lien quan den NSFW

## Cach dung API

### Truong che do chat luong anh

Tat ca cac API lien quan den tao anh deu dung:

- `pro: false` = che do nhanh
- `pro: true` = che do chat luong

He thong se chuyen no thanh `properties.enable_pro` trong yeu cau websocket upstream.

### API hoi dap

`POST /v1/chat/completions`

```bash
curl http://127.0.0.1:8000/v1/chat/completions   -H "Content-Type: application/json"   -H "Authorization: Bearer YOUR_API_KEY"   -d '{
    "model": "grok-4.1-fast",
    "messages": [
      {
        "role": "user",
        "content": "Xin chào, hãy giới thiệu ngắn về bạn"
      }
    ],
    "stream": false
  }'
```

### Video tham chieu nhieu anh

`@Image n` la cu phap ben ngoai; `[[IMAGE_TAG_n]]` chi la placeholder noi bo trong luong tang cuong prompt.

```bash
curl http://127.0.0.1:8000/v1/chat/completions   -H "Content-Type: application/json"   -H "Authorization: Bearer YOUR_API_KEY"   -d '{
    "model": "grok-imagine-1.0-video",
    "stream": false,
    "video_config": {
      "aspect_ratio": "9:16",
      "video_length": 6,
      "resolution_name": "480p",
      "preset": "custom"
    },
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "Máy quay giữ cố định ở @Image 1, sau đó hạ xuống; @Image 2 đi vào khung hình từ bên trái, còn @Image 3 đi vào từ bên phải"
          },
          {
            "type": "image_url",
            "image_url": {
              "url": "data:image/png;base64,AAA..."
            }
          },
          {
            "type": "image_url",
            "image_url": {
              "url": "data:image/png;base64,BBB..."
            }
          },
          {
            "type": "image_url",
            "image_url": {
              "url": "data:image/png;base64,CCC..."
            }
          }
        ]
      }
    ]
  }'
```

### Video che do mot anh

`POST /v1/public/video/start`

Khi chi co mot anh, co the dung `single_image_mode` de chi ro muc dich cua anh do:

- `frame`: dung lam khung hinh dau tien
- `reference`: dung lam anh tham chieu

Dung mot anh lam khung hinh dau tien:

```bash
curl http://127.0.0.1:8000/v1/public/video/start   -H "Content-Type: application/json"   -H "x-public-key: YOUR_PUBLIC_KEY"   -d '{
    "prompt": "Hai người song ca",
    "reference_items": [
      {
        "image_url": "data:image/png;base64,AAA...",
        "source_image_url": "data:image/png;base64,AAA...",
        "mention_alias": "Image 1"
      }
    ],
    "single_image_mode": "frame",
    "aspect_ratio": "3:2",
    "video_length": 6,
    "resolution_name": "480p",
    "preset": "normal",
    "concurrent": 1
  }'
```

Dung mot anh lam anh tham chieu:

```bash
curl http://127.0.0.1:8000/v1/public/video/start   -H "Content-Type: application/json"   -H "x-public-key: YOUR_PUBLIC_KEY"   -d '{
    "prompt": "Hai người song ca",
    "reference_items": [
      {
        "image_url": "data:image/png;base64,AAA...",
        "source_image_url": "data:image/png;base64,AAA...",
        "mention_alias": "Image 1"
      }
    ],
    "single_image_mode": "reference",
    "aspect_ratio": "3:2",
    "video_length": 6,
    "resolution_name": "480p",
    "preset": "normal",
    "concurrent": 1
  }'
```

### Chinh sua anh

`POST /v1/images/edits`

```bash
curl http://127.0.0.1:8000/v1/images/edits   -H "Authorization: Bearer YOUR_API_KEY"   -F "model=grok-imagine-1.0-edit"   -F "prompt=@Image 1 ở bên trái, @Image 2 ở bên phải, hai người chụp ảnh cùng nhau"   -F "image=@/path/to/image1.png"   -F "image=@/path/to/image2.png"
```

### Tao anh

`POST /v1/images/generations`

```bash
curl http://127.0.0.1:8000/v1/images/generations   -H "Content-Type: application/json"   -H "Authorization: Bearer YOUR_API_KEY"   -d '{
    "model": "grok-imagine-1.0",
    "prompt": "Thành phố tương lai trong đêm mưa ánh đèn neon, chụp góc rộng",
    "size": "1024x1792",
    "n": 1,
    "pro": true
  }'
```

### Khoi dong Public Imagine waterfall

`POST /v1/public/imagine/start`

```bash
curl http://127.0.0.1:8000/v1/public/imagine/start   -H "Content-Type: application/json"   -H "x-public-key: YOUR_PUBLIC_KEY"   -d '{
    "prompt": "Thành phố tương lai trong đêm mưa ánh đèn neon, chụp góc rộng",
    "aspect_ratio": "2:3",
    "nsfw": false,
    "pro": true
  }'
```

### Quy trinh NSFW day du

`POST /v1/nsfw`

```bash
curl http://127.0.0.1:8000/v1/nsfw   -H "Content-Type: application/json"   -H "Authorization: Bearer YOUR_API_KEY"   -d '{
    "image_prompt": "cozy bedroom portrait",
    "aspect_ratio": "2:3",
    "image_parallel": 4,
    "video_parallel": 4,
    "pro": true
  }'
```

## Ghi chu tuong thich

- Nen dung `@Image 1`, `@Image 2` cho cac yeu cau ben ngoai
- He thong se tam chuyen thanh `[[IMAGE_TAG_n]]` trong luc tang cuong prompt, roi doi lai sau khi hoan tat
- Video API da ho tro dau vao tham chieu nhieu anh
- Workbench chinh sua anh va Video workbench da ho tro tham chieu bang tag block

## Cau hoi thuong gap

### 1. Trang khong mo duoc

Hay kiem tra truoc:

- `app.public_enabled` da bat chua
- `app.public_key` da dat chua
- Reverse proxy da chuyen tiep dung `/static` va cac duong dan API chua

### 2. Mat du lieu tren Vercel / Render

Day la hanh vi binh thuong vi dia local tren cac nen tang nay la tam thoi. Hay chuyen sang:

- Redis
- MySQL
- PostgreSQL

### 3. Nhiem vu video / anh that bai

Nen kiem tra uu tien:

- Token con hieu luc khong
- Moi truong proxy / Cloudflare co binh thuong khong
- Prompt co kich hoat co che kiem duyet cua upstream khong

## Loi cam on

Du an nay tiep tuc tien hoa tu du an upstream, dong thoi duoc dieu chinh cho nhu cau su dung cua toi o cac phan workbench frontend, video voi nhieu anh tham chieu, quy trinh chinh sua anh va tai lieu trien khai.

Neu ban su dung nhanh nay hoac tiep tuc mo rong tu day, rat hoan nghenh giu lai thong tin nguon va tuy bien them theo nhu cau rieng.
