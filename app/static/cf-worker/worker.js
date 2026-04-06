/**
 * Grok2API Cloudflare Worker Proxy
 * 
 * Chức năng:
 * 1. Proxy yêu cầu tới instance grok2api ở backend
 * 2. Xử lý yêu cầu CORS liên miền
 * 3. Hỗ trợ phản hồi luồng Server-Sent Events (SSE)
 */

const BACKEND_URL = "https://your-grok2api-instance.com"; // Thay bằng địa chỉ backend của bạn
const API_KEY = ""; // Tuỳ chọn: nếu backend bật xác thực, có thể hard-code ở đây hoặc truyền qua KV/biến môi trường

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const targetUrl = new URL(url.pathname + url.search, BACKEND_URL);

    // Xử lý yêu cầu preflight OPTIONS
    if (request.method === "OPTIONS") {
      return handleOptions(request);
    }

    const newRequest = new Request(targetUrl, {
      method: request.method,
      headers: new Headers(request.headers),
      body: request.body,
      redirect: "follow",
    });

    // Nếu backend cần API Key, có thể chèn tại đây
    // if (API_KEY) {
    //   newRequest.headers.set("Authorization", `Bearer ${API_KEY}`);
    // }

    try {
      const response = await fetch(newRequest);
      
      // Sao chép phản hồi để chỉnh sửa header (ví dụ CORS)
      const newResponse = new Response(response.body, response);
      newResponse.headers.set("Access-Control-Allow-Origin", "*");
      newResponse.headers.set("Access-Control-Allow-Methods", "GET, POST, OPTIONS, DELETE, PUT");
      newResponse.headers.set("Access-Control-Allow-Headers", "*");

      return newResponse;
    } catch (e) {
      return new Response(JSON.stringify({ error: "Proxy connection failed", detail: e.message }), {
        status: 502,
        headers: { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*" },
      });
    }
  },
};

function handleOptions(request) {
  return new Response(null, {
    status: 204,
    headers: {
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, POST, OPTIONS, DELETE, PUT",
      "Access-Control-Allow-Headers": "*",
      "Access-Control-Max-Age": "86400",
    },
  });
}
