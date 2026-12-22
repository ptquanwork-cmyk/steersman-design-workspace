# Steersman Brewery — Website song ngữ ưu tiên Taproom

## Tóm tắt

- Xây website nhiều trang bằng Next.js, Sanity CMS và Vercel; domain chính `steersmanbrewery.com`.
- Tiếng Anh mặc định, chuyển EN/VI; homepage ưu tiên `Visit Taproom`, CTA phụ là `Wholesale`.
- Art direction “Nautical Poster”: đen, kem, vàng Steersman, texture in ấn và màu theo từng sản phẩm.
- Bronco dùng cho heading/nav/CTA; Geist Sans dùng cho nội dung dài.
- Không xây checkout, reservation engine, live Instagram sync hoặc stockist map ở v1.

## Trải nghiệm và nội dung

- Homepage theo thứ tự: age gate → hero Three.js → promotion/event hiện tại → taproom & giờ mở cửa → menu preview → product lineup → câu chuyện/giải thưởng → partner → wholesale → journal/careers/club.
- Navigation chính: Taproom, Menu, Drinks, Events, About, Wholesale. Menu phụ chứa Beer Club, Merch, Blog, Careers và Contact.
- Routes song ngữ:
  - `/{locale}/taproom`, `/menu`, `/drinks`, `/drinks/[slug]`
  - `/events`, `/blog`, `/about`, `/wholesale`
  - `/beer-club`, `/merch`, `/careers`, `/contact`
- Menu được dựng thành dữ liệu responsive, kèm ảnh món; không dùng ảnh PNG làm giao diện chính.
- Danh mục phân phối gồm 4 craft beers và 4 hard sodas. Easy Voyage Pilsner và Yuzu Lemon Hard Soda được đánh dấu `Taproom Exclusive`; Hop Water chỉ xuất hiện trong menu quán.
- `Current Menu.png` là nguồn chuẩn cho ABV, IBU, giá và dung tích. Packshot Mango 4.9% được xem là asset cũ và phải thay trước production; website dùng thông số 5.0%.
- Seed CMS với promotion tuần, nhưng có ngày hiệu lực/hết hạn. Sự kiện BBQ & Brews Fest 04–05/07/2026 tự chuyển archive sau ngày kết thúc.
- About sử dụng câu chuyện thành lập năm 2019 từ dự án trong dorm room; claim “150+ venues” để tắt mặc định tới khi owner xác nhận lại. [Nguồn website hiện tại](https://www.steersmanbrewery.com/)
- Hiển thị giải thưởng đã xác minh: Dark Horse Silver 2022 và 2023; Flying Bees Chairman’s Selection 2022. [Kết quả 2022](https://0501.nccdn.net/4_2/000/000/064/d40/asia-beer-championship-2022-results-brochure.pdf), [kết quả 2023](https://0501.nccdn.net/4_2/000/000/008/486/abc-2023-results-brochure.pdf)
- Partner wall dùng danh sách owner duyệt, seed từ Midway Saigon và Roadhouse Da Nang; có 2–3 partner spotlights, chưa có bản đồ.

## Thiết kế, motion và hình ảnh

- Hero dùng Three.js trực tiếp, không thêm React Three Fiber/GSAP:
  - Logo bánh lái giữ nguyên làm tâm.
  - Packshot PNG thật bố trí thành đội hình 2.5D.
  - Pointer/scroll “steer” qua lineup, có particle và chiều sâu nhẹ.
  - Poster tĩnh hiển thị ngay; canvas tải sau age gate.
  - Mobile, thiết bị yếu và `prefers-reduced-motion` dùng phiên bản tĩnh/giảm chuyển động.
- Logo `logo-steersman.png` luôn dùng nguyên bản, không redraw/recolor.
- GPT ImageGen tạo 12–16 asset:
  - 6–8 ảnh món dựa trên ảnh reference thật từ bếp.
  - 3–4 ingredient/texture visuals cho hop, honey, fruit và condensation.
  - 2–4 blog/event/section covers.
- Không generate logo, packshot giả, không gian taproom giả hoặc món chưa có reference. Ảnh quán và partner phải là ảnh thật.
- Xuất asset production thành WebP/AVIF responsive; giữ bản gốc trong workspace/CMS.

## CMS và tích hợp

- Sanity Studio đặt tại `/studio`; các model:
  - `siteSettings`, `taproom`, `drink`, `menuItem`
  - `promotion`, `event`, `partner`, `post`, `job`
- Nội dung có field `{ en, vi }`; thiếu tiếng Việt thì fallback English. Copy launch được AI tạo và publish trực tiếp; bài mới sau launch do staff nhập song ngữ.
- Promotion/event có `startAt`, `endAt`, recurrence, source URL và trạng thái tự động.
- Instagram chỉ được staff duyệt rồi upload vào CMS; không hotlink và không tự đồng bộ.
- Một API `POST /api/leads` nhận ba loại:
  - `wholesale`: thông tin doanh nghiệp, địa điểm, sản phẩm quan tâm, nhu cầu ước lượng và ghi chú.
  - `contact`: thông tin liên hệ, chủ đề và nội dung.
  - `club`: tên, email/điện thoại, thành phố và consent.
- API validate server-side, kiểm tra Cloudflare Turnstile + honeypot, tạo submission ID rồi gửi song song:
  - Wholesale → `sales@steersman-brewery.com`
  - Contact/Beer Club → `info@steersman-brewery.com`
  - Google Sheet `Steersman Website Leads` với ba tab tương ứng.
- Careers dùng `mailto:careers@steersman-brewery.com`; Merch là coming-soon page.
- Email gửi qua Resend; Google Sheet dùng service account. Thành công nếu ít nhất một đích nhận lead, lỗi còn lại được log cùng submission ID.
- Sanity webhook revalidate website sau khi publish.
- GA4 và Meta Pixel chỉ tải sau consent; đo Maps, call, Instagram DM, menu view, partner click và wholesale submit.

## Tuân thủ, kiểm thử và nghiệm thu

- Age gate lần đầu với nút “I confirm I am 18 or older”; chỉ lưu cookie xác nhận, không thu ngày sinh.
- Có cookie consent, privacy policy, responsible-drinking warning và thông báo không bán/cung cấp cho người dưới 18 tuổi. Thực hiện legal review trước launch theo [Luật 44/2019/QH14](https://vanban.chinhphu.vn/?docid=197311&pageid=27160) và [Nghị định 24/2020/NĐ-CP](https://vanban.chinhphu.vn/?docid=199236&pageid=27160).
- Test tự động tối thiểu cho locale fallback, promotion expiry, product availability và form validation.
- Browser QA tại 375px, 768px và 1440px: age gate, language switch, navigation, menu filters, Three.js/fallback, mọi form và CTA.
- Kiểm tra keyboard/focus, contrast, reduced motion, console/network errors và canvas không bị trắng.
- SEO gồm canonical, `hreflang`, sitemap, Open Graph và structured data cho taproom, product, event, article và job.
- Production chỉ launch sau khi có: full food menu, ảnh món reference, partner logos đã duyệt, packshot Mango mới, email aliases, Google Sheet/service account, Sanity/Vercel/Resend/Turnstile/GA4/Meta credentials và quyền DNS.
