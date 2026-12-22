const pairs = [
['Duyệt tất cả màu','Browse all colors'],['Khám phá mọi bộ phối','Explore all palettes'],['Chỉnh mọi màu trên nhãn','Edit every label color'],['Trộn ngẫu nhiên nền cả 4 vị','Shuffle all 4 backgrounds'],
['Thư viện màu','Color library'],['Bộ phối nền và các màu riêng lẻ.','Background palettes and individual colors.'],['Bộ phối đầy đủ','Full palettes'],['Màu đơn','Single colors'],['Nhóm màu','Color family'],['Tất cả phong cách','All styles'],
['Đậm và sâu','Deep & rich'],['Rực rỡ và rõ nét','Bold & vivid'],['Nhẹ và pastel','Soft & pastel'],['Màu đất trầm','Earth & muted'],['Neon nổi bật','Neon & punchy'],['Trung tính và đơn sắc','Neutral & monochrome'],
['Preview trực tiếp. Bạn có thể thử nhiều màu liên tiếp.','Live preview. Choose as many colors as you like.'],['Trộn bộ phối ↻','Shuffle palette ↻'],['Hiện đầy đủ mọi mã HEX','All HEX codes are shown'],
['Toàn bộ màu trên nhãn','Every color on your label'],['Đổi màu và giữ nguyên hình dạng vector cùng kiểu chữ gốc.','Change colors while preserving the original vector shapes and lettering.'],
['Màu đang chọn','Selected color'],['Khôi phục màu đang chọn','Restore selected color'],['Chỉnh sắc độ cả nhãn','Shift the entire label'],['Điều chỉnh tương đối từ bộ màu hiện tại.','Relative adjustments from your current colors.'],
['Khôi phục nhãn gốc của vị này','Restore this original label'],['Màu nền và các màu mực gốc','Background + original ink colors'],['Màu nền','Background'],
['Tông màu','Hue'],['Độ bão hòa','Saturation'],['Độ sáng','Lightness'],['Bảng mã màu CSV đầy đủ','Full color codes CSV'],['Cả 4 vị · HEX, RGB và HSL của từng màu','All 4 flavors · HEX, RGB and HSL for every color'],
['Vector gốc. Có thể chỉnh riêng màu nền và màu artwork.','Original vectors. Background and artwork colors can be edited separately.'],
['Màu sẽ đổi ở mọi nơi dùng chung, gồm chữ, hình minh họa và mã vạch. Kiểm tra độ rõ trước khi in.','A color changes everywhere it appears, including shared text, illustration and barcode colors. Check readability before printing.'],
['Đã tạo bộ màu nền mới.','New background palette generated.'],['Chế độ thư viện','Library view'],['Điều chỉnh HSL của nền','Background HSL controls'],
['Nhãn hiện tại','Current label preview'],['Preview màu nhãn trực tiếp','Live label color preview'],
['Bốn nhãn vector gốc, 204 × 88 mm. Chỉnh nền riêng hoặc dùng phần nâng cao để chỉnh từng màu mực. Hình dạng vector, kiểu chữ và bố cục giữ nguyên.','Four original vector labels, 204 × 88 mm. Edit the background independently, or use the advanced editor to adjust every original ink color. Vector shapes, lettering and layout stay intact.'],
['Nhãn gốc · 4 hương vị','Original labels · 4 flavors'],
['Thử sắc mới. Giữ nguyên chất.','New color. Same Steersman.'],
['Đổi màu nền, đặt lên kệ và tìm cách để lon nổi bật hơn.','Explore new backgrounds. See what stands out on the shelf.'],
['Xuất thiết kế','Export design'],['Chọn hương vị','Choose a flavor'],['Màu nền của bạn','Your background color'],['Đặt lại','Reset'],['Chọn màu nền','Choose background color'],['MÃ HEX','HEX COLOR'],
['Chỉ thay nền. Artwork được giữ nguyên.','Background only. Original artwork stays intact.'],
['Thử nhanh cả bộ','Try a full palette'],['Mỗi bộ gợi ý một màu cho từng hương vị.','One suggested background for each of the four flavors.'],
['Khôi phục cả bộ về nhãn gốc','Restore all original colors'],['Đang kiểm tra độ tương phản','Checking contrast'],
['Chữ chính tương đối rõ trên nền','Main lettering is reasonably clear'],['Có chi tiết cần kiểm tra độ rõ','Some details may lose contrast'],
['Một số chữ hoặc nét màu có thể chìm. Hãy xem nhãn 2D ở kích thước thật và thử bản in.','Some lettering or colored details may blend in. Review the 2D label at actual size and check a printed sample.'],
['Tiếp tục đối chiếu trong tủ lạnh. Tỷ lệ này chỉ tham khảo cho màu RGB, không đo khả năng nổi bật trên kệ.','Check the fridge view next. These RGB ratios are a guide to readability, not a measure of shelf visibility.'],
['Lon 3D','3D can'],['Nhãn 2D','2D label'],['Trong tủ lạnh','In the fridge'],['So sánh','Compare'],['ARTWORK TRẢI PHẲNG','UNWRAPPED ARTWORK'],
['Toàn bộ nhãn gốc, bao gồm mặt trước, nội dung bên hông và mã vạch.','The complete original wrap, including the front artwork, side copy and barcode.'],
['Ánh sáng studio','Soft studio lighting'],['Màu RGB · Không thêm ánh sáng','RGB color · No simulated lighting'],
['Kéo để xoay 360° · Cuộn để phóng to','Drag to rotate 360° · Scroll to zoom'],['Kéo để đổi góc kệ · Cuộn để phóng to','Drag to adjust the view · Scroll to zoom'],
['SVG vector gốc · Tỷ lệ 204 × 88 mm','Original vector artwork · 204 × 88 mm'],
['Xem cả 4 vị','View all 4 flavors'],['Xem riêng một vị','View a single flavor'],['Xem bộ nhãn gốc','Show original labels'],['Trở lại màu đang thử','Back to your colors'],
['Xoay lon','Rotate can'],['TRƯỚC','BEFORE'],['SAU','AFTER'],['Nhãn gốc','Original label'],['Màu đang thử','Your color'],
['Bối cảnh','Scene'],['Tủ quầy bar · nền tối','Bar fridge · dark interior'],['Tủ cửa hàng · nền sáng','Retail fridge · light interior'],['Kệ nhiều sản phẩm','Mixed product shelf'],
['Ánh sáng','Lighting'],['LED lạnh','Cool LED'],['Trung tính','Neutral'],['Ánh vàng','Warm light'],['Số lon','Can count'],['Sắp xếp','Arrangement'],['Cả 4 hương vị','All 4 flavors'],['Chỉ vị đang chọn','Selected flavor only'],
['Thay đổi được lưu trên trình duyệt','Changes are saved in this browser'],['Đã lưu màu trên trình duyệt này','Colors saved in this browser'],['Chế độ riêng tư · dùng link để lưu màu','Private browsing · use a link to save colors'],['Artwork gốc · Màu RGB','Original artwork · RGB color'],
['Bốn vị. Một bộ nhận diện.','Four flavors. One identity.'],['Chọn một vị để tiếp tục thử màu.','Select a flavor to keep exploring.'],
['Màu trên màn hình và ánh sáng tủ là mô phỏng. Đối chiếu bản in thử trên vật liệu nhãn thực tế trước khi sản xuất.','Screen colors and fridge lighting are simulated. Check a printed sample on the actual label material before production.'],
['Thông tin nhãn gốc','About the original labels'],['Thông tin nhãn gốc ↗','About the original labels ↗'],['Thông tin nhãn và mô phỏng','About the labels and simulation'],['Nhãn gốc & độ chính xác','Original labels & accuracy'],['Đóng','Close'],
['Đang dùng','Source file:'],[', bản mới nhất tìm thấy trong workspace, ngày sửa 10/08/2026.',', the latest version found in the workspace, last modified August 10, 2026.'],
['Artwork','Artwork'],['4 trang vector gốc, 204 × 88 mm. Chỉ thay fill của một hình nền toàn trang. Chữ, logo, hình minh họa, mã vạch và bố cục giữ nguyên.','Four original vector labels, 204 × 88 mm. Only the fill of a single full-page background changes. Lettering, logos, illustrations, barcodes and layout stay intact.'],
['Lon 330 ml, mô phỏng dáng lon theo ảnh tham chiếu. Artwork được quấn một vòng liên tục, có đường nối ở mặt sau. Tỷ lệ thân lon là tham chiếu, chưa phải thông số khuôn sản xuất.','A 330 ml can modeled from the supplied reference. The complete artwork wraps continuously, with a seam at the back. Can proportions are indicative, not production tooling dimensions.'],
['Màu sắc','Color accuracy'],['2D thể hiện màu RGB trực tiếp. 3D và tủ lạnh thêm mô phỏng ánh sáng, bóng đổ, độ bóng. Không thay thế bản in CMYK/Pantone trên vật liệu thật.','2D shows RGB colors directly. The 3D and fridge views add simulated lighting, shadows and surface reflection. They do not replace a CMYK or Pantone print proof on real material.'],
['Bộ màu gợi ý','Suggested palettes'],['Các phương án màu được đề xuất khi tạo công cụ bằng AI. Việc đổi màu trong web diễn ra trực tiếp, không cần gọi AI và không tạo lại artwork.','The palette directions were proposed with AI when this tool was created. Color changes happen locally, without calling AI or regenerating the artwork.'],
['Lưu thiết kế','Saving your design'],['Màu được lưu trên thiết bị này. Link thiết kế có thể mang bộ màu qua URL. Không cần tải dữ liệu cá nhân lên máy chủ.','Colors are saved on this device. A design link carries the full palette in its URL. No personal data is uploaded when editing colors.'],
['Xem PDF nhãn gốc','View original label PDF'],['Xem PDF nhãn gốc ↗','View original label PDF ↗'],
['Xuất phương án màu','Export your color study'],['Giữ artwork gốc trong mọi bản xuất.','Original artwork is preserved in every export.'],
['Nhãn vector SVG','Vector label SVG'],['Vị đang chọn · 204 × 88 mm · Có thể chỉnh sửa','Selected flavor · 204 × 88 mm · Editable vectors'],
['Nhãn PNG','Label PNG'],['Vị đang chọn · 2400 × 1035 px','Selected flavor · 2400 × 1035 px'],
['Ảnh góc nhìn hiện tại','Current view image'],['Lon 3D, so sánh hoặc bối cảnh tủ lạnh','3D can, comparison or fridge scene'],
['Bảng màu cả 4 vị','Four-flavor color board'],['Ảnh PNG có nhãn và mã HEX để review','PNG with full labels and HEX colors for review'],
['Sao chép link phương án','Copy design link'],['Mở lại đầy đủ màu của cả bộ trên thiết bị khác','Open the complete palette on another device'],
['Nhãn hiện tại','Original palette'],['Bộ màu nguyên bản','The current label backgrounds'],['Đậm màu, tăng nhận diện','Vivid, saturated backgrounds'],['Sâu, rõ, nhiều sắc độ','Rich, deeper color directions'],['Thử nền sáng, kiểm tra chữ','Lighter backgrounds. Check readability.'],
['Đang tải artwork gốc…','Loading the original artwork…'],['Nhập mã HEX hợp lệ, ví dụ #591641.','Enter a valid HEX color, for example #591641.'],
['Đã áp dụng bộ màu cho cả 4 vị.','Palette applied to all 4 flavors.'],['Đã khôi phục bộ nhãn gốc.','All original label colors restored.'],
['Đã xuất phương án màu.','Your color study has been exported.'],['Đã sao chép link chứa bộ màu hiện tại.','Design link copied with your complete palette.'],
['Chọn và sao chép đường link ở cuối hộp xuất file.','Select and copy the link at the bottom of the export dialog.'],
['Không thể hoàn tất thao tác. Vui lòng thử lại.','Could not complete the action. Please try again.'],
['Không tải được nhãn gốc. Kiểm tra kết nối rồi tải lại trang.','Could not load the original labels. Check your connection and reload.'],
['Thiết bị chưa hỗ trợ WebGL 2. Chế độ Nhãn 2D vẫn dùng được.','WebGL 2 is unavailable on this device. The 2D label view is still available.'],
['Mô phỏng 3D đã tạm dừng. Hãy dùng Nhãn 2D hoặc tải lại trang.','The 3D view has paused. Use the 2D label view or reload the page.'],
['Chuyển sang Nhãn 2D để xuất ảnh trên trình duyệt này.','Switch to the 2D label view to export an image in this browser.'],
['Đưa góc nhìn về mặc định','Reset the camera'],['Thử một màu gợi ý khác','Try another suggested color'],['Thử màu gợi ý khác','Try another suggested color'],['Điều chỉnh nhãn','Label controls'],['Chế độ xem','Preview mode'],['Màu gợi ý cho hương vị đang chọn','Suggested colors for the selected flavor'],
['Trình duyệt chưa hỗ trợ WebGL 2. Bạn vẫn có thể đổi màu và xuất nhãn ở chế độ','WebGL 2 is unavailable. You can still change colors and export labels in the'],
['Mô hình lon hard soda 3D, kéo chuột để xoay','3D hard soda can. Drag to rotate.'],['Lon hard soda 3D. Dùng thanh xoay để điều chỉnh bằng bàn phím.','3D hard soda can. Use the rotation slider for keyboard control.'],['Nhãn hard soda trải phẳng','Unwrapped hard soda label'],
];
const english=new Map(pairs),vietnamese=new Map(pairs.map(([vi,en])=>[en,vi]));
const originalText=new WeakMap(),originalAttributes=new WeakMap();
let language='en';
try{if(localStorage.getItem('steersman-studio-language')==='vi')language='vi';}catch{}
export function getLanguage(){return language;}
export function translate(value,lang=language){
  let text=value.trim();
  if(lang==='en'){
    text=english.get(text)??text;
    text=text.replace(/^Đổi nền thành /,'Set background to ').replace(/^Chọn (Peach|Mango|Tropical Punch|Pink Guava)$/,'Select $1').replace(/^Nhãn (.+) trải phẳng, nền (.+)$/,'Unwrapped $1 label, background $2').replace(/^(\d+) lon$/,'$1 cans').replace(/ · (\d+) lon$/,' · $1 cans');
    text=text.replace('BỘ NHÃN GỐC /','ORIGINAL LABELS /').replace('BỘ MÀU ĐANG THỬ /','YOUR PALETTE /').replace('CẢ BỘ /','ALL FLAVORS /').replace('/ SO SÁNH','/ COMPARISON').replace(/^Chữ sáng /,'Light lettering ').replace('Chữ màu ','Accent lettering ');
    text=text.replace(/^LED lạnh(?= ·)/,'Cool LED').replace(/^Trung tính(?= ·)/,'Neutral').replace(/^Ánh vàng(?= ·)/,'Warm light');
  }else{
    text=vietnamese.get(text)??text;
    text=text.replace(/^Color (\d+)$/,'Màu $1');
    text=text.replace(/^Set background to /,'Đổi nền thành ').replace(/^Select (Peach|Mango|Tropical Punch|Pink Guava)$/,'Chọn $1').replace(/^(\d+) cans$/,'$1 lon').replace(/ · (\d+) cans$/,' · $1 lon');
    text=text.replace(/^Cool LED(?= ·)/,'LED lạnh').replace(/^Neutral(?= ·)/,'Trung tính').replace(/^Warm light(?= ·)/,'Ánh vàng');
  }
  return value.replace(value.trim(),text);
}
export function translatePage(){
  document.documentElement.lang=language;
  const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement?.closest('script,style,select#languageSelect')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
  let node;while(node=walker.nextNode()){if(!originalText.has(node))originalText.set(node,node.nodeValue);const value=translate(originalText.get(node));if(node.nodeValue!==value)node.nodeValue=value;}
  document.querySelectorAll('[aria-label],[title],[alt]').forEach(el=>{let originals=originalAttributes.get(el);if(!originals){originals={};originalAttributes.set(el,originals);}for(const key of ['aria-label','title','alt']){if(!el.hasAttribute(key))continue;const current=el.getAttribute(key);if(!originals[key]||current!==originals[key].last)originals[key]={raw:current,last:current};const translated=translate(originals[key].raw);el.setAttribute(key,translated);originals[key].last=translated;}});
  const select=document.getElementById('languageSelect');if(select)select.value=language;
}
export function setLanguage(value){language=value==='vi'?'vi':'en';try{localStorage.setItem('steersman-studio-language',language);}catch{}translatePage();}
translatePage();
