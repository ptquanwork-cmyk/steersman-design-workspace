# Bộ combo và snack v2

## File hiện có
- 4 combo riêng: combo-01-solo-white.png, combo-02-double-white.png, combo-03-party-white.png, combo-04-ultimate-feast-white.png.
- 8 snack riêng: snack-01 đến snack-08 có hậu tố -white.png.
- 3 menu cập nhật: A5, Post 1:1, Story 9:16.

## Kích thước thực tế
- Tất cả combo: 1448 × 1086 px, tỉ lệ 4:3.
- Tất cả snack: 1254 × 1254 px, tỉ lệ 1:1.
- RGB nền trắng, KHÔNG có alpha trong suốt. Đây là độ phân giải native công cụ trả về; chưa resize/upscale thành 2400 × 1800 hoặc 2048 × 2048.
- File snack-01-carrots-celery.png không có hậu tố white là thử nghiệm lỗi nền caro; không nằm trong gói bàn giao.

## Graphic và nội dung
Graphic được tái tạo rõ hơn từ ảnh photoshoot gốc, có nhân vật thủy thủ đứng bên trái và lộn ngược bên phải; chữ STEERSMAN BREWERY trên ảnh combo riêng dễ đọc hơn. Tuy nhiên AI vẫn có thể biến đổi nét mặt, huy hiệu mũ, hình xăm hoặc ký tự nhỏ. Không coi đây là artwork chính xác tuyệt đối, đặc biệt trong menu thu nhỏ. Chưa tìm được artwork in ly dạng vector riêng. Đã hỏi người dùng vị trí artwork này; chưa nhận câu trả lời tại lúc xuất gói.

Đã bỏ kimchi tự sinh trong khay Ultimate. Các snack được dựng từ poster tham khảo, không phải ảnh chụp thật riêng từng món. Khẩu phần hình ảnh AI có thể khác ảnh gốc. Giá và nội dung menu giữ theo bản trước.

## Bước chưa hoàn tất
Đã hỏi người dùng có cho phép xử lý ảnh bằng code để chuẩn hóa pixel, tách nền alpha thật và có thể đặt graphic từ ảnh gốc mà không qua tái vẽ AI. Chưa nhận phản hồi, nên chưa thực hiện bước này. Bộ hiện tại chưa đạt yêu cầu 'không sai graphic' tuyệt đối hoặc PNG nền trong suốt.

## Công cụ và prompt
Dùng imagegen tích hợp, không dùng API/CLI fallback. Prompt từng asset ở generation-prompts.json.

### Prompt sửa menu A5 (Post/Story dùng cùng prompt, đổi tên đầu vào và tỉ lệ)
Use case: precise-object-edit / compositing. FIX supplied A5 menu image 1. Preserve layout, ALL exact menu copy, all prices 199K/315K/585K/995K, typography, header logo, paper texture, snack strip and happy-hour footer unchanged. Replace ONLY the four combo photographic regions with supplied new product photographs: image2 Solo, image3 Double, image4 Party, image5 Ultimate. Remove their white matte and integrate naturally onto existing cream kraft. CRITICAL user correction: glass printed graphic must retain clear faithful linework from supplied new assets, rectangular two-panel sailors upright left/upside-down right and exact STEERSMAN BREWERY wording, not scribbles, no malformed tiny lettering. Do NOT reinterpret or remix the product assets; place/scale them as faithful composites. Use identical 1/2/4/4 glasses. Ultimate has sausage platter with pickles and dips, NO extra kimchi. All small glass linework must stay clean. Output ultra high detail full flat A5 portrait artwork 148:210, highest possible resolution, target 2480x3510. No new text or omissions. All food images completely within own section.

