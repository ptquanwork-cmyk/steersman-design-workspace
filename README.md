# Steersman Workspace

Toàn bộ thiết kế, hình ảnh, tài liệu và web của Steersman Brewery, đã sắp xếp để bàn giao.

**Tìm nhanh:** dùng bảng bên dưới, hoặc tải [MUC-LUC-Steersman.xlsx](MUC-LUC-Steersman.xlsx) (có link tới từng folder, Canva, web và bảng đường dẫn cũ sang mới).

| Nhóm | Folder | Nội dung |
|---|---|---|
| ELEMENT | [01-Elements](01-Elements) | Logo, font, ảnh sản phẩm, ảnh chụp: nguyên liệu để thiết kế |
| DESIGN | [02-Posters](02-Posters) | Poster, standee |
| DESIGN | [03-Menus](03-Menus) | Menu, table stand |
| DESIGN | [04-Brochures-Prices](04-Brochures-Prices) | Brochure, bảng giá, HoReCa |
| DESIGN | [05-Print-Packaging](05-Print-Packaging) | Nhãn, decal, sticker, name card |
| DESIGN | [06-Social-Events](06-Social-Events) | Post, story, video, booth theo sự kiện |
| WEB | [07-Web](07-Web) | Website và công cụ web |
| TÀI LIỆU | [08-Docs](08-Docs) | Tài liệu nội bộ, tasting notes, đào tạo |
| THAM KHẢO | [09-References](09-References) | Mẫu tham khảo |

## Quy tắc thương hiệu cần nhớ

- Logo, font, ảnh sản phẩm: lấy từ [Brand Kit 10/2026](01-Elements/Package%20to%20understand%20Steerman/Steersman-Marketing-Brand-Kit-2026-10-06).
- Sản phẩm: chỉ dùng nhãn mới (`07-Products-Transparent-8` và `new-cans/graded`). `01-Elements/Products` là nhãn cũ.
- Màu nền thương hiệu: Horizon `#003C71`, phẳng, không thêm glow hay grain.
- Logo đặt giữa, phía trên.
- File in: đúng khổ thành phẩm (A5 148x210, A4 210x297 mm). Nhà in từng trả lại file có bleed 3 mm.
- Font Bronco không có dấu tiếng Việt và ký tự `@`.

## Tải về máy

Chọn 1 trong 3 cách. Cả repo hơn 11 GB, nên thường chỉ cần cách 1 hoặc 2.

### Cách 1: tải 1 file (không cần cài gì)

1. Tìm design trong các bảng bên dưới, bấm vào link ở cột **Mở trước**. Cần file khác thì bấm tên dự án để mở folder.
2. Ở trang của file, bấm nút **Download raw file** (mũi tên xuống, góc phải phía trên file).

File PDF nặng có thể không xem trước được trên GitHub, nhưng vẫn tải về bình thường.

### Cách 2: tải 1 folder (nên dùng)

Làm 1 lần: cài [Git for Windows](https://git-scm.com/download/win), bấm Next hết. Máy Mac thì cài [Git](https://git-scm.com/download/mac) và [Git LFS](https://git-lfs.com).

Mở **PowerShell** (Mac: **Terminal**), dán lần lượt từng dòng:

```powershell
cd ~/Downloads
git lfs install
git config --global core.longpaths true
git clone --filter=blob:none --sparse https://github.com/ptquanwork-cmyk/steersman-design-workspace.git
cd steersman-design-workspace
git sparse-checkout set "03-Menus"
```

Folder nằm ở `Downloads/steersman-design-workspace`. Dòng cuối chọn folder cần tải:

- Nhiều nhóm: `git sparse-checkout set "03-Menus" "01-Elements"`
- Chỉ 1 dự án: `git sparse-checkout set "03-Menus/OTA Clubhouse Menu"`

| Folder | Dung lượng |
|---|---|
| 01-Elements | 0.8 GB |
| 02-Posters | 4.6 GB |
| 03-Menus | 0.3 GB |
| 04-Brochures-Prices | 0.9 GB |
| 05-Print-Packaging | 0.9 GB |
| 06-Social-Events | 3.4 GB |
| 07-Web | 0.2 GB |
| 08-Docs | 0.03 GB |
| 09-References | 0.3 GB |

### Cách 3: tải toàn bộ

Làm như cách 2, nhưng thay dòng cuối bằng `git sparse-checkout disable`. Máy cần trống khoảng 20 GB.

Không nên dùng nút **Code > Download ZIP**: file hơn 10 GB, đứt mạng là phải tải lại từ đầu, và 4 file lớn (3 menu 10/2026, 1 proposal cocktail) có thể chỉ là file rỗng vài trăm byte.

### Lấy bản mới nhất về sau

Mở PowerShell trong folder đã tải rồi chạy:

```powershell
git pull
```

Muốn sửa design thì copy file ra folder khác rồi sửa, để `git pull` không bị báo xung đột.

### Lỗi hay gặp

- **`git` is not recognized**: chưa cài Git, hoặc cài xong chưa đóng mở lại PowerShell.
- **Repository not found** hoặc trang báo 404: repo đang để private. Gửi username GitHub cho chủ repo (`ptquanwork-cmyk`) để được mời, chấp nhận lời mời trong email rồi thử lại.
- **Mở file chỉ thấy vài dòng chữ `version https://git-lfs...`**: chạy `git lfs install` rồi `git lfs pull`.

## Chạy lại script

- Mỗi dự án có `build.py` riêng, chạy bằng `py -3.12 build.py` trong folder dự án.
- Các dự án dùng chung ảnh và font của nhau, nên giữ nguyên cấu trúc folder.
- Một số script cũ còn đường dẫn `C:/Users/quanp/...`: thay bằng đường dẫn trên máy mới.
- File `.env` và zip không có trên GitHub. Xem sheet "Không có trên GitHub".

## 01-Elements

| Dự án | Nội dung | Mở trước | Online |
|---|---|---|---|
| [Brand Kit chính thức](01-Elements/Package%20to%20understand%20Steerman/Steersman-Marketing-Brand-Kit-2026-10-06) | Bộ nhận diện 10/2026: màu, chữ, logo, biển hiệu, ly, brochure, poster. BẮT ĐẦU TỪ ĐÂY | [OVERVIEW.jpg](01-Elements/Package%20to%20understand%20Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/OVERVIEW.jpg) |  |
| [Logo và font](01-Elements/Package%20to%20understand%20Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos) | Logomark, logotype, font Bronco, Bricolage Grotesque, Commissioner |  |  |
| [Ảnh 8 sản phẩm nền trong suốt](01-Elements/Package%20to%20understand%20Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/07-Products-Transparent-8) | PNG tách nền: 4 hard soda, 4 craft beer, nhãn mới |  |  |
| [Tài liệu gốc về Steersman](01-Elements/Package%20to%20understand%20Steerman) | Tóm tắt thương hiệu, icon pack, ảnh quán, pin, móc khoá, file nhãn soda | [brand-summary-1.png](01-Elements/Package%20to%20understand%20Steerman/brand-summary-1.png) |  |
| [Bộ 8 ly bia và soda](01-Elements/Glass%20Lineup) | Ly thuỷ thủ rót sẵn 8 vị, PNG trong suốt và 1 ảnh tổng | [Steersman-Glass-Lineup.png](01-Elements/Glass%20Lineup/output/Steersman-Glass-Lineup.png) |  |
| [Logo tròn nền vàng](01-Elements/Logo%20Beacon%20Badge) | Logomark đen trên nền Beacon, bản vector | [Steersman-Logo-Beacon-Badge.pdf](01-Elements/Logo%20Beacon%20Badge/Steersman-Logo-Beacon-Badge.pdf) |  |
| [Logo cũ và brand summary Asom](01-Elements/Logos%20and%20Brand%20Boards) | File logo ban đầu và PDF tóm tắt thương hiệu của Asom Studios | [Steersman Brewery  Asom Internal.pdf](01-Elements/Logos%20and%20Brand%20Boards/Steersman%20Brewery%20%20Asom%20Internal.pdf) |  |
| [Ảnh món ăn menu 10/2026](01-Elements/Food%20Photos%20-%20Menu%202026%20October) | 18 ảnh món chính và snack |  |  |
| [Ảnh chụp Wine and Dine (gốc)](01-Elements/SOURCE) | 18 ảnh thật chụp tại quán |  |  |
| [Ảnh chụp Wine and Dine](01-Elements/Wine%20and%20Dine) | 18 ảnh thật chụp tại quán |  |  |
| [Ảnh sản phẩm 05/2026](01-Elements/Product%20Photos%202026-05) | Ly bia, lon Tropical Punch, lon trên đá |  |  |
| [Ảnh sản phẩm (nhãn cũ)](01-Elements/Products) | Chai và lon nhãn cũ, standee | [Standee.pdf](01-Elements/Products/Standee.pdf) |  |
| [Script làm nét ảnh](01-Elements/Photo%20Enhance) | enhance.py: khử mờ, chỉnh màu, làm nét | [enhanced_compare.jpg](01-Elements/Photo%20Enhance/enhanced_compare.jpg) |  |

## 02-Posters

| Dự án | Nội dung | Mở trước | Online |
|---|---|---|---|
| [Poster món chính 60x120 cm](02-Posters/Main%20Dish%20Poster) | Nhiều phương án Long Menu. Khách chọn v11 | [Steersman-Long-Menu-Option-11-Ribbon-Stack-Flying-60x120cm-PRINT.pdf](02-Posters/Main%20Dish%20Poster/output/long-menu-flying-food/Steersman-Long-Menu-Option-11-Ribbon-Stack-Flying-60x120cm-PRINT.pdf) | [Canva](https://www.canva.com/design/DAHcudeYdnE/edit) |
| [Poster món ăn treo tường A2](02-Posters/Bar%20Wall%20Food%20Posters) | 5 poster A2 nền đen | [Steersman-Bar-Poster-A2-420x594mm-1-Captains-Fried-Karaage-Bites.pdf](02-Posters/Bar%20Wall%20Food%20Posters/output/PDF/Steersman-Bar-Poster-A2-420x594mm-1-Captains-Fried-Karaage-Bites.pdf) |  |
| [Poster combo siêu thị A3](02-Posters/Mart%20Combo%20Posters) | Combo 4 soda và 4 bia, bản EN và VI | [Steersman-Hard-Soda-Poster-VI.pdf](02-Posters/Mart%20Combo%20Posters/Steersman%20Mart%20Posters/Ti%E1%BA%BFng%20Vi%E1%BB%87t/Steersman-Hard-Soda-Poster-VI.pdf) |  |
| [Poster On Tap A3](02-Posters/Steersman-On-Tap-Posters-2026-11-07) | 10 poster vòi bia theo từng vị, kèm sticker tròn Yuzu Lemon | [Steersman-On-Tap-02-Dark-Horse-A3-297x420mm.pdf](02-Posters/Steersman-On-Tap-Posters-2026-11-07/PDF-in-A3/Steersman-On-Tap-02-Dark-Horse-A3-297x420mm.pdf) |  |
| [Poster Mayflower x Steersman A4](02-Posters/Mayflower%20Hard%20Soda) | Hard soda on tap, v6 có giá | [Mayflower-x-Steersman-Hard-Soda-Poster-A4-210x297mm.pdf](02-Posters/Mayflower%20Hard%20Soda/output/Mayflower-x-Steersman-Hard-Soda-Poster-A4-210x297mm.pdf) |  |
| [Poster Grandma Vượng A5](02-Posters/Grandma%20Vuong%20Poster) | Dark Horse và Flying Bees, EN và VI | [Steersman-x-Grandma-Vuong-A5-148x210mm-VI.pdf](02-Posters/Grandma%20Vuong%20Poster/output/Steersman-x-Grandma-Vuong-A5-148x210mm-VI.pdf) |  |
| [Poster Missteak A5](02-Posters/Missteak%20Poster) | Flying Bees, EN và VI | [Steersman-x-Missteak-Flying-Bees-A5-148x210mm-VI.pdf](02-Posters/Missteak%20Poster/output/PDF/Steersman-x-Missteak-Flying-Bees-A5-148x210mm-VI.pdf) |  |
| [Poster Vietnom A5](02-Posters/Vietnom%20Collab) | Flying Bees x Vietnom, EN và VI | [Steersman-x-Vietnom-Flying-Bees-A5-148x210mm-VI.pdf](02-Posters/Vietnom%20Collab/output/PDF/Steersman-x-Vietnom-Flying-Bees-A5-148x210mm-VI.pdf) |  |
| [Poster Tropical Home A4](02-Posters/Tropical%20Home%20A4) | Craft beer, 2 trang | [Steersman-x-Tropical-Home-Craft-Beer-A4.pdf](02-Posters/Tropical%20Home%20A4/Steersman-x-Tropical-Home-Craft-Beer-A4.pdf) |  |
| [Country BBQ (v7, mới nhất)](02-Posters/Dis%20poster/output/Country-BBQ-v7-Panoma) | Poster Country BBQ x Steersman, địa chỉ Panoma | [Country-BBQ-x-Steersman_A5-v7-148x210mm.pdf](02-Posters/Dis%20poster/output/Country-BBQ-v7-Panoma/Country-BBQ-x-Steersman_A5-v7-148x210mm.pdf) |  |
| [Poster quán: Moto Garden, Weavers, Murphys](02-Posters/Dis%20poster/output/pdf) | Poster hard soda và craft beer cho từng quán, sticker fish-eye |  |  |
| [Poster Corner Village A5](02-Posters/Dis%20poster/output/corner-village) | Bản dọc A5, vector và PNG 600 dpi | [Corner-Village-A5-Portrait-preview.png](02-Posters/Dis%20poster/output/corner-village/Corner-Village-A5-Portrait-preview.png) |  |
| [Standee Hoppy Monster](02-Posters/Hoppy%20Monster%20Standee) | Standee cắt hình, v8 80x170 cm là bản cuối trong chuỗi | [01-PRINT-TRIM-CMYK-800x1700mm.pdf](02-Posters/Hoppy%20Monster%20Standee/output/Hoppy-Monster-80x170cm-CLEAN-v8-2026-10-20/01-PRINT-PDF/01-PRINT-TRIM-CMYK-800x1700mm.pdf) |  |
| [Postcard, menu nhỏ, name card (07/2026)](02-Posters/Des%203) | Thử nghiệm poster, postcard, menu A5, name card | [Steersmans-A5-Menu-Editorial.pdf](02-Posters/Des%203/Small%20Menu/output/pdf/Steersmans-A5-Menu-Editorial.pdf) |  |
| [Poster dải sản phẩm 06/2026](02-Posters/Craft%20Beer%20Range%20Poster%202026-06) | Poster cả dòng bia và soda | [Source (3).png](02-Posters/Craft%20Beer%20Range%20Poster%202026-06/Source%20%283%29.png) |  |
| [Poster đợt đầu 06/2026](02-Posters/Posters%202026-06%20%28first%20set%29) | 6 poster thử nghiệm: nhận diện, craft story, ưu đãi | [06-steersman-refreshing-deals-reference-style.png](02-Posters/Posters%202026-06%20%28first%20set%29/06-steersman-refreshing-deals-reference-style.png) |  |
| [Kho poster và menu cho quán phân phối](02-Posters/Dis%20poster) | Script và file nguồn dùng chung cho các quán (font, ly, nhãn) |  |  |
| [Menu quán 10/2026 (A5)](02-Posters/Dis%20poster/output/menu-october-2026) | Menu đầy đủ 2 trang | [Steersman-October-2026-A5.pdf](02-Posters/Dis%20poster/output/menu-october-2026/Steersman-October-2026-A5.pdf) |  |
| [Menu quán 10/2026 (1 trang)](02-Posters/Dis%20poster/output/menu-october-2026-onepage) | Bản gọn 1 trang | [Steersman-October-2026-One-Page-A5.pdf](02-Posters/Dis%20poster/output/menu-october-2026-onepage/Steersman-October-2026-One-Page-A5.pdf) |  |
| [Combo menu A5 (bia thật)](02-Posters/Dis%20poster/output/combo-current-snacks-real-beers) | Combo snack và bia | [Steersman-Combo-Current-Snacks-Real-Beers-A5.pdf](02-Posters/Dis%20poster/output/combo-current-snacks-real-beers/Steersman-Combo-Current-Snacks-Real-Beers-A5.pdf) |  |
| [Combo menu A5 (ly premium)](02-Posters/Dis%20poster/output/combo-premium-glasses-a5) | Phương án ly premium | [Steersman-Combo-Premium-Glasses-A5.pdf](02-Posters/Dis%20poster/output/combo-premium-glasses-a5/Steersman-Combo-Premium-Glasses-A5.pdf) |  |
| [Menu bia và soda A5 giá 125K](02-Posters/Dis%20poster/output/final) | Craft beer và hard soda, EN và VI | [Steersman-Craft-Beer-A5-EN-VI-125k.pdf](02-Posters/Dis%20poster/output/final/Steersman-Craft-Beer-A5-EN-VI-125k.pdf) |  |

## 03-Menus

| Dự án | Nội dung | Mở trước | Online |
|---|---|---|---|
| [Menu bia Amorano A5](03-Menus/Amorano%20Menu) | 2 mặt, để bàn, gợi ý món kèm | [Steersman-x-Amorano-Beer-Menu-A5-148x210mm.pdf](03-Menus/Amorano%20Menu/output/Steersman-x-Amorano-Beer-Menu-A5-148x210mm.pdf) |  |
| [Menu KHUI](03-Menus/KHUI%20Menu) | Menu A3 và 2 table talker A5 | [KHUI-Menu-A3-297x420mm.pdf](03-Menus/KHUI%20Menu/output/KHUI-Menu-A3-297x420mm.pdf) |  |
| [Menu hard soda Last Hope A4 và A5](03-Menus/Last%20Hope%20Menu) | 4 hard soda lon nhãn mới, giá 90,000đ, EN và VI | [Steersman-x-Last-Hope-Hard-Soda-Menu-A5-148x210mm-VI.pdf](03-Menus/Last%20Hope%20Menu/output/Steersman-x-Last-Hope-Hard-Soda-Menu-A5-148x210mm-VI.pdf) |  |
| [Menu hard soda OTA Clubhouse A5](03-Menus/OTA%20Clubhouse%20Menu) | Nền đen cam theo logo OTA, Tropical 95,000đ, còn lại 90,000đ, EN và VI | [Steersman-x-OTA-Clubhouse-Hard-Soda-Menu-A5-148x210mm-VI.pdf](03-Menus/OTA%20Clubhouse%20Menu/output/Steersman-x-OTA-Clubhouse-Hard-Soda-Menu-A5-148x210mm-VI.pdf) |  |
| [Menu hard soda A4](03-Menus/Hard%20Soda%20Menu) | 4 hard soda lon nhãn mới, để trống giá, EN và VI | [Steersman-Hard-Soda-Menu-A4-210x297mm-VI.pdf](03-Menus/Hard%20Soda%20Menu/output/Steersman-Hard-Soda-Menu-A4-210x297mm-VI.pdf) |  |
| [Table talker Cap'n Jack's Geordie Brown Ale A5](03-Menus/Union%20Jacks%20Table%20Talker) | White-label cho Union Jack's, không có logo Steersman. Bản chai và bản draft, trang 1 EN, trang 2 VI | [Capn-Jacks-Geordie-Brown-Ale-Table-Talker-A5-148x210mm.pdf](03-Menus/Union%20Jacks%20Table%20Talker/output/Capn-Jacks-Geordie-Brown-Ale-Table-Talker-A5-148x210mm.pdf) |  |
| [Tem dán menu A6 Garden](03-Menus/A6%20Garden%20Menu%20Sticker) | Tem trắng 175x13 mm theo font menu của quán: Peach và Pink Guava, giá để trống | [Steersman-x-A6-Garden-Sticker-White-Peach-175x13mm.pdf](03-Menus/A6%20Garden%20Menu%20Sticker/output/Steersman-x-A6-Garden-Sticker-White-Peach-175x13mm.pdf) |  |
| [Menu hard soda Mã Beer](03-Menus/Ma%20Beer%20Menu) | A4 và A5, EN và VI | [Ma-Beer-Hard-Soda-VI-A5-148x210mm.pdf](03-Menus/Ma%20Beer%20Menu/output/Ma-Beer-Hard-Soda-VI-A5-148x210mm.pdf) |  |
| [Standee bàn AJO](03-Menus/AJO%20Table%20Stand) | A2, A4, A5 | [AJO-Table-Stand-On-Tap-A5-148x210mm.pdf](03-Menus/AJO%20Table%20Stand/AJO-Table-Stand-On-Tap-A5-148x210mm.pdf) |  |
| [Menu cũ](03-Menus/Old%20Menus) | Ảnh menu cũ và menu event | [Menu Event.pdf](03-Menus/Old%20Menus/Menu%20Event.pdf) |  |

## 04-Brochures-Prices

| Dự án | Nội dung | Mở trước | Online |
|---|---|---|---|
| [Brochure 3 miền](04-Brochures-Prices/New%20Brochures) | Nguồn, web và PDF brochure Sài Gòn, Central, Northern, giá 2027 | [steersman-brochure-saigon-prices](04-Brochures-Prices/New%20Brochures/steersman-brochure-saigon-prices) |  |
| [Web brochure Sài Gòn](04-Brochures-Prices/New%20Brochures/steersman-brochure-saigon-prices) | Site tĩnh kèm PDF tải về |  | [Web](https://steersman-brochure-sg.vercel.app) |
| [Web brochure Central](04-Brochures-Prices/New%20Brochures/steersman-brochure-central-prices) | Site tĩnh kèm PDF tải về |  | [Web](https://brochure-central.vercel.app) |
| [Web brochure Northern](04-Brochures-Prices/New%20Brochures/steersman-brochure-northern-prices) | Site tĩnh kèm PDF tải về |  | [Web](https://brochure-northern-prices.vercel.app) |
| [Bảng giá 2027](04-Brochures-Prices/Price%20List%202027) | 3 miền và bản không ghi miền. Giá nằm ở PRICES trong build.py | [Steersman-Price-List-2027.pdf](04-Brochures-Prices/Price%20List%202027/output/Steersman-Price-List-2027.pdf) |  |
| [Tờ gấp HoReCa 2027](04-Brochures-Prices/HoReCa%202027) | 3 miền, EN và VI, giá keg 2027 | [Steersman-HoReCa-2027-Central-VI.pdf](04-Brochures-Prices/HoReCa%202027/Steersman-HoReCa-2027/Steersman-HoReCa-2027-Central-VI.pdf) |  |
| [Brochure Đài Loan](04-Brochures-Prices/Brochure%20Taiwan) | Bản tiếng Trung phồn thể, 19 trang, không giá, giữ thiết kế cũ | [Steersman-Brochure-Taiwan-ZH-TW.pdf](04-Brochures-Prices/Brochure%20Taiwan/output/Steersman-Brochure-Taiwan-ZH-TW.pdf) |  |
| [Brochure bản đầu 07/2026](04-Brochures-Prices/Brochures%20v1%202026-07) | Ảnh key visual và site bản đầu | [steersman-fresh-in-every-sip-grab-go-refresh-v6.png](04-Brochures-Prices/Brochures%20v1%202026-07/output/steersman-fresh-in-every-sip-grab-go-refresh-v6.png) |  |

## 05-Print-Packaging

| Dự án | Nội dung | Mở trước | Online |
|---|---|---|---|
| [Decal bọc tủ bia (kegerator)](05-Print-Packaging/Kegerator%20Wrap) | Dải 2440x970 mm quấn 4 mặt, có web xem 3D | [PDF](05-Print-Packaging/Kegerator%20Wrap/PDF) | [Web](https://steersman-kegerator-wrap.vercel.app) |
| [Decal tủ lạnh](05-Print-Packaging/Steersman-Fridge-Decal-2026-11-06) | 2 concept: The Helm và The Crew | [A2-01-Hop-den_550x270.pdf](05-Print-Packaging/Steersman-Fridge-Decal-2026-11-06/A-The-Helm-v2/A2-01-Hop-den_550x270.pdf) |  |
| [Neck hanger và shelf wobbler](05-Print-Packaging/Neck%20Hanger) | Thẻ treo cổ chai, wobbler tròn 100x115 mm | [Steersman-Shelf-Wobblers-100x115mm.pdf](05-Print-Packaging/Neck%20Hanger/output-wobbler/Steersman-Shelf-Wobblers-100x115mm.pdf) |  |
| [Nhãn chai Geordie Brown Ale](05-Print-Packaging/Union%20Jacks%20Label) | White-label Union Jacks. Option 3, 68x93.5 mm, có ô trống in NSX / HSD. Table talker trong folder này là v1 cũ. Bản mới ở 03-Menus/Union Jacks Table Talker | [UJ-Geordie-Brown-Ale-Label-with-Dates-68x93.5mm.pdf](05-Print-Packaging/Union%20Jacks%20Label/UJ-Label-with-Dates-and-Table-Talker/Label%2068x93.5mm/UJ-Geordie-Brown-Ale-Label-with-Dates-68x93.5mm.pdf) |  |
| [Nhãn lon hard soda](05-Print-Packaging/Steersman-Hard-Soda-Can-Labels-2026-11-08) | 204x88 mm, vector và PNG 600 dpi | [Steersman-Hard-Soda-Can-Labels-204x88mm-vector.pdf](05-Print-Packaging/Steersman-Hard-Soda-Can-Labels-2026-11-08/Steersman-Hard-Soda-Can-Labels-204x88mm-vector.pdf) |  |
| [Sticker tròn craft beer](05-Print-Packaging/Steersman-Craft-Beer-Fish-Eye-2026-10-25) | 80 mm, 4 loại bia | [Preview.jpg](05-Print-Packaging/Steersman-Craft-Beer-Fish-Eye-2026-10-25/Preview.jpg) |  |
| [Vòng cổ keg Hoppy Monster](05-Print-Packaging/Keg%20Collar%20Hoppy%20Monster) | Nhãn vòng cổ keg có lịch ngày | [Logo (5).png](05-Print-Packaging/Keg%20Collar%20Hoppy%20Monster/Logo%20%285%29.png) |  |
| [Name card và túi mẫu](05-Print-Packaging/Business%20Card) | Name card đen vàng bản vector, túi đựng mẫu | [Steersman-Name-Card.pdf](05-Print-Packaging/Business%20Card/output/pdf/Steersman-Name-Card.pdf) |  |
| [Postcard](05-Print-Packaging/Postcard) | File postcard và ảnh sản phẩm | [Postcard.pdf](05-Print-Packaging/Postcard/Postcard.pdf) |  |

## 06-Social-Events

| Dự án | Nội dung | Mở trước | Online |
|---|---|---|---|
| [Ảnh lon nhãn mới nhất](06-Social-Events/Xmas%20Carousel%2025.12/new-cans/graded) | Lon soda 330 ml nhãn mới, đã chỉnh màu, nền trong suốt | [peach.png](06-Social-Events/Xmas%20Carousel%2025.12/new-cans/graded/peach.png) |  |
| [Xmas carousel và story](06-Social-Events/Xmas%20Carousel%2025.12) | Post, story Giáng Sinh, nguồn ảnh lon và chai mới | [Steersman-Xmas-Post.pdf](06-Social-Events/Xmas%20Carousel%2025.12/canva/Steersman-Xmas-Post.pdf) | [Canva](https://www.canva.com/design/DAHcAngMPRU/edit) |
| [3 poster Xmas theo ref](06-Social-Events/Xmas%20Canva%2025.12) | Cây sách, lịch advent, hộp quà | [canva-3-pages.png](06-Social-Events/Xmas%20Canva%2025.12/export/canva-3-pages.png) | [Canva](https://www.canva.com/design/DAHdrm8Iz20/edit) |
| [Clip Xmas đổi sản phẩm](06-Social-Events/Des%20Clip%20Aset) | Video 4 chai, 4 lon, nhạc Jingle Bells | [steersman_xmas_swap.mp4](06-Social-Events/Des%20Clip%20Aset/out/steersman_xmas_swap.mp4) |  |
| [Tap Takeover x HoD 10.12](06-Social-Events/Tap%20Takeover%2010.12) | Poster và teaser, bản thường và bản vàng | [Steersman-x-HoD-Tap-Takeover-1x1.png](06-Social-Events/Tap%20Takeover%2010.12/out/Steersman-x-HoD-Tap-Takeover-1x1.png) | [Canva](https://www.canva.com/design/DAHcl_aghhE/edit) |
| [Teaser HoD (bản đầu)](06-Social-Events/HOD%20Tap%20Takeover%2010.12) | Teaser 4 kích thước | [HOD-x-Steersman-Teaser-post-1x1.png](06-Social-Events/HOD%20Tap%20Takeover%2010.12/output/HOD-x-Steersman-Teaser-post-1x1.png) |  |
| [DJ Night](06-Social-Events/DJ%20Nights) | Các đêm DJ 24.10, 07.11, 11.11, 05.12 | [Steersman-DJ-Night-05Dec-Story-1080x1920.png](06-Social-Events/DJ%20Nights/Steersman-DJ-Night-Claszy-B-x-Souto-2026-12-05/Steersman-DJ-Night-05Dec-Story-1080x1920.png) | [Canva](https://www.canva.com/design/DAHcltKDS5Y/edit) |
| [Halloween 2026](06-Social-Events/Halloween%202026) | Post, story, carousel, cover Facebook, bản nhà tài trợ | [Steersman-Halloween-v7](06-Social-Events/Halloween%202026/Steersman-Halloween-v7) |  |
| [Event 10.10 (Yeshi, Wayne)](06-Social-Events/Event%2010.10) | Social pack Steersman, Yeshi và poster Wayne V1 đến V8 | [Wayne-V8-PRINT-54.5x74.5cm.pdf](06-Social-Events/Event%2010.10/Yeshi-Wayne/Wayne-Poster/V8-Print-54.5x74.5cm/Wayne-V8-PRINT-54.5x74.5cm.pdf) |  |
| [Tuesday Mega Chicken](06-Social-Events/Tuesday%20Mega%20Chicken) | Ji Pai và Wayne, post và story | [output](06-Social-Events/Tuesday%20Mega%20Chicken/output) | [Canva](https://www.canva.com/design/DAHcXc0f8d8/edit) |
| [Wine Wednesday carousel](06-Social-Events/Wine%20Wednesday) | 4 slide 1080x1350 | [out](06-Social-Events/Wine%20Wednesday/out) | [Canva](https://www.canva.com/design/DAHcZfCF428/edit) |
| [Wine and Dine post](06-Social-Events/Wine%20and%20Dine%20Post) | Chỉ dùng ảnh thật, kèm các ảnh tách nền | [Wine-Dine-story.png](06-Social-Events/Wine%20and%20Dine%20Post/out/Wine-Dine-story.png) | [Canva](https://www.canva.com/design/DAHdrQIYILQ/edit) |
| [Retail Partners](06-Social-Events/Retail%20Partners) | 2 slide IG: Find us và 31 cửa hàng | [output](06-Social-Events/Retail%20Partners/output) |  |
| [Culture Day 24.11](06-Social-Events/Culture%20Day%2024.11) | Post và story | [Steersman-Culture-Day-2411-Photo-IG-Post-1080x1350.png](06-Social-Events/Culture%20Day%2024.11/output/Steersman-Culture-Day-2411-Photo-IG-Post-1080x1350.png) |  |
| [Teacher Day 20.11](06-Social-Events/Teacher%20Day%2020.11) | Post và story | [output](06-Social-Events/Teacher%20Day%2020.11/output) |  |
| [4 July](06-Social-Events/4%20July) | Poster A3 DJ và sản phẩm | [Poster-A3-integrated-DJ-products.png](06-Social-Events/4%20July/Poster-A3-integrated-DJ-products.png) |  |
| [Booth Lets Nhậu: thiết kế](06-Social-Events/LetsNHAU%20Des) | Artwork booth, bản final, mô hình 3D và web | [Real Final](06-Social-Events/LetsNHAU%20Des/Real%20Final) | [Web](https://steersman-booth-3d.vercel.app) |
| [Booth Lets Nhậu: brief](06-Social-Events/Lets%20Nhau) | Brief, kế hoạch booth | [Steersman Booth Plan](06-Social-Events/Lets%20Nhau/Steersman%20Booth%20Plan) |  |
| [World Cup và catalog A5](06-Social-Events/Distribute%20Des) | Post chung kết World Cup, catalog, banner bàn | [steersman-a5-product-catalog.pdf](06-Social-Events/Distribute%20Des/output/pdf/steersman-a5-product-catalog.pdf) |  |
| [Post tuyển dụng](06-Social-Events/Steersman-Hiring-2026-11-05) | Post tuyển dụng 11/2026 |  |  |

## 07-Web

| Dự án | Nội dung | Mở trước | Online |
|---|---|---|---|
| [Website và Odoo](07-Web/Steerman%20Website) | Landing, site Next.js, tích hợp Odoo, demo vận hành | [plan.md](07-Web/Steerman%20Website/plan.md) | [Web](https://steersman-site.vercel.app) |
| [Hard Soda Color Studio](07-Web/hard-soda-color-studio) | Công cụ đổi màu nhãn hard soda |  | [Web](https://steersman-hard-soda-color-studio.vercel.app) |
| [Design dashboard](07-Web/design-dashboard) | Trang tổng quan thương hiệu và style guide | [Style.md](07-Web/design-dashboard/Style.md) | [Web](https://steersman-brewery-design-dashboard.vercel.app) |

## 08-Docs

| Dự án | Nội dung | Mở trước | Online |
|---|---|---|---|
| [Tasting notes cho nhân viên](08-Docs/Steersman-Tasting-Notes-Staff-Guide-2026-11-17) | EN, VN và song ngữ | [Steersman-Tasting-Notes-EN-VN.pdf](08-Docs/Steersman-Tasting-Notes-Staff-Guide-2026-11-17/Steersman-Tasting-Notes-EN-VN.pdf) |  |
| [Staff training guide Quy Nhơn](08-Docs/Steersman_Staff_Training_Guide-v2-QuyNhon%20%281%29.docx) | Tài liệu đào tạo nhân viên |  |  |
| [Tasting pack Peach](08-Docs/Steersman-Peach-Hard-Soda-Tasting-Pack-2026-11-08) | Tasting notes và nhãn lon cũ | [1-Peach-Hard-Soda-Tasting-Notes.pdf](08-Docs/Steersman-Peach-Hard-Soda-Tasting-Pack-2026-11-08/1-Peach-Hard-Soda-Tasting-Notes.pdf) |  |
| [Checklist chụp ảnh hằng tuần](08-Docs/Photoshoot%20Checklist) | Bản PDF và DOCX | [Steerman_Photoshoot_Checklist_Weekly_Promotion_2026-06-11.pdf](08-Docs/Photoshoot%20Checklist/Steerman_Photoshoot_Checklist_Weekly_Promotion_2026-06-11.pdf) |  |
| [Script cũ 06/2026](08-Docs/tools) | Script tạo checklist và poster đợt đầu |  |  |

## 09-References

| Dự án | Nội dung | Mở trước | Online |
|---|---|---|---|
| [Đề xuất chụp cocktail](09-References/Classic%20Cocktails%20Shot%20Proposal) | Proposal và ảnh tham khảo góc chụp | [Classic_Cocktails_Social_Launch_Proposal_v3_Visual_Shot_References.pptx](09-References/Classic%20Cocktails%20Shot%20Proposal/Classic_Cocktails_Social_Launch_Proposal_v3_Visual_Shot_References.pptx) |  |
| [Ảnh tham khảo lẻ](09-References/Loose%20Images) | Mẫu poster bia và mẫu nhận diện của hãng khác |  |  |

