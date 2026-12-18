"""
What the reference-speaker registration form offers, and the consent text the speaker signs.

The back end is the one place these live: it sends them to the form and rejects any answer that
isn't on the list. Provinces are the 63 traditional provinces (before the 2025 mergers), because the
home province tells us about the speaker's dialect background and speakers still name their home
that way.
"""

# Recorded with every signature. Change it whenever the consent text changes.
# "draft-4": wording written by the developers, NOT yet checked by a supervisor or ethics. Still to add
# once known: how long the recordings are kept, and who owns the data if the project changes institution.
CONSENT_VERSION = "draft-4"
CONTACT_EMAIL = "lucasfkoh@gmail.com"

CONSENT_TEXT = {
    "vi": [
        "Tôi hiểu rằng nhóm nghiên cứu dự án Vietnamese Tutor sẽ ghi âm giọng nói của tôi. Các bản ghi âm "
        "được dùng làm giọng mẫu của người bản ngữ, để ứng dụng học thanh điệu tiếng Việt so sánh với cách "
        "phát âm của người học.",
        "Nhóm nghiên cứu sẽ thu thập hai loại thông tin: bản ghi âm giọng nói của tôi, và các thông tin tôi "
        "điền trong biểu mẫu này (họ tên, ngày sinh, giới tính, nơi cư trú, quê quán, giọng nói và chữ ký).",
        "Bản ghi âm sẽ được máy tính phân tích (cao độ và độ dài của từng âm tiết). Bản ghi âm có thể được "
        "phát cho người học trong ứng dụng, làm ví dụ về cách đọc từng từ hoặc câu. Ngoài ứng dụng, bản ghi "
        "âm sẽ không được công bố hay chuyển cho người ngoài nhóm nghiên cứu.",
        "Bản ghi âm và thông tin trong biểu mẫu được lưu trữ an toàn trên máy tính hoặc nơi lưu trữ do nhóm "
        "quản lý, và không được đưa lên kho mã nguồn công khai. Họ tên của tôi sẽ không xuất hiện trong ứng "
        "dụng hay trong kết quả nghiên cứu.",
        "Các số liệu đo được từ giọng nói của tôi (ví dụ đường cong cao độ), không kèm họ tên hay thông tin cá "
        "nhân, có thể được đưa vào mã nguồn công khai của ứng dụng và các báo cáo nghiên cứu.",
        "Dữ liệu chỉ được dùng cho dự án này và các phiên bản sau của ứng dụng.",
        "Việc tham gia hoàn toàn tự nguyện. Tôi có thể dừng bất cứ lúc nào và đề nghị nhóm nghiên cứu xóa bản "
        "ghi âm và thông tin cá nhân của tôi. Các số liệu đã được công bố ẩn danh có thể không thu hồi được.",
        "Tôi hiểu rằng nếu có câu hỏi hoặc muốn rút lại sự tham gia, tôi có thể liên hệ với nhóm nghiên cứu "
        "qua địa chỉ " + CONTACT_EMAIL + ".",
        "Tôi xác nhận rằng tôi đã đủ 18 tuổi.",
    ],
    "en": [
        "I understand that the Vietnamese Tutor research team will record my voice. The recordings will be used "
        "as a native-speaker model, so that a Vietnamese tone-learning app can compare learners' pronunciation "
        "with it.",
        "The team will collect two kinds of information: recordings of my voice, and the details I enter on "
        "this form (name, date of birth, gender, country of residence, home city and province, dialect, and "
        "signature).",
        "The recordings will be analysed by computer (the pitch and length of each syllable). They may be "
        "played to learners inside the app, as an example of how to say each word or phrase. Outside the app, "
        "they will not be published or given to anyone outside the research team.",
        "The recordings and the details on this form are stored securely on the team's computer or on storage "
        "the team manages, and are never put in the public code repository. My name will not appear in the "
        "app or in the research results.",
        "Measurements taken from my voice (for example pitch curves), without my name or personal details, may "
        "be included in the app's public source code and in research reports.",
        "The data will be used only for this project and later versions of the app.",
        "Taking part is entirely voluntary. I can stop at any time and ask the research team to delete my "
        "recordings and personal details. Measurements already published anonymously may not be possible to "
        "take back.",
        "I understand that if I have questions, or want to withdraw, I can contact the research team at "
        + CONTACT_EMAIL + ".",
        "I confirm that I am 18 years of age or older.",
    ],
}

GENDERS = [
    {"value": "female", "vi": "Nữ", "en": "Female"},
    {"value": "male", "vi": "Nam", "en": "Male"},
    {"value": "other", "vi": "Khác", "en": "Other"},
    {"value": "prefer_not_to_say", "vi": "Không muốn nêu", "en": "Prefer not to say"},
]

DIALECTS = [
    {"value": "northern", "vi": "Giọng miền Bắc (Hà Nội, đồng bằng Bắc Bộ)", "en": "Northern (Hà Nội, Red River Delta)"},
    {"value": "north_central", "vi": "Giọng Bắc Trung Bộ (Thanh Hóa, Nghệ An, Hà Tĩnh)", "en": "North Central (Thanh Hóa, Nghệ An, Hà Tĩnh)"},
    {"value": "central", "vi": "Giọng miền Trung (Huế, Đà Nẵng, Quảng Nam...)", "en": "Central (Huế, Đà Nẵng, Quảng Nam...)"},
    {"value": "southern", "vi": "Giọng miền Nam (Sài Gòn, đồng bằng sông Cửu Long)", "en": "Southern (Sài Gòn, Mekong Delta)"},
    {"value": "other", "vi": "Khác", "en": "Other"},
]

# "Other" asks for the country in words (country_other).
COUNTRIES = [
    {"value": "VN", "label": "Việt Nam / Vietnam"},
    {"value": "AU", "label": "Úc / Australia"},
    {"value": "US", "label": "Hoa Kỳ / United States"},
    {"value": "GB", "label": "Anh / United Kingdom"},
    {"value": "CA", "label": "Canada"},
    {"value": "SG", "label": "Singapore"},
    {"value": "other", "label": "Khác / Other"},
]

OUTSIDE_VIETNAM = "Ngoài Việt Nam / Outside Vietnam"

PROVINCES = {
    "Đồng bằng sông Hồng / Red River Delta": [
        "Hà Nội", "Hải Phòng", "Quảng Ninh", "Hải Dương", "Hưng Yên", "Bắc Ninh", "Hà Nam",
        "Nam Định", "Ninh Bình", "Thái Bình", "Vĩnh Phúc"],
    "Đông Bắc và Tây Bắc / Northeast and Northwest": [
        "Bắc Giang", "Phú Thọ", "Thái Nguyên", "Lạng Sơn", "Cao Bằng", "Bắc Kạn", "Tuyên Quang",
        "Hà Giang", "Lào Cai", "Yên Bái", "Lai Châu", "Điện Biên", "Sơn La", "Hòa Bình"],
    "Bắc Trung Bộ và Duyên hải miền Trung / North Central and Central Coast": [
        "Thanh Hóa", "Nghệ An", "Hà Tĩnh", "Quảng Bình", "Quảng Trị", "Thừa Thiên Huế", "Đà Nẵng",
        "Quảng Nam", "Quảng Ngãi", "Bình Định", "Phú Yên", "Khánh Hòa", "Ninh Thuận", "Bình Thuận"],
    "Tây Nguyên / Central Highlands": ["Kon Tum", "Gia Lai", "Đắk Lắk", "Đắk Nông", "Lâm Đồng"],
    "Đông Nam Bộ / Southeast": [
        "Hồ Chí Minh", "Bình Phước", "Tây Ninh", "Bình Dương", "Đồng Nai", "Bà Rịa - Vũng Tàu"],
    "Đồng bằng sông Cửu Long / Mekong Delta": [
        "Long An", "Tiền Giang", "Bến Tre", "Trà Vinh", "Vĩnh Long", "Đồng Tháp", "An Giang",
        "Kiên Giang", "Cần Thơ", "Hậu Giang", "Sóc Trăng", "Bạc Liêu", "Cà Mau"],
}

ALL_PROVINCES = {name for names in PROVINCES.values() for name in names} | {OUTSIDE_VIETNAM}


def as_json():
    """Everything the form needs, in one object."""
    return {
        "genders": GENDERS, "dialects": DIALECTS, "countries": COUNTRIES,
        "provinces": [{"group": group, "names": names} for group, names in PROVINCES.items()],
        "outside_vietnam": OUTSIDE_VIETNAM,
        "consent": {"version": CONSENT_VERSION, **CONSENT_TEXT},
    }
