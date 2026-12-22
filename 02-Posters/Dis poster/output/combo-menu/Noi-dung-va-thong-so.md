# Nội dung và bàn giao menu combo

## Nội dung trích từ poster

| Combo | Thành phần | Giá |
|---|---|---|
| Solo Combo — Perfect for you | 01 medium beer + Small Chicken Nuggets + Any 01 snack | 199K |
| Double Combo — Made for two | 02 medium beers + Medium Chicken Nuggets + Any 01 snack | 315K |
| Party Combo — Made for friends | 04 medium beers + Large Chicken Nuggets + Any 02 snacks | 585K |
| Ultimate Feast Combo — For the ultimate experience | 04 medium beers + Large Chicken Nuggets + Sausage platter + Any 02 snacks | 995K |

**Tiêu đề:** COMBO SETS

**Tagline:** GREAT BEER. GREAT BITES. BETTER TOGETHER.

**Happy Hour:** Daily, 6:00PM–8:00PM, 15% off all medium or large brews.

**Snack:** Carrots & Celery; Edamame; Smoked String Cheese; Curry Puffs; Potato Fries; Tater Tots; Fried Corn Ribs; Kimchi.

**Điều kiện:** NOT TO BE COMBINED WITH OTHER OFFERS OR PROMOTIONS.

Đã thay toàn bộ Karaage Bites thành Chicken Nuggets theo yêu cầu.

## Ảnh và thiết kế

Thư mục Menu có một ảnh cho mỗi combo, không có nhiều góc chụp cùng món để so sánh lựa chọn. Dùng Solo Combo.JPG, Double Combo.JPG, Ultimate Feast Combo.JPG và JPEG preview 6000×4000 trích từ Party Combo.CR3. Ảnh Party có góc trực diện dễ nhận diện khay món; ảnh Ultimate có đầy đủ khay xúc xích; ảnh Solo và Double thể hiện đúng cách phục vụ riêng. Các PNG nguồn chỉ là chuyển định dạng để công cụ đọc được file máy ảnh.

Chuỗi imagegen tích hợp: ảnh photoshoot + logo mới → menu A5 → chuyển bố cục Post và Story. Ảnh được AI tái dựng ánh sáng và tách nền trong bố cục, không có bộ PNG tách nền riêng. Snack được tái dựng từ nội dung/hình tham khảo poster; không phải ảnh photoshoot riêng của từng snack.

Nền kraft sáng, mực navy và vàng, 4 combo theo lưới 2×2, giá nổi bật, snack và Happy Hour ở cuối. Có dùng logo rebranding làm ảnh tham chiếu và chỉ định Bricolage Grotesque/Commissioner trong prompt. Vì toàn bộ kết quả là raster AI, font không được nhúng từ file font và logo/hình in nhỏ trên ly không bảo đảm giống tuyệt đối file gốc. Cần chế bản với logo/font gốc trước khi coi đây là bản master chính xác thương hiệu.

## File xuất

- Steersman-Combo-A5.png: 1052×1495 px; bố cục gần tỉ lệ A5, khoảng 180 ppi khi in 148×210 mm; chưa phải master 300 dpi hay file có bleed.
- Steersman-Combo-Post-1x1.png: bản vuông.
- Steersman-Combo-Story-9x16.png: bản dọc Story.

Đã kiểm tra trực quan: 4 mức giá, thành phần combo, số ly 1/2/4/4, 8 tên snack, Happy Hour, điều kiện. Không khẳng định toàn bộ chi tiết thực phẩm và hình in trên ly được giữ nguyên từng pixel.

## Prompt dùng với công cụ imagegen tích hợp

### A5
Use case: ads-marketing / compositing. Create a finished ultra sharp premium A5 portrait menu image, aspect 148:210, target 2480x3510 or highest resolution. Full flat artwork, no mockup. Inputs: 1 old poster CONTENT and cream kraft paper texture reference ONLY, do not use its old wheel logo or old font. 2 Solo original shoot, 3 Double original shoot, 4 Party original shoot, 5 Ultimate original shoot, 6 NEW OFFICIAL LOGOTYPE reproduce exactly including anchor-shaped A. Use these actual photos as product sources: carefully remove wall/table backgrounds, preserve real food shape, orange sauce, brown wooden serving dishes, steel dipping cups, number and shape of glasses, and original sailor illustration printed on glasses. Elevate studio food lighting, appetizing directional softbox, rich contrast, sharp fine texture; do not replace with generic fried chicken or generic pint glasses. Four photos in 2x2 menu sections, exact 1/2/4/4 glasses respectively, clean isolated products and soft contact shadows. Premium light cream kraft texture matching poster, dark navy ink #061F2D, muted mustard fine rules, lots of readable breathing space. Typography Bricolage Grotesque bold headings, Commissioner body; contemporary rebrand, no western slab fonts. New official horizontal logo at top. Large COMBO SETS below. Four panels with clearly prominent prices. Compact two rows of four photoreal snack dishes at bottom reconstructed faithfully from original poster (not invented foods). All copy below must appear accurately, each combo ingredient text separated into comfortably readable lines. Absolutely no KARAAGE anywhere. Do not add promotional claims. Ensure all text within margins and accurate. Copy:
COMBO SETS
GREAT BEER. GREAT BITES. BETTER TOGETHER.
SOLO COMBO | PERFECT FOR YOU | 199K
01 medium beer + Small Chicken Nuggets + Any 01 snack
DOUBLE COMBO | MADE FOR TWO | 315K
02 medium beers + Medium Chicken Nuggets + Any 01 snack
PARTY COMBO | MADE FOR FRIENDS | 585K
04 medium beers + Large Chicken Nuggets + Any 02 snacks
ULTIMATE FEAST COMBO | FOR THE ULTIMATE EXPERIENCE | 995K
04 medium beers + Large Chicken Nuggets + Sausage platter + Any 02 snacks
DAILY HAPPY HOUR | 6:00PM - 8:00PM | 15% OFF ALL MEDIUM OR LARGE BREWS
CHOOSE YOUR SNACK(S)
CARROTS & CELERY; EDAMAME; SMOKED STRING CHEESE; CURRY PUFFS; POTATO FRIES; TATER TOTS; FRIED CORN RIBS; KIMCHI
NOT TO BE COMBINED WITH OTHER OFFERS OR PROMOTIONS.
INPUT INDEX CORRECTION: exactly 5 inputs attached: 1 SOLO, 2 DOUBLE, 3 PARTY, 4 ULTIMATE, 5 OFFICIAL LOGO. Old poster previously inspected: light cream parchment subtle kraft grain, fine gold framing. Snacks: carrot celery sticks; edamame pods; smoked string cheese sticks; golden curry puff turnovers; potato fries; tater tots potato bites; fried quarter corn ribs; red kimchi, each in little dark dish.

### Post
Use case: ads-marketing. Image chain: adapt this finished A5 menu into a SQUARE 1:1 Instagram/Facebook post. Output highest possible native resolution, ideally 2048x2048. Preserve all exact content, prices, 1/2/4/4 glass counts, brand logo, same kraft texture navy mustard palette, and all 8 snack images. Reflow to square with compact header, 2x2 combo sections, readable ingredient copy, eight snack thumbnails in a single row, happy hour and terms footer. Do not crop or omit content. Preserve photo detail and brand illustrations as closely as possible. Use Bricolage Grotesque and Commissioner typography. Exact copy:
COMBO SETS
GREAT BEER. GREAT BITES. BETTER TOGETHER.
SOLO COMBO | PERFECT FOR YOU | 199K
01 medium beer + Small Chicken Nuggets + Any 01 snack
DOUBLE COMBO | MADE FOR TWO | 315K
02 medium beers + Medium Chicken Nuggets + Any 01 snack
PARTY COMBO | MADE FOR FRIENDS | 585K
04 medium beers + Large Chicken Nuggets + Any 02 snacks
ULTIMATE FEAST COMBO | FOR THE ULTIMATE EXPERIENCE | 995K
04 medium beers + Large Chicken Nuggets + Sausage platter + Any 02 snacks
DAILY HAPPY HOUR | 6:00PM - 8:00PM | 15% OFF ALL MEDIUM OR LARGE BREWS
CHOOSE YOUR SNACK(S)
CARROTS & CELERY; EDAMAME; SMOKED STRING CHEESE; CURRY PUFFS; POTATO FRIES; TATER TOTS; FRIED CORN RIBS; KIMCHI
NOT TO BE COMBINED WITH OTHER OFFERS OR PROMOTIONS.

### Story
Use case: ads-marketing. Image chain: adapt attached A5 menu to a finished 9:16 vertical Instagram Facebook STORY artwork, target 2160x3840 highest possible native resolution. Reflow all content to taller canvas; use a 2x2 arrangement of combo sections and two rows of four snack dishes to keep labels readable. Preserve all photo details, brand logo, exactly 1/2/4/4 glasses, navy and gold ink, light cream kraft paper texture. Generous top and bottom safe areas 8% for Story controls, no essential text outside these. No omissions. Bricolage Grotesque headings and Commissioner body. Exact copy:
COMBO SETS
GREAT BEER. GREAT BITES. BETTER TOGETHER.
SOLO COMBO | PERFECT FOR YOU | 199K
01 medium beer + Small Chicken Nuggets + Any 01 snack
DOUBLE COMBO | MADE FOR TWO | 315K
02 medium beers + Medium Chicken Nuggets + Any 01 snack
PARTY COMBO | MADE FOR FRIENDS | 585K
04 medium beers + Large Chicken Nuggets + Any 02 snacks
ULTIMATE FEAST COMBO | FOR THE ULTIMATE EXPERIENCE | 995K
04 medium beers + Large Chicken Nuggets + Sausage platter + Any 02 snacks
DAILY HAPPY HOUR | 6:00PM - 8:00PM | 15% OFF ALL MEDIUM OR LARGE BREWS
CHOOSE YOUR SNACK(S)
CARROTS & CELERY; EDAMAME; SMOKED STRING CHEESE; CURRY PUFFS; POTATO FRIES; TATER TOTS; FRIED CORN RIBS; KIMCHI
NOT TO BE COMBINED WITH OTHER OFFERS OR PROMOTIONS.

