"""Vietnamese edition of the approved v4 layout; original English files preserved."""
import ast
from pathlib import Path

ROOT=Path(__file__).resolve().parent
T={
'Steersman-HoReCa-English-5-Contacts.pdf':'Steersman-HoReCa-Tieng-Viet-5-Lien-He.pdf',
'Steersman Brewery - HoReCa Draft Beer Solution':'Steersman Brewery - Giải pháp bia tươi HoReCa',
'The Premium Draft<br/>Experience for Your Venue':'Trải nghiệm bia tươi<br/>cao cấp cho cơ sở của bạn',
'Steersman Brewery delivers craft beer and natural fruit hard sodas to more than 150 bars, restaurants, hotels, and hospitality venues across Vietnam.':'Steersman Brewery cung cấp bia thủ công và soda trái cây tự nhiên có cồn cho hơn 150 quán bar, nhà hàng, khách sạn và cơ sở dịch vụ trên khắp Việt Nam.',
'Our dedicated HoReCa draft program is designed to help hospitality partners build a high-quality draft beverage offering with minimal operational complexity. From professional dispensing equipment and reliable keg supply to technical support and a diverse beverage portfolio, Steersman provides a complete draft solution with no upfront equipment investment required.':'Chương trình đồ uống tươi dành riêng cho HoReCa giúp đối tác xây dựng danh mục đồ uống chất lượng cao, dễ vận hành. Với thiết bị rót chuyên nghiệp, nguồn cung keg ổn định, hỗ trợ kỹ thuật và sản phẩm đa dạng, Steersman mang đến giải pháp trọn gói, không cần đầu tư thiết bị ban đầu.',
'Nationwide<br/>Distribution Network':'Mạng lưới phân phối<br/>toàn quốc',
'Our dedicated regional supply hubs ensure reliable cold-chain logistics, rapid keg delivery, and responsive technical support for hospitality partners across Vietnam.':'Các trung tâm cung ứng khu vực đảm bảo vận chuyển lạnh ổn định, giao keg nhanh chóng và hỗ trợ kỹ thuật kịp thời cho đối tác trên toàn quốc.',
'Hanoi Distribution Hub':'Trung tâm phân phối Hà Nội',
'Serving restaurants, hotels, bars, and nightlife venues throughout Northern Vietnam.':'Phục vụ nhà hàng, khách sạn, quán bar và các địa điểm giải trí về đêm trên khắp miền Bắc.',
'Hoi An Distribution Hub':'Trung tâm phân phối Hội An',
'Supporting resorts, beach clubs, restaurants, hotels, and hospitality venues across Da Nang, Hoi An, and the Central Coast.':'Phục vụ khu nghỉ dưỡng, câu lạc bộ biển, nhà hàng, khách sạn và cơ sở dịch vụ tại Đà Nẵng, Hội An và duyên hải miền Trung.',
'Ho Chi Minh City Distribution Hub':'Trung tâm phân phối TP. Hồ Chí Minh',
'Our core Southern distribution and brewery service hub, providing consistent keg supply and technical support throughout Southern Vietnam.':'Đầu mối phân phối và dịch vụ nhà máy bia tại miền Nam, cung cấp keg ổn định và hỗ trợ kỹ thuật cho toàn khu vực.',
'With strategically located regional hubs, Steersman helps ensure stable product availability, timely deliveries, and dependable equipment service for HoReCa partners nationwide.':'Mạng lưới phân phối tại các khu vực giúp Steersman duy trì nguồn hàng ổn định, giao đúng hẹn và bảo trì thiết bị tin cậy cho đối tác HoReCa trên toàn quốc.',
'Draft Solutions<br/>for Your Venue':'Giải pháp đồ uống tươi<br/>cho cơ sở của bạn',
'Bring Steersman draft beverages directly to your hotel, resort, restaurant, bar, beach club, or hospitality venue with professional equipment support and dependable keg supply.':'Mang đồ uống tươi Steersman đến khách sạn, khu nghỉ dưỡng, nhà hàng, quán bar, câu lạc bộ biển và cơ sở dịch vụ của bạn, cùng thiết bị chuyên nghiệp và nguồn keg ổn định.',
'Our team can arrange:':'Chúng tôi hỗ trợ:',
'Complimentary 2-Tap Kegerator installation':'Lắp đặt tủ bia 2 vòi miễn phí',
'Draft product tasting':'Dùng thử sản phẩm đồ uống tươi',
'Regular keg delivery':'Giao keg định kỳ',
'Equipment setup and technical support':'Lắp đặt thiết bị và hỗ trợ kỹ thuật',
'Ongoing beverage supply for hospitality partners':'Cung ứng đồ uống thường xuyên cho đối tác',
'Contact our sales representatives to arrange a draft tasting and discuss the most suitable setup for your venue.':'Liên hệ đội ngũ kinh doanh để đặt lịch dùng thử và trao đổi về giải pháp phù hợp nhất cho cơ sở của bạn.',
'DRAFT BEER<br/>SOLUTION':'GIẢI PHÁP<br/>BIA TƯƠI',
'Elevate Your Beverage Program<br/>with Compact Draft Solutions':'Nâng tầm dịch vụ đồ uống<br/>với hệ thống rót nhỏ gọn',
'Craft beer &amp; natural fruit hard sodas':'Bia thủ công &amp; soda trái cây có cồn',
'150+ hospitality venues across Vietnam':'Hơn 150 đối tác dịch vụ trên toàn quốc',
'NO UPFRONT<br/>EQUIPMENT INVESTMENT*':'KHÔNG CẦN ĐẦU TƯ<br/>THIẾT BỊ BAN ĐẦU*',
'*For qualifying partner venues under a continuous keg supply agreement.':'*Áp dụng cho đối tác đủ điều kiện theo thỏa thuận cung ứng keg liên tục.',
'Complimentary<br/>2-Tap Kegerator<br/>Program':'Chương trình<br/>tủ bia 2 vòi<br/>miễn phí',
'Our compact 2-tap kegerator system is designed specifically for hospitality venues that want professional draft service without taking up valuable bar space.':'Tủ bia 2 vòi nhỏ gọn được thiết kế cho các cơ sở dịch vụ muốn phục vụ đồ uống tươi chuyên nghiệp mà vẫn tiết kiệm diện tích quầy bar.',
'Zero Equipment Investment':'Không cần đầu tư thiết bị',
'High-performance 2-tap kegerators are provided complimentary to qualifying partner venues under a continuous keg supply agreement.':'Tủ bia 2 vòi hiệu suất cao được cung cấp miễn phí cho đối tác đủ điều kiện theo thỏa thuận cung ứng keg liên tục.',
'Compact, Space-Saving Design':'Thiết kế nhỏ gọn, tiết kiệm diện tích',
'Ideal for hotel bars, restaurants, cafés, beach clubs, poolside outlets, and other venues where counter and service space are limited.':'Phù hợp với bar khách sạn, nhà hàng, quán cà phê, câu lạc bộ biển, quầy bên hồ bơi và nơi có diện tích phục vụ hạn chế.',
'Dual-Tap Flexibility':'Linh hoạt với hai vòi rót',
'Accommodates and chills two slim 20L kegs simultaneously, allowing venues to offer two different beverages at the same time—for example, a craft beer alongside a refreshing fruit hard soda.':'Chứa và làm lạnh đồng thời hai keg dáng thon 20L, giúp phục vụ cùng lúc hai loại đồ uống, chẳng hạn một dòng bia thủ công và một vị soda trái cây có cồn.',
'Reliable Draft Performance':'Chất lượng rót ổn định',
'The temperature-controlled dispensing system helps maintain consistent serving quality, stable foam retention, and efficient draft operation with minimal product loss.':'Hệ thống rót kiểm soát nhiệt độ giúp duy trì chất lượng phục vụ đồng đều, giữ bọt ổn định, vận hành hiệu quả và hạn chế hao hụt đồ uống.',
'2 TAPS  /  2 × 20L SLIM KEGS':'2 VÒI RÓT / 2 KEG DÁNG THON 20L',
'Craft Beers':'Bia thủ công',
'DRAFT PORTFOLIO / PRICE PER 20L KEG*':'DANH MỤC ĐỒ UỐNG / GIÁ MỖI KEG 20L*',
'All Steersman draft products come in compact 20-liter slim kegs, designed to fit the complimentary 2-tap kegerator system.':'Tất cả đồ uống tươi Steersman được cung cấp trong keg dáng thon 20L, phù hợp với tủ bia 2 vòi miễn phí.',
'Light golden ale with gentle malt sweetness and a smooth honey finish.':'Bia ale vàng nhạt, vị malt ngọt dịu và hậu vị mật ong êm mượt.',
'Rich dark-brown ale with balanced caramel, coffee, and medium-bodied malt notes.':'Bia ale nâu đậm, cân bằng vị caramel, cà phê và malt, thân bia vừa phải.',
'Smooth pale-gold lager with tropical Galaxy hop character and subtle peach aromas.':'Lager vàng nhạt êm dịu, hương hoa bia Galaxy nhiệt đới và thoảng hương đào.',
'Vibrant citrus, floral, and tropical hop notes with a clean and dry finish.':'Hương cam chanh, hoa và hoa bia nhiệt đới sống động; hậu vị sạch, khô ráo.',
'Craft Hard Sodas':'Soda trái cây có cồn',
'PRICE PER 20L KEG*':'GIÁ MỖI KEG 20L*',
'Natural fruit hard sodas.<br/>Aroma, flavor &amp; mouthfeel.':'Soda trái cây tự nhiên có cồn.<br/>Hương thơm, vị &amp; cảm giác khi uống.',
'Mango':'Xoài',
'Pink Guava':'Ổi hồng',
'Peach':'Đào',
'Tropical Punch':'Trái cây nhiệt đới',
'Aroma: Fresh mango with a hint of sourness.\nFlavor: Ripe mango with slight lime tartness.\nMouthfeel: Juicy and fizzy, with a medium-sweet aftertaste.':'Hương: Xoài tươi, thoảng chua nhẹ.\nVị: Xoài chín, chua dịu từ chanh.\nCảm giác: Mọng nước, sủi bọt, hậu vị ngọt vừa.',
'Aroma: Fresh pink guava with bubble gum sweetness.\nFlavor: Gentle sweetness of pink guava.\nMouthfeel: Slightly bodied and well carbonated.':'Hương: Ổi hồng tươi, ngọt như kẹo cao su.\nVị: Ổi hồng ngọt dịu.\nCảm giác: Thân nhẹ, ga rõ.',
'Aroma: Peach blended with citrus.\nFlavor: Gentle sweetness of peach.\nMouthfeel: Slightly bodied and well carbonated.':'Hương: Đào hòa quyện cam chanh.\nVị: Đào ngọt dịu.\nCảm giác: Thân nhẹ, ga rõ.',
'Aroma: Fresh lychee with a hint of tropical fruit sweetness.\nFlavor: Gentle lychee sweetness with subtle tartness.\nMouthfeel: Refreshing and light bodied.':'Hương: Vải tươi, thoảng vị ngọt trái cây nhiệt đới.\nVị: Vải ngọt dịu, chua nhẹ.\nCảm giác: Thanh mát, thân nhẹ.',
'*Prices exclude VAT. Complimentary 2-Tap Kegerator is available for qualifying partner venues under a continuous keg supply agreement.':'*Giá chưa gồm VAT. Tủ bia 2 vòi miễn phí áp dụng cho đối tác đủ điều kiện theo thỏa thuận cung ứng keg liên tục.',
'Outside':'Mat-Ngoai-Tieng-Viet-5-Lien-He',
'Inside':'Mat-Trong-Tieng-Viet-5-Lien-He',
'-English-5-Contacts-600dpi.png':'-600dpi.png',
'brochure-english-5contacts-preview-':'brochure-vi-5contacts-preview-',
'verified-copy-english-5contacts.txt':'verified-copy-vi-5contacts.txt',
}

class Translate(ast.NodeTransformer):
    def visit_Constant(self,node):
        if isinstance(node.value,str) and node.value in T:
            return ast.copy_location(ast.Constant(T[node.value]),node)
        return node

source=(ROOT/'build_brochure_v5.py').read_text(encoding='utf-8')
# Small type adjustments for Vietnamese phrase lengths within the same panels.
source=source.replace("x,y,w,23,WHITE)+4", "x,y,w,20,WHITE)+4")
source=source.replace("head('Craft Hard Sodas',x,9,w,22)","head('Craft Hard Sodas',x,9,w,19)")
source=source.replace("x,y,w,11.8,GOLD)","x,y,w,10.8,GOLD)")
tree=Translate().visit(ast.parse(source))
ast.fix_missing_locations(tree)
exec(compile(tree,str(ROOT/'build_brochure_v5.py'),'exec'),{'__file__':str(ROOT/'build_brochure_v5.py'),'__name__':'__main__'})
