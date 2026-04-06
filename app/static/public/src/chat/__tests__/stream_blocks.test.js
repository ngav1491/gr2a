import { describe, expect, it } from 'vitest';
import { renderLiteMarkdown, splitStableAndTail } from '../stream_blocks.js';

describe('splitStableAndTail', () => {
  it('giữ đoạn cuối chưa đóng trong live tail', () => {
    const result = splitStableAndTail('第一段\\n\\n第二段未结束');
    expect(result.stableText).toBe('Đoạn một\n\n');
    expect(result.liveTailText).toBe('Đoạn hai chưa kết thúc');
  });

  it('khối mã chưa đóng không đi vào vùng ổn định', () => {
    const result = splitStableAndTail('前言\\n\\n```js\\nconst x = 1;');
    expect(result.stableText).toBe('Mở đầu\n\n');
    expect(result.liveTailText).toContain('```js');
  });
});

describe('renderLiteMarkdown', () => {
  it('render tiêu đề và chữ đậm', () => {
    const html = renderLiteMarkdown('# 标题\\n\\n**重点**');
    expect(html).toContain('stream-lite-heading');
    expect(html).toContain('<strong>Điểm nhấn</strong>');
  });

  it('render marker ảnh thành slot nội tuyến', () => {
    const html = renderLiteMarkdown('前文\\n\\n@@GROK_MEDIA_CARD_abc@@\\n\\n后文', {
      resolveRenderGroup: (ids) => ids.map((id) => `<div class="stream-media-slot" data-media-key="card:${id}"></div>`).join('')
    });
    expect(html).toContain('data-media-key="card:abc"');
  });

  it('ở giai đoạn stream bọc think ngay vào khối style', () => {
    const html = renderLiteMarkdown('<think>\\n[WebSearch] test\\n');
    expect(html).toContain('class="think-block"');
    expect(html).toContain('class="think-content"');
    expect(html).not.toContain('&lt;think&gt;');
  });

  it('ở giai đoạn stream giữ cấu trúc style cho khối suy nghĩ nhiều agent', () => {
    const html = renderLiteMarkdown('<think>\\n[Agent 1][WebSearch] Tesla Model Y\\nbrowse_page {"url":"https://example.com"}\\n[Agent 2][SearchImage] Tesla Model Y exterior\\n');
    expect(html).toContain('class="think-agents"');
    expect(html).toContain('class="think-agent"');
    expect(html).toContain('class="think-agent-items"');
    expect(html).toContain('class="think-item-row"');
    expect(html).toContain('browse_page');
  });

  it('trình render nhẹ hỗ trợ cú pháp ảnh markdown', () => {
    const html = renderLiteMarkdown('![demo](https://example.com/demo.png)');
    expect(html).toContain('class="message-image-card');
    expect(html).toContain('src="https://example.com/demo.png"');
  });
});
