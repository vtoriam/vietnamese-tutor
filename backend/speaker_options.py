"""
What the reference-speaker registration form offers, and the consent text the speaker signs.

The back end is the one place these live: it sends them to the form and rejects any answer that
isn't on the list. Provinces are the 63 traditional provinces (before the 2025 mergers), because the
home province tells us about the speaker's dialect background and speakers still name their home
that way.
"""

# Recorded with every signature. Change it whenever the consent text changes.
# "draft-1": wording written by the developers, NOT yet checked by the supervisors or ethics.
CONSENT_VERSION = "draft-1"

CONSENT_TEXT = {
    "vi": [
        "Tôi hiểu rằng dự án nghiên cứu của Đại học Tây Úc (UWA) ghi âm giọng nói của tôi để ứng dụng "
        "học thanh điệu tiếng Việt có một giọng người bản ngữ miền Bắc làm mẫu so sánh cho người học.",
        "Bản ghi âm của tôi sẽ được máy tính phân tích (cao độ và độ dài của từng tiếng) và chỉ nhóm nghiên "
        "cứu được nghe. Bản ghi âm sẽ không được phát cho người học hay công bố.",
        "Bản ghi âm và thông tin trong biểu mẫu này được lưu trên máy tính của nhóm hoặc hệ thống lưu trữ của "
        "UWA, không bao giờ đưa lên kho mã nguồn công khai. Tên của tôi sẽ không xuất hiện trong ứng dụng "
        "hay kết quả nghiên cứu.",
        "Việc tham gia là tự nguyện. Tôi có thể dừng bất cứ lúc nào và yêu cầu nhóm nghiên cứu xóa bản ghi âm "
        "và thông tin của tôi.",
        "Tôi xác nhận rằng tôi từ 18 tuổi trở lên.",
    ],
    "en": [
        "I understand that this University of Western Australia (UWA) research project is recording my voice so "
        "that a Vietnamese tone-learning app has a native Northern Vietnamese example to compare learners with.",
        "My recordings will be analysed by computer (the pitch and length of each syllable) and listened to by "
        "the research team only. They will not be played to learners or published.",
        "My recordings and the details on this form are stored on the team's computer or UWA storage, never in "
        "the public code repository. My name will not appear in the app or in the study results.",
        "Taking part is voluntary. I can stop at any time and ask the research team to delete my recordings "
        "and details.",
        "I confirm that I am 18 or older.",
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
