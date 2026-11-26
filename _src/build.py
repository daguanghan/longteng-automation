#!/usr/bin/env python3
"""Build the trilingual static site for longtengautomation.com (v3: company videos, certificates and CCTV feature).

Run from the repo root:  python3 _src/build.py
Writes 7 pages × 3 languages (English at root = x-default, /vi/, /zh/) and single-file previews in preview/.
"""
import base64, html, pathlib, re, sys
from urllib.parse import quote
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from content import *

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOMAIN = "https://longtengautomation.com"
DRAFT = False
PAGES = ["index", "solutions", "equipment", "projects", "innovation", "about", "careers", "contact"]
E = html.escape
DEMO_LABEL = {"en": "Demo", "vi": "Demo", "zh": "方案演示"}  # 输口令查看的方案演示页 /demo/；11-09 本人令放进顶部导航（排在最后，带锁形图标）


def L(d, lang):
    return d[lang] if isinstance(d, dict) else d


def pre(lang):
    return "" if lang == "en" else "../"


def url_for(page, lang):
    base = "" if lang == "en" else f"{lang}/"
    return f"{DOMAIN}/{base}" + ("" if page == "index" else f"{page}.html")


def link(page, lang, from_lang, single=False):
    if single:
        return f"#{page}"
    p = pre(from_lang) + ("" if lang == "en" else f"{lang}/")
    return p + ("index.html" if page == "index" else f"{page}.html")


def img(path, lang, alt="", cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<img src="{pre(lang)}assets/img/{path}" alt="{E(alt)}" loading="lazy"{c}>'


def sample_href(lang, single=False):
    """The sample-test block on the Contact page, in the same language."""
    return "#sample-test" if single else link("contact", lang, lang) + "#sample-test"


def vposter(code, lang):
    return f"{pre(lang)}assets/video/{code}.jpg"


def vcard(code, lang, title, cls="vc"):
    """Poster with a play button; site.js opens the clip in the shared lightbox."""
    v = VIDEOS[code]
    return (f'<button type="button" class="{cls}" data-src="{pre(lang)}assets/video/{code}.mp4" data-title="{E(title)}" '
            f'data-o="{v["orientation"][0]}" aria-label="{E(VSTR["play"][lang])}: {E(title)}">'
            f'<img src="{vposter(code, lang)}" alt="{E(title)}" loading="lazy"><span class="play">{ico("play")}</span>'
            f'<span class="dur">0:{clip_len(code):02d}</span></button>')


# ── inline icons (24×24 line style) ──
def ico(name):
    P = {
        "assembly": '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.6 1.6 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.6 1.6 0 0 0-1.8-.3 1.6 1.6 0 0 0-1 1.5V21a2 2 0 0 1-4 0v-.1a1.6 1.6 0 0 0-1-1.5 1.6 1.6 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.6 1.6 0 0 0 .3-1.8 1.6 1.6 0 0 0-1.5-1H3a2 2 0 0 1 0-4h.1a1.6 1.6 0 0 0 1.5-1 1.6 1.6 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.6 1.6 0 0 0 1.8.3H9a1.6 1.6 0 0 0 1-1.5V3a2 2 0 0 1 4 0v.1a1.6 1.6 0 0 0 1 1.5 1.6 1.6 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.6 1.6 0 0 0-.3 1.8V9a1.6 1.6 0 0 0 1.5 1H21a2 2 0 0 1 0 4h-.1a1.6 1.6 0 0 0-1.5 1z"/>',
        "vision": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/><path d="M12 2v2M12 20v2"/>',
        "laser": '<path d="M12 2v8"/><path d="M8 6l4 4 4-4"/><path d="M4 14h16"/><path d="M12 14l-3 8M12 14l3 8M12 14v8"/>',
        "test": '<path d="M12 21a9 9 0 1 1 9-9"/><path d="M12 12l4-4"/><path d="M16 21h5M18.5 18.5v5"/>',
        "badge": '<circle cx="12" cy="9" r="6"/><path d="M8.5 13.5L7 22l5-3 5 3-1.5-8.5"/>',
        "patent": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M9 13h6M9 17h6"/>',
        "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20"/>',
        "plane": '<path d="M17.8 19.2L16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
        "video": '<rect x="2" y="6" width="14" height="12" rx="2"/><path d="M22 8l-6 4 6 4z"/>',
        "chat": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
        "wrench": '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/>',
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
        "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M22 6l-10 7L2 6"/>',
        "play": '<path d="M7 4.5v15l13-7.5z" fill="currentColor" stroke="none"/>',
        "tv": '<rect x="2" y="5" width="20" height="13" rx="2"/><path d="M8 21h8M12 18v3"/>',
        "lock": '<rect x="4.5" y="11" width="15" height="10" rx="2"/><path d="M8 11V7.5a4 4 0 0 1 8 0V11"/>',
    }
    return f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{P[name]}</svg>'


GRID_SVG = ('<svg class="grid" viewBox="0 0 800 600" preserveAspectRatio="none" aria-hidden="true"><defs><pattern id="g" width="40" height="40" patternUnits="userSpaceOnUse">'
            '<path d="M40 0H0V40" fill="none" stroke="rgba(120,170,255,.10)" stroke-width="1"/></pattern></defs><rect width="800" height="600" fill="url(#g)"/>'
            '<path d="M0 470 C 200 420 330 520 520 430 S 760 380 800 400" stroke="rgba(40,140,255,.35)" stroke-width="1.5" fill="none"/>'
            '<path d="M0 500 C 220 460 360 560 560 470 S 760 420 800 440" stroke="rgba(240,122,30,.30)" stroke-width="1.2" fill="none"/></svg>')

STR = {
    "trusted": {"en": "Recognised by", "vi": "Được công nhận", "zh": "资质认定"},
    "ind_h": {"en": "Industries we serve", "vi": "Ngành phục vụ", "zh": "服务行业"},
    "ind_sub": {"en": "From personal-care appliances to EV components — production lines designed around your product.", "vi": "Từ thiết bị chăm sóc cá nhân đến linh kiện xe điện — dây chuyền thiết kế theo sản phẩm của bạn.", "zh": "从个护小家电到新能源汽车零部件，围绕您的产品设计产线。"},
    "more": {"en": "Learn more", "vi": "Xem thêm", "zh": "了解更多"},
    "all_eq": {"en": "All equipment", "vi": "Tất cả thiết bị", "zh": "全部设备"},
    "all_prj": {"en": "All projects", "vi": "Tất cả dự án", "zh": "全部案例"},
    "see_innov": {"en": "Patents & certificates", "vi": "Sáng chế & chứng nhận", "zh": "专利与证书"},
    "faq_h": {"en": "Frequently asked questions", "vi": "Câu hỏi thường gặp", "zh": "常见问题"},
    "eq_sub": {"en": "35 machine types already designed and built, grouped by application. Every machine is customised to your product.", "vi": "35 loại máy đã thiết kế và chế tạo, phân theo ứng dụng. Mỗi máy đều được tùy biến theo sản phẩm của bạn.", "zh": "已设计制造的 35 类设备，按应用分组；每台设备都按您的产品定制。"},
    "all": {"en": "All", "vi": "Tất cả", "zh": "全部"},
    "prj_sub": {"en": "Selected projects. Customer names are withheld; details are shared on request.", "vi": "Một số dự án tiêu biểu. Tên khách hàng được giữ kín; thông tin chi tiết cung cấp khi có yêu cầu.", "zh": "部分项目示例。客户名称不公开，详情可应询提供。"},
    "noph": {"en": "Photo available on request", "vi": "Có ảnh khi yêu cầu", "zh": "实机照片可索取"},
    "k_sea": {"en": "Regional service network", "vi": "Mạng lưới dịch vụ khu vực", "zh": "区域服务网络"},
    "k_feat": {"en": "Case studies", "vi": "Dự án thực tế", "zh": "项目案例"},
    "k_creds": {"en": "Certified & recognised", "vi": "Chứng nhận & công nhận", "zh": "资质认定"},
    "k_pat": {"en": "Intellectual property", "vi": "Sở hữu trí tuệ", "zh": "知识产权"},
    "k_tl": {"en": "Our journey", "vi": "Hành trình phát triển", "zh": "发展历程"},
    "k_why": {"en": "Why Longteng", "vi": "Vì sao chọn Longteng", "zh": "选择龙腾"},
    "k_plant": {"en": "Facilities", "vi": "Cơ sở vật chất", "zh": "生产基地"},
    "why_h": {"en": "Why manufacturers choose Longteng", "vi": "Vì sao nhà sản xuất chọn Longteng", "zh": "制造企业为什么选择龙腾"},
    "plant_h": {"en": "Our plant", "vi": "Nhà xưởng", "zh": "工厂环境"},
    "vision_title": {"en": "CCD vision inspection modules", "vi": "Mô-đun kiểm tra bằng camera CCD", "zh": "CCD 视觉检测模块"},
    "contact_cards": {"en": ["Sales & engineering", "Phone / WeChat", "Factory"], "vi": ["Kinh doanh & kỹ thuật", "Điện thoại / WeChat", "Nhà máy"], "zh": ["销售与技术", "电话 / 微信", "工厂"]},
    "call": {"en": "Call", "vi": "Gọi", "zh": "电话"},
}

FAQ = {
    "en": [("How long does a machine or line take?", "Single machines typically take several weeks from design approval; complete lines take longer. We confirm the schedule in the quotation."),
           ("Can you install and commission in Vietnam?", "Yes. Our technicians travel from Guangzhou (about 2 hours' flight to Hanoi) to install, commission and train operators at your factory."),
           ("Can we see the machine before shipment?", "Yes. Every machine passes a factory acceptance test (FAT) in Guangzhou, which you can attend on site or by live video."),
           ("What about import duties into Vietnam?", "Most assembly, test and inspection machines are imported into Vietnam at 0% MFN duty; conveyors can benefit from the ASEAN–China certificate of origin (Form E). We prepare the export documents; please confirm duties with your customs broker."),
           ("How do you support us after installation?", "Remote diagnosis, a recommended spare-parts kit with each machine, and a named contact for any question.")],
    "vi": [("Thời gian chế tạo một máy hoặc một dây chuyền là bao lâu?", "Máy đơn thường mất vài tuần kể từ khi duyệt thiết kế; dây chuyền hoàn chỉnh lâu hơn. Tiến độ cụ thể được xác nhận trong báo giá."),
           ("Công ty có lắp đặt và chạy thử tại Việt Nam không?", "Có. Kỹ thuật viên của chúng tôi từ Quảng Châu (khoảng 2 giờ bay đến Hà Nội) sẽ lắp đặt, chạy thử và đào tạo công nhân vận hành tại nhà máy của bạn."),
           ("Có thể xem máy trước khi giao không?", "Có. Mỗi máy đều được nghiệm thu tại xưởng (FAT) ở Quảng Châu; bạn có thể tham dự trực tiếp hoặc qua video trực tuyến."),
           ("Thuế nhập khẩu vào Việt Nam như thế nào?", "Phần lớn máy lắp ráp, kiểm tra và kiểm tra ngoại quan nhập khẩu vào Việt Nam với thuế suất MFN 0%; băng tải có thể hưởng ưu đãi với C/O mẫu E (ASEAN – Trung Quốc). Chúng tôi chuẩn bị chứng từ xuất khẩu; vui lòng xác nhận thuế với đại lý hải quan của bạn."),
           ("Hỗ trợ sau lắp đặt ra sao?", "Chẩn đoán từ xa, bộ phụ tùng khuyến nghị đi kèm mỗi máy và người phụ trách giải đáp mọi thắc mắc.")],
    "zh": [("一台设备或一条线需要多长时间？", "单机通常在设计确认后数周完成，整线时间更长，具体以报价中的交期为准。"),
           ("能否在越南安装调试？", "可以。技术人员从广州出发（至河内航程约 2 小时），到您的工厂安装调试并培训操作人员。"),
           ("发货前能否看设备？", "可以。每台设备都在广州完成出厂验收（FAT），您可以到场或通过实时视频见证。"),
           ("进口越南的关税怎么算？", "多数装配、检测与外观检测设备进口越南适用 0% 最惠国税率；输送线凭中国—东盟原产地证（Form E）可享优惠。我们负责出口单证，关税请以您的报关行确认为准。"),
           ("安装后如何服务？", "远程诊断、每台设备配推荐备件包，并有专人对接您的问题。")],
}


def head(page, lang, inline=False):
    title = f"{L(PAGE_TITLES[page], lang)} | Longteng Automation"
    alts = "".join(f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{url_for(page, l)}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{url_for(page, "en")}">'
    robots = '<meta name="robots" content="noindex,nofollow">' if DRAFT else ""
    if inline:
        fonts = (ROOT / "assets/fonts/inter-local.css").read_text()
        for fn in ["inter-latin.woff2", "inter-latin-ext.woff2", "inter-vietnamese.woff2"]:
            b64 = base64.b64encode((ROOT / "assets/fonts" / fn).read_bytes()).decode()
            fonts = fonts.replace(f"../fonts/{fn}", f"data:font/woff2;base64,{b64}")
        css = f"<style>{fonts}{(ROOT/'assets/css/site.css').read_text()}</style>"
    else:
        css = (f'<link rel="preload" href="{pre(lang)}assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>'
               f'<link rel="stylesheet" href="{pre(lang)}assets/fonts/inter-local.css"><link rel="stylesheet" href="{pre(lang)}assets/css/site.css">')
    org = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization",'
           '"name":"Longteng Automation","legalName":"Guangzhou Longteng Automation Equipment Co., Ltd.",'
           f'"url":"{DOMAIN}/","logo":"{DOMAIN}/assets/img/site/logo-mark.jpg","telephone":"{PHONE}",'
           '"address":{"@type":"PostalAddress","addressLocality":"Guangzhou","addressRegion":"Guangdong","addressCountry":"CN"}}</script>')
    return (f'<!doctype html><html lang="{HTML_LANG[lang]}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">{robots}<meta name="theme-color" content="#06142b">'
            f'<title>{E(title)}</title><meta name="description" content="{E(DESC[lang])}">'
            f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(DESC[lang])}">'
            f'<meta property="og:image" content="{DOMAIN}/assets/img/site/hero-line.jpg">'
            f'<link rel="canonical" href="{url_for(page, lang)}">{alts}'
            f'<link rel="icon" href="{pre(lang)}assets/img/site/logo-mark.jpg">{css}{org}</head>')


def header(page, lang, single=False):
    over = " over" if page == "index" and not single else ""
    nav = "".join(f'<a href="{link(p, lang, lang, single)}"{" class=cur" if p == page and not single else ""}>{E(lab)}</a>'
                  for p, lab in zip(PAGES, T["nav"][lang]) if p != "index")
    nav += f'<a class="navdemo" href="{DOMAIN + "/demo/" if single else pre(lang) + "demo/"}?lang={lang}">{ico("lock")}{E(DEMO_LABEL[lang])}</a>'
    sw = "".join(f'<a href="{("longteng_preview_" + l + ".html") if single else link(page, l, lang)}"{" class=on" if l == lang else ""}>{LANG_LABEL[l]}</a>' for l in LANGS)
    draft = f'<div class="draft">{E(T["draft"][lang])}</div>' if DRAFT else ""
    return (f'<body class="p-{page}">{draft}<header class="hd{over}"><div class="wrap hdin">'
            f'<a class="logo" href="{link("index", lang, lang, single)}">{img("site/logo-mark.jpg", lang, "Longteng")}<span><b>LONGTENG</b><i>AUTOMATION</i></span></a>'
            f'<nav id="nav">{nav}</nav><div class="hr"><div class="lang">{sw}</div>'
            f'<a class="btn sm" href="{link("contact", lang, lang, single)}">{E(T["quote"][lang])}</a>'
            f'<button class="burger" aria-label="Menu" onclick="document.body.classList.toggle(\'navopen\')"><span></span><span></span><span></span></button></div></div></header>')


def footer(lang, single=False):
    cols = "".join(f'<a href="{link(p, lang, lang, single)}">{E(lab)}</a>' for p, lab in zip(PAGES, T["nav"][lang]))
    cols += f'<a href="{DOMAIN + "/demo/" if single else pre(lang) + "demo/"}?lang={lang}">{E(DEMO_LABEL[lang])}</a>'
    creds = "".join(f"<li>{E(L(t, lang))}</li>" for t, _ in CREDS[:3])
    return (f'<section class="ctaband"><div class="wrap ctain"><div><span class="kick light">{E(T["hero_kicker"][lang].split(" · ")[0])}</span>'
            f'<h2>{E(T["cta_band_h"][lang])}</h2><p>{E(T["cta_band_p"][lang])}</p></div>'
            f'<div class="ctabtns"><a class="btn lg" href="{link("contact", lang, lang, single)}">{E(T["cta"][lang])}{ico("arrow")}</a>'
            f'<a class="ghost" href="tel:{PHONE_TEL}">{ico("phone")}{PHONE}</a></div></div></section>'
            f'<footer class="ft"><div class="wrap ftin"><div class="fbrand">{img("site/logo-mark.jpg", lang, "Longteng")}<div><b>LONGTENG AUTOMATION</b>'
            f'<p>{E(T["brand_sub"][lang])}</p><p>{E(CONTACT["addr"][lang])}</p></div></div>'
            f'<div><h4>{E(T["nav"][lang][0])}</h4><nav class="fnav">{cols}</nav></div>'
            f'<div><h4>{E(CREDS_H[lang])}</h4><ul class="fcred">{creds}</ul></div>'
            f'<div><h4>{E(T["nav"][lang][-1])}</h4><p><a href="tel:{PHONE_TEL}">{ico("phone")}{PHONE}</a></p><p><a href="mailto:{EMAIL}">{ico("mail")}{EMAIL}</a></p>'
            f'<p class="langs">{E(CONTACT["langs"][lang])}</p></div></div>'
            f'<div class="wrap fbot">© 2026 Guangzhou Longteng Automation Equipment Co., Ltd. · {E(T["footer_rights"][lang])}</div></footer>'
            f'<div class="dock"><a href="tel:{PHONE_TEL}">{ico("phone")}{E(STR["call"][lang])}</a><a href="mailto:{EMAIL}">{ico("mail")}Email</a>'
            f'<a class="q" href="{link("contact", lang, lang, single)}">{E(T["quote"][lang])}</a></div>'
            f'<dialog id="lb" class="lb"><div class="lbin"><div class="lbm"></div><div class="lbt"><b></b>'
            f'<button type="button" class="lbx" aria-label="{E(VSTR["close"][lang])}">×</button></div></div></dialog>')


def pagehead(title, sub, lang, bg="site/workshop-1.jpg"):
    return (f'<section class="ph" style="--bg:url(../img/{bg})">{GRID_SVG}<div class="wrap phin">'
            f'<h1>{E(title)}</h1>{"<p>" + E(sub) + "</p>" if sub else ""}</div></section>')


def sea_map(lang):
    W, H = 560, 440
    def xy(lon, lat):
        return 30 + (lon - 98) / 25 * (W - 60), 30 + (25 - lat) / 33 * (H - 60)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="1.2" fill="rgba(140,180,255,.22)"/>' for x in range(14, W, 16) for y in range(14, H, 16))
    gx, gy = xy(113.26, 23.13)
    arcs, nodes = [], []
    for name_en, name_vi, name_zh, lon, lat, t in CITIES:
        x, y = xy(lon, lat)
        nm = {"en": name_en, "vi": name_vi, "zh": name_zh}[lang]
        if t:
            cx, cy = (gx + x) / 2 + (y - gy) * .18, (gy + y) / 2 - (x - gx) * .18
            arcs.append(f'<path d="M{gx:.0f},{gy:.0f} Q{cx:.0f},{cy:.0f} {x:.0f},{y:.0f}" class="arc"/>')
            nodes.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="5" class="node"/><text x="{x+9:.0f}" y="{y+4:.0f}" class="lbl">{E(nm)}</text>'
                         f'<text x="{x+9:.0f}" y="{y+19:.0f}" class="tm">{t}</text>')
        else:
            nodes.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="16" class="pulse"/><circle cx="{x:.0f}" cy="{y:.0f}" r="7" class="hub"/>'
                         f'<text x="{x+14:.0f}" y="{y-10:.0f}" class="lbl hubl">{E(nm)} · HQ</text>')
    return f'<svg class="seamap" viewBox="0 0 {W} {H}" role="img" aria-label="{E(SEA_H[lang])}">{dots}{"".join(arcs)}{"".join(nodes)}</svg>'


def media_band(lang):
    pts = "".join(f"<li>{E(x)}</li>" for x in MEDIA["points"][lang])
    art = f"{pre(lang)}assets/img/media/cctv-article.jpg"
    return (f'<section class="sec media"><div class="wrap medin"><div class="medv rv">'
            f'<a class="medimg" href="#" data-img="{art}" data-title="{E(MEDIA["h"][lang])}">'
            f'{img("media/cctv-studio.jpg", lang, MEDIA["h"][lang])}<span class="cctv">CCTV</span></a>'
            f'<a class="medart" href="#" data-img="{art}" data-title="{E(MEDIA["h"][lang])}">{img("media/cctv-article.jpg", lang, MEDIA["h"][lang])}</a></div>'
            f'<div class="medt rv"><span class="kick">{E(MEDIA["k"][lang])}</span><h2>{E(MEDIA["h"][lang])}</h2><p>{E(MEDIA["p"][lang])}</p>'
            f'<ul class="chk">{pts}</ul><p class="note">{E(MEDIA["note"][lang])}</p></div></div></section>')


def export_band(lang):
    cards = "".join(f'<div class="xc rv"><div class="capi">{ico(ic)}</div><h3>{E(L(t, lang))}</h3><p>{E(L(d, lang))}</p></div>' for ic, t, d in EXPORT["items"])
    return (f'<section class="sec alt"><div class="wrap"><div class="shead rv"><span class="kick">{E(EXPORT["k"][lang])}</span><h2>{E(EXPORT["h"][lang])}</h2>'
            f'<p class="lead">{E(EXPORT["p"][lang])}</p></div><div class="xgrid">{cards}</div></div></section>')


def vietnam_band(lang, single=False):
    """Delivery and service in Vietnam: text, the five numbered steps and a link to the sample-test block. No map, no flag."""
    V = VIETNAM
    steps = "".join(f'<div class="val rv"><b>{k + 1:02d}</b><h3>{E(a)}</h3><p>{E(b)}</p></div>' for k, (a, b) in enumerate(V["steps"][lang]))
    return (f'<section class="sec" id="vietnam"><div class="wrap"><div class="shead rv"><h2>{E(L(V["h"], lang))}</h2>'
            f'<p class="lead">{E(L(V["p"], lang))}</p></div><div class="vals">{steps}</div>'
            f'<div class="hbtns rv"><a class="btn lg" href="{sample_href(lang, single)}">{E(L(SAMPLE_CTA, lang))}{ico("arrow")}</a></div></div></section>')


def pthumb(p, lang):
    if p.get("vid"):
        return f'<img src="{vposter(p["vid"], lang)}" alt="{E(L(p["t"], lang))}" loading="lazy">'
    return img(p["imgs"][0], lang, L(p["t"], lang))


# ── bodies ──
def body_index(lang, single=False):
    S = single
    stats = "".join(f'<div><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in T["stats"][lang])
    badges = "".join(f'<div class="bdg">{ico("tv" if n == 0 else "badge")}<span>{E(L(t, lang))}</span></div>' for n, t in enumerate(TRUST))
    vids = "".join(f'<div class="vtile rv">{vcard(c, lang, VIDEOS[c]["title"][lang])}<h3>{E(VIDEOS[c]["title"][lang])}</h3></div>' for c in HOME_VIDEOS)
    caps = "".join(f'<div class="cap rv"><div class="capi">{ico(k)}</div><span class="num">0{n+1}</span><h3>{E(L(t, lang))}</h3><p>{E(L(d, lang))}</p></div>'
                   for n, (k, t, d) in enumerate(CAPS))
    tiles = "".join(f'<a class="tile t{n} rv" href="{link("solutions", lang, lang, S)}{"" if S else "#" + i["id"]}" style="--img:url(../{i["vimg"] or "img/" + i["img"]})">'
                    f'<div class="tc"><h3>{E(L(i["t"], lang))}</h3><p>{E(L(i["d"], lang))}</p><span class="go">{E(STR["more"][lang])}{ico("arrow")}</span></div></a>'
                    for n, i in enumerate(INDUSTRIES))
    pts = "".join(f'<li>{ico(ic)}{E(p)}</li>' for ic, p in zip(["plane", "video", "chat", "wrench"], SEA_POINTS[lang]))
    feats = "".join(f'<a class="pc rv" href="{link("projects", lang, lang, S)}"><div class="pci">{pthumb(p, lang)}</div>'
                    f'<div class="pct"><span class="kick">{E(L(p["ind"], lang))}</span><h3>{E(L(p["t"], lang))}</h3><p>{E(L(p["d"], lang)[0])}</p></div></a>' for p in PROJECTS[:3])
    steps = "".join(f'<div class="st rv"><b>{k+1:02d}</b><h4>{E(a)}</h4><p>{E(b)}</p></div>' for k, (a, b) in enumerate(HOW["steps"][lang]))
    hv = "" if S else (f'<video class="hbg" autoplay muted loop playsinline preload="auto" poster="{pre(lang)}assets/video/hero.jpg">'
                       f'<source src="{pre(lang)}assets/video/hero.mp4" type="video/mp4"></video>')
    return (f'<section class="hero" style="--bg:url(../video/hero.jpg)">{hv}{GRID_SVG}<div class="wrap heroin">'
            f'<div class="htxt"><span class="kick light">{E(T["hero_kicker"][lang])}</span><h1>{E(T["hero_h1"][lang])}</h1><p>{E(T["hero_p"][lang])}</p>'
            f'<div class="hbtns"><a class="btn lg" href="{link("contact", lang, lang, S)}">{E(T["cta"][lang])}{ico("arrow")}</a>'
            f'<a class="ghost lg" href="{link("equipment", lang, lang, S)}">{E(T["hero_btn2"][lang])}</a></div></div>'
            f'<div class="hcards"><div class="hc a">{vcard("D02", lang, VIDEOS["D02"]["title"][lang], "vc bare")}</div>'
            f'<div class="hc b">{vcard("C01", lang, VIDEOS["C01"]["title"][lang], "vc bare")}</div>'
            f'<div class="hc c">{vcard("E03", lang, VIDEOS["E03"]["title"][lang], "vc bare")}</div></div></div>'
            f'<div class="wrap"><div class="kpis">{stats}</div></div></section>'
            f'<section class="trust"><div class="wrap trin"><span class="tlab">{E(STR["trusted"][lang])}</span><div class="bdgs">{badges}</div></div></section>'
            f'<section class="sec"><div class="wrap"><div class="shead rv"><span class="kick">{E(CAPS_H[lang])}</span><h2>{E(CAPS_SUB[lang])}</h2></div><div class="caps">{caps}</div></div></section>'
            f'<section class="sec vids"><div class="wrap"><div class="shead row rv"><div><span class="kick light">{E(VSTR["vid_k"][lang])}</span><h2>{E(VSTR["vid_h"][lang])}</h2></div>'
            f'<a class="more light" href="{link("equipment", lang, lang, S)}{"" if S else "#video"}">{E(VSTR["watch_all"][lang])}{ico("arrow")}</a></div><div class="vgrid">{vids}</div></div></section>'
            f'<section class="sec alt"><div class="wrap"><div class="shead rv"><span class="kick">{E(STR["ind_h"][lang])}</span><h2>{E(STR["ind_sub"][lang])}</h2></div><div class="bento">{tiles}</div></div></section>'
            + media_band(lang) +
            f'<section class="sea"><div class="wrap seain"><div class="seat rv"><span class="kick light">{E(STR["k_sea"][lang])}</span><h2>{E(SEA_H[lang])}</h2><p>{E(SEA_P[lang])}</p><ul class="pts">{pts}</ul>'
            f'<p class="note">{E(SEA_NOTE[lang])}</p></div><div class="seam rv">{sea_map(lang)}</div></div></section>'
            + vietnam_band(lang, S) + export_band(lang) +
            f'<section class="sec"><div class="wrap"><div class="shead row rv"><div><span class="kick">{E(STR["k_feat"][lang])}</span><h2>{E(T["feat_h"][lang])}</h2></div>'
            f'<a class="more" href="{link("projects", lang, lang, S)}">{E(STR["all_prj"][lang])}{ico("arrow")}</a></div><div class="pcs">{feats}</div></div></section>'
            f'<section class="sec alt"><div class="wrap"><div class="shead rv"><span class="kick">{E(L(HOW["k"], lang))}</span><h2>{E(L(HOW["h"], lang))}</h2></div><div class="steps c4">{steps}</div></div></section>')


def body_solutions(lang, single=False):
    eqbycat = {"appliances": ["dryer", "care"], "vision": ["sort", "elec", "test"], "locks": ["lock", "sort"], "ev": ["auto"], "packaging": ["pack"], "garment": ["sort"]}
    out = [pagehead(T["sol_h"][lang], T["sol_sub"][lang], lang, "site/workshop-2.jpg")]
    for n, i in enumerate(INDUSTRIES):
        if i.get("pts"):  # the entry brings its own points instead of the machine list
            lis = "".join(f"<li>{E(x)}</li>" for x in L(i["pts"], lang))
        else:
            names = sorted([m for m in MACHINES if m["cat"] in eqbycat[i["id"]]], key=lambda m: (m["cat"] != "sort", m["vid"] is None))[:6]
            lis = "".join(f"<li>{E(m[lang])}</li>" for m in names)
        vc = INDUSTRY_VIDEO.get(i["id"])
        alt = next((m[lang] for m in MACHINES if m["img"] and "eq/" + m["img"] == i["img"]), L(i["t"], lang))  # a catalogue photo keeps its machine name
        pic = vcard(vc, lang, VIDEOS[vc]["title"][lang], "vc wide") if vc else img(i["img"], lang, alt)
        desc = L(i["d"], lang) + (("" if lang == "zh" else " ") + L(i["d2"], lang) if i.get("d2") else "")
        cta = (f'<a class="more" href="{sample_href(lang, single)}">{E(L(i["cta"], lang))}{ico("arrow")}</a>' if i.get("cta") else
               f'<a class="more" href="{link("contact", lang, lang, single)}">{E(T["quote"][lang])}{ico("arrow")}</a>')
        rel = f'<div class="wrap"><div class="cwall">{"".join(rel_card(r, lang) for r in i["rel"])}</div></div>' if i.get("rel") else ""
        out.append(f'<section class="ind{" rev" if n % 2 else ""}" id="{i["id"]}"><div class="wrap indin"><div class="indi rv">{pic}</div>'
                   f'<div class="indt rv"><span class="kick">{n+1:02d}</span><h2>{E(L(i["t"], lang))}</h2><p>{E(desc)}</p>{"<ul class=chk>" + lis + "</ul>" if lis else ""}'
                   f'{cta}</div></div>{rel}</section>')
    return "".join(out)


def rel_card(ref, lang):
    """One existing catalogue entry as a certificate-wall card: a clip code plays the clip, a photo opens enlarged."""
    if ref in VIDEOS:
        t = VIDEOS[ref]["title"][lang]
        return f'<div class="cw rv">{vcard(ref, lang, t)}<span>{E(t)}</span></div>'
    t = L(next((t for f, t in VISION if f == ref), None) or next(m for m in MACHINES if m["img"] == ref), lang)
    return f'<a class="cw rv" href="#" data-img="{pre(lang)}assets/img/eq/{ref}" data-title="{E(t)}">{img("eq/" + ref, lang, t)}<span>{E(t)}</span></a>'


CAT_ICO = {"dryer": "assembly", "care": "assembly", "pack": "laser", "auto": "assembly", "lock": "laser", "elec": "wrench", "test": "test", "sort": "vision"}
VISION = [("vision-hot-stamp-defect.jpg", {"en": "Hot-stamping defect detection", "vi": "Phát hiện lỗi ép nhũ", "zh": "烫金瑕疵检测"}),
          ("vision-laser-marking.jpg", {"en": "Vision-guided laser marking", "vi": "Khắc laser định vị bằng camera", "zh": "视觉定位激光打标"}),
          ("vision-assembly.jpg", {"en": "Vision-guided assembly", "vi": "Lắp ráp định vị bằng camera", "zh": "视觉定位组装"}),
          ("vision-screwdriving.jpg", {"en": "Vision-guided screw-driving", "vi": "Bắt vít định vị bằng camera", "zh": "视觉定位打螺丝"}),
          ("vision-glue-inspection.jpg", {"en": "Glue bead inspection", "vi": "Kiểm tra đường keo", "zh": "喷胶外观检测"}),
          ("vision-sorting.jpg", {"en": "Multi-material sorting", "vi": "Phân loại nhiều loại vật liệu", "zh": "多物料分选"})]


def body_equipment(lang, single=False):
    fl = dict(FILTERS)
    filt = (f'<button class="on" data-f="*">{E(STR["all"][lang])}</button><button data-f="video" class="vf">{ico("play")}{E(VSTR["with_video"][lang])}</button>'
            + "".join(f'<button data-f="{c}">{E(L(n, lang))}</button>' for c, n in FILTERS) + f'<button data-f="vis">{E(STR["vision_title"][lang])}</button>')
    cards = []
    def rank(m):  # featured clips first, then sharper footage, then photos, then placeholders
        v = VIDEOS.get(m["vid"]) if m["vid"] else None
        return (v is None, not (v and v["featured"]), -(max(v["width"], v["height"]) if v else 0), m["img"] is None)
    for m in sorted(MACHINES, key=rank):
        if m["vid"]:
            ph = vcard(m["vid"], lang, m[lang], "vc fill")
        elif m["img"]:
            ph = img("eq/" + m["img"], lang, m[lang])
        else:
            ph = f'<div class="noph">{ico(CAT_ICO[m["cat"]])}<span>{E(STR["noph"][lang])}</span></div>'
        cards.append(f'<div class="eq{" hasv" if m["vid"] else ""}" data-c="{m["cat"]}"><div class="eqi">{ph}</div>'
                     f'<div class="eqt"><span class="kick sm">{E(L(fl[m["cat"]], lang))}</span><h3>{E(m[lang])}</h3></div></div>')
    nvid = sum(1 for m in MACHINES if m["vid"])
    cards[nvid:nvid] = [f'<div class="eq" data-c="vis"><div class="eqi">{img("eq/" + f, lang, L(t, lang))}</div><div class="eqt"><span class="kick sm">{E(STR["vision_title"][lang])}</span><h3>{E(L(t, lang))}</h3></div></div>' for f, t in VISION]
    sub = VSTR["eq_sub"][lang].format(n=len(MACHINES), v=nvid)
    return (pagehead(L(PAGE_TITLES["equipment"], lang), sub, lang, "site/workshop-hq.jpg") + sort_spotlight(lang, single) + pcap_band(lang) +
            f'<section class="sec"><div class="wrap"><div id="video" class="anchor"></div><div class="filters">{filt}</div><div class="eqgrid">{"".join(cards)}</div></div></section>')


def pcap_band(lang):
    """Process and inspection capabilities (2026-11-26): written as capabilities, with no parameters and no customer."""
    items = "".join(f'<div class="cap rv"><div class="capi">{ico(k)}</div><h3>{E(L(t, lang))}</h3><p>{E(L(d, lang))}</p></div>' for k, t, d in PCAP["items"])
    return (f'<section class="sec alt" id="capabilities"><div class="wrap"><div class="shead rv"><span class="kick">{E(L(PCAP["k"], lang))}</span>'
            f'<h2>{E(L(PCAP["h"], lang))}</h2><p class="lead">{E(L(PCAP["lead"], lang))}</p></div><div class="caps">{items}</div></div></section>')


def sort_spotlight(lang, single=False):
    apps = "".join(f'<a class="cw rv" href="#" data-img="{pre(lang)}assets/img/eq/{f}" data-title="{E(L(t, lang))}">{img("eq/" + f, lang, L(t, lang))}<span>{E(L(t, lang))}</span></a>' for f, t in SORT["apps"])
    out = [f'<section class="sec alt" id="ai-sorting"><div class="wrap"><div class="shead rv"><span class="kick">{E(L(SORT["k"], lang))}</span><h2>{E(L(SORT["h"], lang))}</h2>'
           f'<p class="lead">{E(L(SORT["lead"], lang))}</p></div><div class="cwall">{apps}</div></div></section>']
    for n, m in enumerate(SORT["models"]):
        lis = "".join(f"<li>{E(x)}</li>" for x in L(m["d"], lang)) + f'<li>{E(L(SORT["note"], lang))}</li>'
        out.append(f'<section class="prj{" rev" if n % 2 else ""}"><div class="wrap prjin"><div class="pics n1 rv">{img(m["img"], lang, L(m["t"], lang))}</div>'
                   f'<div class="prjt rv"><span class="kick">{E(L(m["k"], lang))}</span><h2>{E(L(m["t"], lang))}</h2><ul class="chk">{lis}</ul>'
                   f'<a class="more" href="{link("contact", lang, lang, single)}">{E(T["quote"][lang])}{ico("arrow")}</a></div></div></section>')
    return "".join(out)


def qgrid(S, lang):
    """Four items only (owner's rule, 2026-11-25): product, output and cycle, key processes, inspection."""
    cells = "".join(f'<div><dt>{E(L(QHEAD[k], lang))}</dt><dd>{E(L(S["q"][k], lang))}</dd></div>' for k in ("product", "output", "process", "inspect"))
    return f'<dl class="qgrid">{cells}</dl>'


def sample_band(lang, S=None, single=False):
    """Projects-page band for designs and concepts (LT-ASW, LT-PRV, PTC line, LT-PF600).
    The video code may differ by language; an entry without a video shows its main render, and one without media is text only."""
    S = S or SAMPLE
    title = L(S["h"], lang)
    code = L(S["vid"], lang) if S.get("vid") else None
    if code:  # longer than a minute, so vcard's 0:ss duration cannot be used
        media = (f'<button type="button" class="vc wide" data-src="{pre(lang)}assets/video/{code}.mp4" data-title="{E(title)}" data-o="l" '
                 f'aria-label="{E(VSTR["play"][lang])}: {E(title)}"><img src="{vposter(code, lang)}" alt="{E(title)}" loading="lazy">'
                 f'<span class="play">{ico("play")}</span><span class="dur">{S["dur"]}</span></button>')
    elif S.get("main"):
        f, c = S["main"]
        media = f'<a class="xsmain" href="#" data-img="{pre(lang)}assets/img/{f}" data-title="{E(L(c, lang))}">{img(f, lang, L(c, lang))}</a>'
    else:
        media = ""
    facts = qgrid(S, lang) if S.get("q") else '<ul class="chk">' + "".join(f"<li>{E(x)}</li>" for x in L(S["d"], lang)) + "</ul>"
    th = "".join(f'<a href="#" data-img="{pre(lang)}assets/img/{f}" data-title="{E(L(c, lang))}">{img(f, lang, L(c, lang))}<span>{E(L(c, lang))}</span></a>' for f, c in S.get("imgs", []))
    if S.get("demo"):
        demo = S["demo"] if "#" in S["demo"] else f'{S["demo"]}?lang={lang}'
        cta = (f'<div class="xscta"><a class="btn" href="{pre(lang)}assets/demo/{demo}" target="_blank" rel="noopener">{E(L(S["cta"], lang))}{ico("arrow")}</a>'
               f'<small>{E(L(S["cta2"], lang))}</small></div>')
    else:
        cta = f'<div class="xscta"><a class="btn" href="{link("contact", lang, lang, single)}">{E(T["quote"][lang])}{ico("arrow")}</a></div>'
    pdf = (f'<p class="xsnote"><a href="{pre(lang)}assets/doc/{S["pdf"]}" target="_blank" rel="noopener" style="color:#ffd9b3">{E(L(S["pdf_l"], lang))}</a></p>'
           if S.get("pdf") else "")
    head = f'<span class="kick light">{E(L(S["k"], lang))}</span><h2>{E(title)}</h2><span class="xstag">{E(L(S["tag"], lang))}</span><p>{E(L(S["p"], lang))}</p>'
    tail = f'{cta}{pdf}<p class="xsnote">{E(L(S["note"], lang))}</p>'
    if media:
        left = f'<div class="rv">{media}{"<div class=xsth>" + th + "</div>" if th else ""}</div>'
        right = f'<div class="rv">{head}{facts}{tail}</div>'
    else:  # text only: the four items take the place of the picture
        left = f'<div class="rv xsq">{facts}</div>'
        right = f'<div class="rv">{head}{tail}</div>'
    return f'<section class="sec tour xs" id="{S["id"]}"><div class="wrap"><div class="xsin">{left}{right}</div></div></section>'


def body_projects(lang, single=False):
    out = [pagehead(L(PAGE_TITLES["projects"], lang), STR["prj_sub"][lang], lang, "eq/ptc-line-a.jpg"), sample_band(lang, SAMPLE_PTC, single), sample_band(lang, SAMPLE2, single), sample_band(lang, SAMPLE_PF, single), sample_band(lang, SAMPLE, single)]
    for n, p in enumerate(PROJECTS):
        pics = (vcard(p["vid"], lang, L(p["t"], lang), "vc fill") if p.get("vid") else "") + "".join(img(i, lang, L(p["t"], lang)) for i in p["imgs"])
        npics = len(p["imgs"]) + (1 if p.get("vid") else 0)
        lis = "".join(f"<li>{E(x)}</li>" for x in L(p["d"], lang))
        out.append(f'<section class="prj{" rev" if n % 2 else ""}"><div class="wrap prjin"><div class="pics n{npics}{" hv" if p.get("vid") else ""} rv">{pics}</div>'
                   f'<div class="prjt rv"><span class="kick">{E(L(p["ind"], lang))}</span><h2>{E(L(p["t"], lang))}</h2><ul class="chk">{lis}</ul></div></div></section>')
    return "".join(out)


def body_innovation(lang, single=False):
    creds = "".join(f'<div class="cred rv"><div class="credi">{ico("patent" if t is IC_REG or t["en"].endswith("granted patents") else "badge")}</div><h3>{E(L(t, lang))}</h3><p>{E(L(d, lang))}</p></div>'
                    for k, (t, d) in enumerate(CREDS))
    caps = "".join(f'<div class="cap rv"><div class="capi">{ico(k)}</div><span class="num">0{n+1}</span><h3>{E(L(t, lang))}</h3><p>{E(L(d, lang))}</p></div>' for n, (k, t, d) in enumerate(CAPS))
    c = PAT_COLS[lang]
    rows = "".join(f'<tr><td class="mono">{no}</td><td>{E(L(t, lang))}</td><td>{E(L(PAT_TYPE[ty], lang))}</td>'
                   f'<td><span class="st-{"g" if stt == "r" else stt}">{E(L(PAT_STATUS[stt], lang))}</span></td></tr>' for no, ty, stt, t in PATENTS)
    wall = "".join(f'<a class="cw rv" href="#" data-img="{pre(lang)}assets/img/{f}" data-title="{E(L(t, lang))}">{img(f, lang, L(t, lang))}<span>{E(L(t, lang))}</span></a>' for f, t in CERTWALL)
    return (pagehead(L(PAGE_TITLES["innovation"], lang), INNOV_SUB[lang], lang, "eq/vision-laser-marking.jpg") +
            f'<section class="sec"><div class="wrap"><div class="shead rv"><span class="kick">{E(STR["k_creds"][lang])}</span><h2>{E(CREDS_H[lang])}</h2></div><div class="creds">{creds}</div></div></section>'
            f'<section class="sec alt"><div class="wrap"><div class="shead rv"><span class="kick">{E(VSTR["certwall_k"][lang])}</span><h2>{E(VSTR["certwall_h"][lang])}</h2><p class="lead">{E(VSTR["certwall_note"][lang])}</p></div><div class="cwall">{wall}</div></div></section>'
            + media_band(lang) +
            f'<section class="sec alt"><div class="wrap"><div class="shead rv"><span class="kick">{E(CAPS_H[lang])}</span><h2>{E(CAPS_SUB[lang])}</h2></div><div class="caps">{caps}</div></div></section>'
            f'<section class="sec"><div class="wrap"><div class="shead rv"><span class="kick">{E(STR["k_pat"][lang])}</span><h2>{E(PATENTS_H[lang])}</h2></div>'
            f'<div class="tbl rv"><table><tr><th>{c[0]}</th><th>{c[1]}</th><th>{c[2]}</th><th>{c[3]}</th></tr>{rows}</table></div></div></section>')


def body_about(lang, single=False):
    paras = "".join(f"<p>{E(x)}</p>" for x in ABOUT["p"][lang])
    vals = "".join(f'<div class="val rv"><b>{k+1:02d}</b><h3>{E(a)}</h3><p>{E(b)}</p></div>' for k, (a, b) in enumerate(ABOUT["values"][lang]))
    tl = "".join(f'<div class="tl rv"><b>{y}</b><p>{E(L(t, lang))}</p></div>' for y, t in TIMELINE)
    gal = "".join(f'<a href="#" data-img="{pre(lang)}assets/img/site/{g}.jpg" data-title="{E(STR["plant_h"][lang])}">{img(f"site/{g}.jpg", lang, "")}</a>'
                  for g in ["entrance-hq", "reception", "rnd-1", "rnd-2", "workshop-hq", "workshop-3", "workshop-4", "corridor", "honour-wall-2"])
    stats = "".join(f'<div><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in T["stats"][lang])
    return (pagehead(L(ABOUT["h"], lang), "", lang, "site/entrance-hq.jpg") +
            f'<section class="sec"><div class="wrap about"><div class="rv">{paras}</div><div class="abimg rv">{img("site/honour-wall-2.jpg", lang, "")}</div></div>'
            f'<div class="wrap"><div class="kpis dark">{stats}</div></div></section>'
            f'<section class="sec tour"><div class="wrap tourin"><div class="rv">{vcard("K01", lang, VSTR["tour_h"][lang], "vc wide")}</div>'
            f'<div class="rv"><span class="kick light">{E(VSTR["tour_k"][lang])}</span><h2>{E(VSTR["tour_h"][lang])}</h2><p>{E(VSTR["tour_p"][lang])}</p></div></div></section>'
            + media_band(lang) +
            f'<section class="sec alt"><div class="wrap"><div class="shead rv"><span class="kick">{E(STR["k_tl"][lang])}</span><h2>{E(TIMELINE_H[lang])}</h2></div><div class="tline">{tl}</div></div></section>'
            f'<section class="sec"><div class="wrap"><div class="shead rv"><span class="kick">{E(STR["k_why"][lang])}</span><h2>{E(STR["why_h"][lang])}</h2></div><div class="vals">{vals}</div></div></section>'
            f'<section class="sec alt"><div class="wrap"><div class="shead rv"><span class="kick">{E(STR["k_plant"][lang])}</span><h2>{E(STR["plant_h"][lang])}</h2></div><div class="gallery g9">{gal}</div></div></section>')


def body_contact(lang, single=False):
    cc = STR["contact_cards"][lang]; R = lambda k: L(RFQ[k], lang)
    faq = "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in FAQ[lang])

    def chips(key, items):
        c = "".join(f'<label class="chip"><input type="checkbox" value="{E(L(i, lang))}"><span>{E(L(i, lang))}</span></label>' for i in items)
        return f'<fieldset class="full chips" data-l="{E(R(key))}"><legend>{E(R(key))}<small>{E(R("multi"))}</small></legend><div>{c}</div></fieldset>'
    form = (f'<form class="rfq" data-to="{EMAIL}" data-subj="{E(R("subj"))}">'
            f'<div class="rfqh full"><h3>{E(R("h"))}</h3><p>{E(R("p"))}</p></div>'
            + chips("areas_l", RFQ["areas"]) +
            f'<label>{E(R("name"))}<input name="name" data-l="{E(R("name"))}" required autocomplete="name"></label>'
            f'<label>{E(R("contact"))}<input name="contact" data-l="{E(R("contact"))}" required></label>'
            f'<label class="full">{E(R("company"))}<input name="company" data-l="{E(R("company"))}" required autocomplete="organization"></label>'
            + chips("want_l", RFQ["wants"]) +
            f'<label class="full">{E(R("msg"))}<textarea name="message" data-l="{E(R("msg_k"))}" rows="3" placeholder="{E(R("ph"))}"></textarea></label>'
            f'<button class="btn lg full" type="submit">{E(R("send"))}{ico("arrow")}</button></form>'
            f'<div class="rfqdone" hidden><h3>{E(R("done_h"))}</h3><p>{E(R("done_p").format(mail=EMAIL, phone=PHONE))}</p>'
            f'<textarea readonly rows="8" aria-label="{E(R("msg_k"))}"></textarea>'
            f'<div class="rfqact"><button type="button" class="btn sm rfqcopy" data-ok="{E(R("copied"))}">{E(R("copy"))}</button><button type="button" class="rfqback">{E(R("back"))}</button></div></div>')
    cards = (f'<div class="cc" id="sample-test">{ico("test")}<h4>{E(L(SAMPLE_TEST["h"], lang))}</h4><p>{E(L(SAMPLE_TEST["p"], lang))}</p></div>'
             f'<div class="cc">{ico("mail")}<h4>{E(cc[0])}</h4><a href="mailto:{EMAIL}">{EMAIL}</a></div>'
             f'<div class="cc">{ico("phone")}<h4>{E(cc[1])}</h4><a href="tel:{PHONE_TEL}">{PHONE}</a></div>'
             f'<div class="cc">{ico("globe")}<h4>{E(cc[2])}</h4><p>{E(CONTACT["addr"][lang])}</p></div>')
    return (pagehead(L(CONTACT["h"], lang), L(CONTACT["sub"], lang), lang, "site/design-office.jpg") +
            f'<section class="sec"><div class="wrap contact"><div class="formbox rv">{form}</div><div class="ccs rv">{cards}</div></div></section>'
            f'<section class="sec alt"><div class="wrap narrow"><div class="shead rv"><span class="kick">FAQ</span><h2>{E(STR["faq_h"][lang])}</h2></div><div class="faq">{faq}</div></div></section>')


def body_careers(lang, single=False):
    C, R = CAREERS, lambda k: L(CAREERS[k], lang)
    st = T["stats"][lang]; n = sum(len(r[2]) for r in C["regions"])
    tiles = [st[0], st[1], st[4], (R("vn_k"), R("vn_v")), (str(n), R("open"))]
    kp = "".join(f'<div><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in tiles)

    def reg(r):
        jobs = "".join(f'<div class="job"><b>{E(L(t, lang))}</b><p>{E(L(d, lang))}</p></div>' for t, d in r[2])
        return f'<div class="jobreg rv"><h3>{E(L(r[0], lang))}<small>{E(L(r[1], lang))}</small></h3>{jobs}</div>'
    a, b, c = C["regions"]
    cards = lambda rows: "".join(f'<div class="val rv"><b>{k + 1:02d}</b><h3>{E(L(t, lang))}</h3><p>{E(L(d, lang))}</p></div>' for k, (t, d) in enumerate(rows))
    gal = "".join(f'<a href="#" data-img="{pre(lang)}assets/img/site/{g}.jpg" data-title="{E(R("life_h"))}">{img(f"site/{g}.jpg", lang, "")}</a>'
                  for g in ["rnd-1", "design-office", "workshop-hq", "workshop-3", "rnd-2", "workshop-4"])
    href = f'mailto:{EMAIL}?subject={quote(R("subj"))}'
    return (pagehead(R("nav"), R("sub"), lang, "site/workshop-hq.jpg") +
            f'<section class="sec careers"><div class="wrap"><div class="shead rv"><h2>{E(R("h"))}</h2><p>{E(R("p"))}</p></div><div class="kpis dark rv">{kp}</div></div></section>'
            f'<section class="sec alt"><div class="wrap"><div class="shead rv"><h2>{E(R("roles_h"))}</h2></div><div class="jobs"><div class="jobcol">{reg(a)}</div><div class="jobcol">{reg(b)}{reg(c)}</div></div></div></section>'
            f'<section class="sec"><div class="wrap"><div class="shead rv"><h2>{E(R("why_h"))}</h2></div><div class="vals c3">{cards(C["why"])}</div></div></section>'
            f'<section class="sec alt"><div class="wrap"><div class="shead rv"><h2>{E(R("life_h"))}</h2></div><div class="gallery rv">{gal}</div></div></section>'
            f'<section class="sec"><div class="wrap"><div class="shead rv"><h2>{E(R("how_h"))}</h2></div><div class="vals c4">{cards(C["steps"])}</div>'
            f'<div class="jobapply rv"><p>{E(R("apply").format(mail=EMAIL))}</p><a class="btn" href="{href}">{E(R("btn"))}{ico("arrow")}</a></div></div></section>')


BODY = {"index": body_index, "solutions": body_solutions, "equipment": body_equipment, "projects": body_projects,
        "innovation": body_innovation, "about": body_about, "careers": body_careers, "contact": body_contact}


def js(lang, inline=False):
    code = (ROOT / "assets/js/site.js").read_text()
    return f"<script>{code}</script>" if inline else f'<script src="{pre(lang)}assets/js/site.js" defer></script>'


def build_site():
    for lang in LANGS:
        d = ROOT if lang == "en" else ROOT / lang
        d.mkdir(exist_ok=True)
        for page in PAGES:
            out = head(page, lang) + header(page, lang) + "<main>" + BODY[page](lang) + "</main>" + footer(lang) + js(lang) + "</body></html>"
            (d / f"{page}.html").write_text(out, encoding="utf-8")
    print("site pages:", len(LANGS) * len(PAGES))


def build_previews():
    out = ROOT / "preview"; out.mkdir(exist_ok=True)
    cache = {}
    def inline(m):
        rel = m.group(2)
        if rel not in cache:
            cache[rel] = "data:image/jpeg;base64," + base64.b64encode((ROOT / "assets" / "img" / rel).read_bytes()).decode()
        return m.group(1) + cache[rel]
    def vinline(rel):
        if rel not in cache:
            cache[rel] = "data:image/jpeg;base64," + base64.b64encode((ROOT / "assets" / rel).read_bytes()).decode()
        return cache[rel]
    for lang in LANGS:
        parts = [head("index", lang, inline=True), header("index", lang, single=True), "<main>"]
        for page in PAGES:
            parts.append(f'<div id="{page}" class="anchor"></div>' + BODY[page](lang, single=True))
        parts.append("</main>" + footer(lang, single=True) + js(lang, inline=True) + "</body></html>")
        s = "".join(parts)
        s = re.sub(r'data-img="(?:\.\./)?assets/img/([^"]+)"', lambda m: f'data-img="{DOMAIN}/assets/img/{m.group(1)}"', s)
        s = re.sub(r'((?:src="|poster="|url\())(?:\.\./)?(?:assets/)?(video/[^")]+\.jpg)', lambda m: m.group(1) + vinline(m.group(2)), s)
        s = re.sub(r'(?:\.\./)?assets/video/([A-Z0-9]+\.mp4)', DOMAIN + r'/assets/video/\1', s)
        s = re.sub(r'((?:src="|href="|url\())(?:\.\./)?(?:assets/)?img/([^")]+)', inline, s)
        (out / f"longteng_preview_{lang}.html").write_text(s, encoding="utf-8")
    print("previews written")


if __name__ == "__main__":
    build_site()
    build_previews()
