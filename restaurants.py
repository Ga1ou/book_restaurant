"""The restaurants the window lists, and how each one takes bookings.

Read on 2026-12-31 from two shared Google Maps lists ("AI Foodie" and "職男聚", 19 places
each) and from each place's page on Google Maps: the name, the district, the phone number
and the booking link the restaurant itself gives there. Only public details are kept.

To add a restaurant, copy a line of RESTAURANTS and change it. tests/test_book_restaurant.py
checks that every line is complete.
"""

# ---- The two lists ---------------------------------------------------------------
AI_FOODIE = "AI Foodie"
ZHI_NAN_JU = "職男聚"
GROUPS = [AI_FOODIE, ZHI_NAN_JU]

# ---- How a restaurant takes bookings ---------------------------------------------
INLINE = "inline"          # inline.app, the booking system most restaurants in Taiwan use
OPENTABLE = "opentable"    # opentable.com.tw
GOOGLE = "google"          # "Reserve with Google", inside Google Maps
ODDLE = "oddle"            # reserve.oddle.me
WEBSITE = "website"        # the restaurant's own site
LINE = "line"              # a chat with the restaurant's LINE official account
PHONE = "phone"            # no online booking: call them

# What the window and the cheat sheet call each of them.
CHANNEL_NAMES = {
    INLINE: "inline 線上訂位",
    OPENTABLE: "OpenTable 線上訂位",
    GOOGLE: "Google 訂位",
    ODDLE: "Oddle 線上訂位",
    WEBSITE: "餐廳自己的網站",
    LINE: "LINE 官方帳號",
    PHONE: "只能打電話",
}
# Channels where the person picks the party size, date and time on a booking page.
BOOKING_PAGE_CHANNELS = (INLINE, OPENTABLE, GOOGLE, ODDLE, WEBSITE)


def _place(name, group, area, phone, channel, url, cid, hint=""):
    """One restaurant. cid is the place's number on Google Maps; hint is shown on the cheat sheet."""
    return {"name": name, "group": group, "area": area, "phone": phone, "channel": channel,
            "url": url, "cid": cid, "hint": hint}


def _inline(path):
    return "https://inline.app/booking/" + path


def _opentable(number):
    return "https://www.opentable.com.tw/restaurant/profile/%s" % number


def _google(code):
    return "https://www.google.com/maps/reserve/v/dine/c/" + code


RESTAURANTS = [
    # ---- AI Foodie -----------------------------------------------------------------
    _place("漫草玖零", AI_FOODIE, "台南北區", "06-221-0939", PHONE, "", "16799574331943977795"),
    _place("和が家日式家庭料理", AI_FOODIE, "台南中西區", "06-221-8818", PHONE, "", "17779812273281332611"),
    _place("金禾 忠義店", AI_FOODIE, "台南中西區", "0977-550-899", INLINE,
           _inline("-MURsCBOhqjnxvrMmBDN:inline-live-2/-MURsCJU7gd-2LCrItEc"), "17218029971334980659"),
    _place("隱炭日式炭火餐酒 Izakaya", AI_FOODIE, "台北松山區", "02-2577-8818", INLINE,
           _inline("-OeVHSjQop4_mTeGWkrj:inline-live-3/-OeVHSp_t12hGWwO5Hxn"), "1776636352908661970"),
    _place("創作串燒-野崎", AI_FOODIE, "台北大安區", "02-2779-0335", INLINE,
           _inline("-NgYJdLSmt5-TfTUoKUx:inline-live-3/-NgYJdZaBY2NmD3qA7M5"), "12877123535572070519"),
    _place("鳥哲 燒物專門店", AI_FOODIE, "台北士林區", "02-2831-0166", OPENTABLE,
           _opentable(178766), "14901289739211162279"),
    _place("山男 現代居酒屋", AI_FOODIE, "台北大安區", "02-2704-0200", INLINE,
           _inline("-NIlTwarYEseRAQT6R0Z:inline-live-3/-NIlTwnJQQ_a2Es3BO3P"), "15673052610198298639"),
    _place("de nuit", AI_FOODIE, "台北大安區", "02-2700-1958", INLINE,
           _inline("denuit/denuit"), "16216529995124386255"),
    _place("Chaud Doux", AI_FOODIE, "台北松山區", "02-2715-5133", INLINE,
           _inline("Chaud-Doux/Chaud-Doux"), "10050447152157867607"),
    _place("Oie Taipei", AI_FOODIE, "台北大安區", "02-2711-8648", INLINE,
           _inline("-ODeyMb67ol77fcr5vQB:inline-live-3/-ODeyMjeIdwZ_oqR0kQ7"), "2886861487588790523"),
    _place("Try Now Town 空中餐酒吧", AI_FOODIE, "台北中山區", "02-8502-2666", GOOGLE,
           _google("8cVMZN83ugY"), "7590919760950485738"),
    _place("PS TAPAS 西班牙餐酒館", AI_FOODIE, "台北大安區", "02-2740-9090", INLINE,
           _inline("pstapas/patapas1"), "187214220925170337"),
    _place("DOMANI 義式餐廳", AI_FOODIE, "台北大安區", "02-8772-3355", INLINE,
           _inline("-MOeopu8w-TVcceZE0XX:inline-live-2/-MOeoq87-JbnXd-kLw_g"), "11073101251264558376"),
    _place("Botega del vin", AI_FOODIE, "台北大安區", "02-2752-5330", PHONE, "", "12675620841371669157"),
    _place("solo pasta", AI_FOODIE, "台北大安區", "02-2775-3645", PHONE, "", "594422370023796917"),
    _place("小後苑 大直", AI_FOODIE, "台北中山區", "02-8502-5657", PHONE, "", "15745339887661954948"),
    _place("GUMGUM Beer & Wings 剛剛信義本店", AI_FOODIE, "台北信義區", "02-2758-5987", INLINE,
           _inline("-L6K4QGW3-mklfKrYxuM"), "15607092943688749478",
           hint="這是整個品牌的訂位頁，請先在網頁上選「信義本店」。"),
    _place("A Beach 101&Pizza", AI_FOODIE, "台北信義區", "02-2722-2324", WEBSITE,
           "https://abeach101.abgd.app/", "15500856152460983552",
           hint="在餐廳網站上方按「訂位」。"),
    _place("JUJU Spanish Gastrobar", AI_FOODIE, "台北松山區", "02-2579-2005", INLINE,
           _inline("-MecpGDP58nAbnJCJQIE:inline-live-2/-MecpGN_3PpTwlhU1ILT"), "13340412709337211466"),

    # ---- 職男聚 --------------------------------------------------------------------
    _place("酒囊飯袋 家常菜餐廳", ZHI_NAN_JU, "新北貢寮區", "02-2494-1996", PHONE, "", "587642258686761977"),
    _place("酒莊美食餐廳", ZHI_NAN_JU, "新北萬里區", "02-2492-1616", PHONE, "", "10768103166082931650"),
    _place("霑泊鍋物", ZHI_NAN_JU, "台北內湖區", "02-2657-5208", OPENTABLE,
           _opentable(209840), "2030570067917319075",
           hint="OpenTable 頁面上的店名是「陞豪火鍋」，地址相同（瑞光路188巷60號）。不放心就打電話。"),
    _place("酒酉炭火串燒居酒屋", ZHI_NAN_JU, "台北中山區", "02-2521-0767", GOOGLE,
           _google("vlAw9RTLDmQ"), "14734553170691962404"),
    _place("陳三 Chen*3 Bistro", ZHI_NAN_JU, "台北內湖區", "02-2796-1126", LINE,
           "https://lin.ee/RTfjfuG", "3728557744614120153"),
    _place("凨餐酒 Fong Bar & Kitchen", ZHI_NAN_JU, "台北大安區", "02-2711-6377", GOOGLE,
           _google("prRYlFD3t-s"), "1912723424377067693"),
    _place("四月餐酒館 Fuzzy April", ZHI_NAN_JU, "台北松山區", "02-2720-2221", INLINE,
           _inline("-N8MaT-9hWVQbAaaFI3m:inline-live-1/-N8MaTELVO5w-S7pewyJ"), "16328591775865237424"),
    _place("霸味薑母鴨", ZHI_NAN_JU, "新北三重區", "02-2987-7904", PHONE, "", "1247454145355116465"),
    _place("Joiny Taipei 招台北餐酒館", ZHI_NAN_JU, "台北大安區", "02-2771-0915", GOOGLE,
           _google("3cnuN0fpjLk"), "16472582369570715612"),
    _place("雞匠串燒居酒屋 Torisho", ZHI_NAN_JU, "台北大安區", "02-8773-8875", WEBSITE,
           "https://torisho-taipei.pages.dev/#booking", "14682356727083470865",
           hint="訂位在網頁的「線上訂位」區塊，網站會請你用 LINE 登入。"),
    _place("老主顧紅蟳薑母鴨總店", ZHI_NAN_JU, "台北中山區", "02-2595-2328", PHONE, "", "99213283320540273"),
    _place("蔣母鴨 炭火薑母鴨專門店", ZHI_NAN_JU, "台北中山區", "02-8772-5252", INLINE,
           _inline("-O5Xh2e1N0e1dNrEgn_t:inline-live-3/-P1-LTsU8h4dC8ZP6EVO"), "17266368611232768206"),
    _place("巷上食璞川菜客家菜", ZHI_NAN_JU, "台北內湖區", "02-8752-5382", PHONE, "", "2084257861621380680"),
    _place("禧太炭火燒肉店", ZHI_NAN_JU, "台北大安區", "0989-216-868", LINE,
           "https://lin.ee/9afhI8e", "7420420931365528268"),
    _place("喜果屋炭火串燒", ZHI_NAN_JU, "台北內湖區", "02-8751-0707", PHONE, "", "5530672581388708736"),
    _place("柒息地串燒居酒屋 長安總店", ZHI_NAN_JU, "台北中山區", "02-2567-2770", GOOGLE,
           _google("8Z52Ip3InCo"), "15791231228155616226"),
    _place("老朋友小酌熱炒", ZHI_NAN_JU, "台北大安區", "02-2325-2656", PHONE, "", "18042055552861854600"),
    _place("完鍋子熱炒", ZHI_NAN_JU, "台北松山區", "02-8771-3603", ODDLE,
           "https://reserve.oddle.me/zh_TW/onewok", "8074362751925394351"),
    _place("JAPOLI 義大利餐酒館", ZHI_NAN_JU, "台北大安區", "02-2731-6633", INLINE,
           _inline("-MscDHUgCMB2gps7OB4p:inline-live-2/-OiMAsg2RWll0jgLVmTR"), "10156482537543280598"),
]


def find_restaurant(name):
    """The restaurant with this name, or None."""
    for restaurant in RESTAURANTS:
        if restaurant["name"] == name:
            return restaurant
    return None


def restaurants_in(group=None):
    """The restaurants of one list, in the order of the list. No group means all of them."""
    return [restaurant for restaurant in RESTAURANTS if group in (None, restaurant["group"])]
