const fs = require('fs');
const path = require('path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const base = path.resolve(__dirname, '../../../06-Social-Events/Event 10.10/Steersman-10.10-Social/Steersman-10.10-2026-v3');
const specs = [
  {kind:'feed',social:[1080,1350],large:[2160,2700]},
  {kind:'cover',social:[1640,624],large:[3280,1248]},
  {kind:'story',social:[1080,1920],large:[2160,3840]},
  {kind:'square',social:[1080,1080],large:[2160,2160]},
];
(async()=>{
  const receipt=[];
  const nativeSizes=[];
  for(const {kind,social,large} of specs){
    const source=path.join(base,'native',`Steersman-10.10-${kind}-v3-native.png`);
    const native=await sharp(source).metadata();
    nativeSizes.push(`${kind}: ${native.width} x ${native.height} px`);
    for(const [folder,dims] of [['ready-to-post',social],['large-export',large]]){
      const dir=path.join(base,folder);
      fs.mkdirSync(dir,{recursive:true});
      const [width,height]=dims;
      const dest=path.join(dir,`Steersman-10.10-${kind}-v3-${width}x${height}.png`);
      await sharp(source).resize(width,height,{fit:'fill',kernel:'lanczos3'})
        .toColourspace('srgb').png({compressionLevel:9}).toFile(dest);
      const meta=await sharp(dest).metadata();
      const stats=await sharp(dest).stats();
      if(meta.width!==width||meta.height!==height||meta.format!=='png'||stats.isOpaque!==true)
        throw new Error(`Invalid export: ${dest}`);
      receipt.push({file:path.relative(base,dest),width,height,colorSpace:meta.space,
        sourceWidth:native.width,sourceHeight:native.height,
        enlarged:width>native.width||height>native.height,decodePassed:true});
    }
  }
  const validation={mode:'built-in image_gen',visualReview:{formats:['feed','cover','story','square'],
    allThreeBarcodesRemoved:true,noTerritorySilhouettes:true,
    snackCopy:'SPECIAL TAIWAN SNACKS',snackIconAdded:true,
    eventNamesAndTimesReviewed:true,storySafeMarginsPreserved:true},exports:receipt};
  fs.writeFileSync(path.join(base,'export-validation.json'),JSON.stringify(validation,null,2));
  fs.writeFileSync(path.join(base,'README.md'),`# Steersman 10.10.2026 - v3\n\nBản đổi màu đỏ, xanh dương và trắng, bỏ toàn bộ màu vàng theo yêu cầu mới của người dùng, áp dụng cả feed, cover, Stories và bản vuông bằng built-in image_gen.\n\n- Đã bỏ ba mã vạch dưới tên và giờ DJ.\n- Đã bỏ hình lãnh thổ ở 10.10 và dải snack.\n- Đã đổi thành SPECIAL TAIWAN SNACKS, thêm icon hộp snack minh họa.\n\nready-to-post chứa PNG feed 1080x1350, cover 1640x624, story 1080x1920 và square 1080x1080. large-export chứa bản xuất kích thước lớn 2160x2700, 3280x1248, 2160x3840 và 2160x2160 tương ứng. Các bản lớn được phóng bằng Lanczos từ PNG AI gốc, không phải ảnh tạo native ở kích thước đó.\n\nẢnh gốc trong native: ${nativeSizes.join('; ')}. Typography và ảnh nằm trong một lớp raster. PROMPTS.md lưu bộ prompt chỉnh sửa thực tế.\n\nCLASZY B 18:30–20:00; MANABU 20:00–21:30; F7BEATS 21:30–23:00. SATURDAY (10.10.26), 18:30 - LATE, 84 PHAM VIET CHANH, BINH THANH. Đã kiểm tra trực quan nội dung cả bốn bản và khả năng đọc PNG/kích thước/màu sRGB của các file xuất.\n`);
  console.log(JSON.stringify(validation,null,2));
})().catch(e=>{console.error(e);process.exit(1);});
