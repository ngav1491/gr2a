import { describe, expect, it } from 'vitest';
import { buildMediaItems } from '../media_items.js';

describe('buildMediaItems', () => {
  it('ưu tiên dùng card key và loại trùng extraImages', () => {
    const rendering = {
      rawModelResponse: {
        cardAttachmentsJson: [
          JSON.stringify({
            id: 'abc',
            type: 'render_generated_image',
            image: {
              original: '/foo/bar.png',
              title: 'test image'
            }
          })
        ]
      },
      extraImages: ['/foo/bar.png', '/foo/baz.png']
    };

    const items = buildMediaItems(rendering);
    expect(items[0].key).toBe('card:abc');
    expect(items.some((item) => item.key === 'url:/v1/files/image/foo/baz.png')).toBe(true);
  });

  it('liên kết nguồn không hợp lệ sẽ không biến thành badge text hiển thị', () => {
    const rendering = {
      rawModelResponse: {
        cardAttachmentsJson: [
          JSON.stringify({
            id: 'broken',
            type: 'render_generated_image',
            image: {
              original: '/foo/demo.png',
              link: 'citation_card\'',
              title: 'demo'
            }
          })
        ]
      }
    };

    const items = buildMediaItems(rendering);
    expect(items).toHaveLength(1);
    expect(items[0].sourceHref).toBe('');
    expect(items[0].sourceLabel).toBe('');
  });
});
