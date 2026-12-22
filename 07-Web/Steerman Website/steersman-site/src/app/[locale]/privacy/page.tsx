import type { Metadata } from "next";
import { isLocale, pick, type Locale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { pageMetadata } from "@/lib/seo";
import { siteSettings } from "@/lib/content/site";
import PageHero from "@/components/PageHero";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale } = await params;
  const loc: Locale = isLocale(locale) ? locale : "en";
  return pageMetadata({
    locale: loc,
    path: "/privacy",
    title: loc === "vi" ? "Chính sách bảo mật" : "Privacy policy",
    description:
      loc === "vi"
        ? "Chính sách bảo mật, cookie, uống có trách nhiệm và chính sách độ tuổi của Steersman Brewery."
        : "Steersman Brewery privacy, cookie, responsible-drinking and age policy.",
  });
}

const content = {
  responsibleTitle: { en: "Responsible drinking", vi: "Uống có trách nhiệm" },
  responsibleBody: {
    en: "Steersman beers and hard sodas contain alcohol. Please enjoy them responsibly and never drink and drive. We do not sell or serve alcohol to anyone under the age of 18.",
    vi: "Bia và hard soda của Steersman có chứa cồn. Hãy thưởng thức có trách nhiệm và tuyệt đối không lái xe sau khi uống. Chúng tôi không bán hoặc phục vụ đồ uống có cồn cho người dưới 18 tuổi.",
  },
  ageTitle: { en: "Age verification", vi: "Xác minh độ tuổi" },
  ageBody: {
    en: "On your first visit we ask you to confirm you are 18 or older. We only store that confirmation as a cookie — we never collect or store your date of birth.",
    vi: "Trong lần truy cập đầu tiên, chúng tôi yêu cầu bạn xác nhận đủ 18 tuổi trở lên. Chúng tôi chỉ lưu xác nhận đó dưới dạng cookie — không bao giờ thu thập hay lưu ngày sinh của bạn.",
  },
  cookieTitle: { en: "Cookies & analytics", vi: "Cookie & phân tích" },
  cookieBody: {
    en: "Essential cookies remember your age confirmation, language and consent choice. Analytics cookies (Google Analytics, Meta Pixel) only load after you accept them, and help us understand how the site is used.",
    vi: "Cookie thiết yếu ghi nhớ xác nhận độ tuổi, ngôn ngữ và lựa chọn đồng ý của bạn. Cookie phân tích (Google Analytics, Meta Pixel) chỉ tải sau khi bạn chấp nhận, giúp chúng tôi hiểu cách trang được sử dụng.",
  },
  dataTitle: { en: "Information you send us", vi: "Thông tin bạn gửi cho chúng tôi" },
  dataBody: {
    en: "When you submit a wholesale, contact or Beer Club form, we use the details you provide solely to respond to your enquiry and, where relevant, to keep you updated. We do not sell your data.",
    vi: "Khi bạn gửi biểu mẫu phân phối, liên hệ hoặc Beer Club, chúng tôi sử dụng thông tin bạn cung cấp chỉ để phản hồi yêu cầu và, khi phù hợp, để cập nhật tin tức cho bạn. Chúng tôi không bán dữ liệu của bạn.",
  },
  legalTitle: { en: "Legal", vi: "Pháp lý" },
  legalBody: {
    en: "We operate in accordance with Vietnamese law on the prevention and control of harm from alcohol, including Law 44/2019/QH14 and Decree 24/2020/ND-CP.",
    vi: "Chúng tôi hoạt động theo pháp luật Việt Nam về phòng, chống tác hại của rượu, bia, bao gồm Luật 44/2019/QH14 và Nghị định 24/2020/NĐ-CP.",
  },
  contactBody: {
    en: "Questions about this policy? Email",
    vi: "Có câu hỏi về chính sách này? Email",
  },
};

export default async function PrivacyPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale: raw } = await params;
  const locale: Locale = isLocale(raw) ? raw : "en";
  const dict = getDictionary(locale);

  const sections = [
    { t: content.responsibleTitle, b: content.responsibleBody },
    { t: content.ageTitle, b: content.ageBody },
    { t: content.cookieTitle, b: content.cookieBody },
    { t: content.dataTitle, b: content.dataBody },
    { t: content.legalTitle, b: content.legalBody },
  ];

  return (
    <>
      <PageHero
        kicker={dict.footer.legal}
        title={locale === "vi" ? "Chính sách bảo mật" : "Privacy policy"}
        tone="ink"
      />
      <section>
        <div className="shell flow" style={{ maxWidth: 760 }}>
          {sections.map((s, i) => (
            <div key={i}>
              <h2>{pick(s.t, locale)}</h2>
              <p>{pick(s.b, locale)}</p>
            </div>
          ))}
          <p className="muted">
            <strong>{locale === "vi" ? "Tham chiếu pháp luật" : "Legal references"}:</strong>{" "}
            <a className="textlink" href="https://vanban.chinhphu.vn/?docid=197311&pageid=27160" target="_blank" rel="noopener noreferrer">
              Luật 44/2019/QH14
            </a>{" "}
            ·{" "}
            <a className="textlink" href="https://vanban.chinhphu.vn/?docid=199236&pageid=27160" target="_blank" rel="noopener noreferrer">
              Nghị định 24/2020/NĐ-CP
            </a>
          </p>
          <p>
            {pick(content.contactBody, locale)}{" "}
            <a href={`mailto:${siteSettings.contact.infoEmail}`} className="textlink">
              {siteSettings.contact.infoEmail}
            </a>
          </p>
        </div>
      </section>
    </>
  );
}
