const fs = require('fs');
const path = require('path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const base = path.resolve(__dirname, '../../../06-Social-Events/Event 10.10/Steersman-10.10-Social/Steersman-10.10-2026');
const specs = [
  { kind: 'feed', social: [1080,1350], large: [2160,2700] },
  { kind: 'story', social: [1080,1920], large: [2160,3840] },
  { kind: 'cover', social: [1640,624], large: [3280,1248] },
  { kind: 'square', social: [1080,1080], large: [2160,2160] },
];
(async () => {
  const receipt = [];
  for (const { kind, social, large } of specs) {
    const source = path.join(base,'native',`Steersman-10.10-${kind}-native.png`);
    const native = await sharp(source).metadata();
    for (const [folder, dims] of [['ready-to-post',social],['large-export',large]]) {
      const dir = path.join(base,folder);
      fs.mkdirSync(dir,{recursive:true});
      const [width,height] = dims;
      const dest = path.join(dir,`Steersman-10.10-${kind}-${width}x${height}.png`);
      await sharp(source)
        .resize(width,height,{fit:'fill',kernel:'lanczos3'})
        .toColourspace('srgb')
        .png({compressionLevel:9})
        .toFile(dest);
      const meta = await sharp(dest).metadata();
      const stats = await sharp(dest).stats();
      if(meta.width!==width || meta.height!==height || meta.format!=='png' || stats.isOpaque!==true) {
        throw new Error(`Export validation failed: ${dest}`);
      }
      receipt.push({file:path.relative(base,dest),width,height,colorSpace:meta.space,
        sourceWidth:native.width,sourceHeight:native.height,
        enlarged:width>native.width || height>native.height,decodePassed:true});
    }
  }
  fs.writeFileSync(path.join(base,'export-validation.json'),JSON.stringify(receipt,null,2));
  fs.writeFileSync(path.join(base,'README.md'),`# Steersman 10.10.2026\n\nBộ thiết kế Taiwan's National Day, dùng ảnh Claszy B, Manabu và F7Beats do người dùng cung cấp.\n\n## File để đăng\n\n- ready-to-post/feed: 1080 x 1350 px (4:5).\n- ready-to-post/story: 1080 x 1920 px (9:16), bố cục có khoảng trống trên/dưới cho giao diện Stories.\n- ready-to-post/cover: 1640 x 624 px.\n- ready-to-post/square: 1080 x 1080 px (1:1).\n\n## Bản xuất lớn\n\nlarge-export chứa feed 2160 x 2700, story 2160 x 3840, cover 3280 x 1248 và square 2160 x 2160. Đây là bản phóng kích thước bằng Lanczos từ ảnh AI gốc, không phải ảnh được tạo native ở độ phân giải đó; phóng kích thước không tạo thêm chi tiết thật.\n\n## Ảnh gốc\n\nThư mục native giữ PNG nguyên bản: feed 1122 x 1402, story 941 x 1672, cover 2032 x 774, square 1254 x 1254. Typography và chân dung là thành phần raster trong ảnh AI, không phải các lớp text hoặc ảnh riêng có thể sửa trực tiếp. Các bản xuất chỉ chuẩn hóa kích thước, không chỉnh khuôn mặt hoặc nội dung.\n\n## Nội dung đã kiểm tra trực quan\n\nCLASZY B 18:30–20:00; MANABU 20:00–21:30; F7BEATS 21:30–23:00. SATURDAY (10.10.26), 18:30 - LATE, 84 PHAM VIET CHANH, BINH THANH. F&B ghi chung SPECIAL TAIWAN F&B; không đưa món, giá hay ưu đãi chưa xác nhận.\n`);
  console.log(JSON.stringify(receipt,null,2));
})().catch(e=>{console.error(e);process.exit(1);});
