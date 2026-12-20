import { T, type Text } from "@/v2/i18n";

export const GUIDE = {
  title: T("Northern and Southern accents", "Giọng miền Bắc và miền Nam", "北方口音与南方口音"),
  intro: T(
    "Vietnamese has three main regional accents. Every province sounds a little different, so treat the map as a rough guide.",
    "Tiếng Việt có ba giọng vùng miền chính. Mỗi tỉnh lại có nét riêng, nên hãy xem bản đồ như một gợi ý gần đúng.",
    "越南语有三大地区口音。每个省的口音都略有不同，所以请把地图当作大致参考。",
  ),
  mapLabel: T(
    "Map of Vietnam. The Northern accent is in the north around Hà Nội, the Central accent is in the middle, and the Southern accent is in the south around Saigon.",
    "Bản đồ Việt Nam. Giọng miền Bắc ở phía bắc quanh Hà Nội, giọng miền Trung ở giữa, giọng miền Nam ở phía nam quanh Sài Gòn.",
    "越南地图。北方口音在河内一带的北部，中部口音在中间，南方口音在西贡一带的南部。",
  ),
  mapNote: T(
    "Borders are approximate. Accents change gradually from place to place.",
    "Ranh giới chỉ mang tính gần đúng. Giọng nói thay đổi dần từ nơi này sang nơi khác.",
    "边界仅为大致范围。口音会随地区逐渐变化。",
  ),
  compareHeading: T("How they differ", "Khác nhau ở đâu", "有什么不同"),
  northern: T("Northern", "Miền Bắc", "北方"),
  central: T("Central", "Miền Trung", "中部"),
  southern: T("Southern", "Miền Nam", "南方"),
  northWhere: T(
    "Hà Nội, Hải Phòng and the Red River Delta.",
    "Hà Nội, Hải Phòng và đồng bằng sông Hồng.",
    "河内、海防和红河三角洲。",
  ),
  centralWhere: T(
    "Huế, Đà Nẵng, Hội An and the coast in between. Coming soon to this app.",
    "Huế, Đà Nẵng, Hội An và dải ven biển ở giữa. Sắp có trong ứng dụng này.",
    "顺化、岘港、会安及沿海一带。本应用即将推出。",
  ),
  southWhere: T(
    "Saigon, the Mekong Delta and the south.",
    "Sài Gòn, đồng bằng sông Cửu Long và miền Nam.",
    "西贡、湄公河三角洲和南部地区。",
  ),
  cityHanoi: T("Hà Nội", "Hà Nội", "河内"),
  cityHue: T("Huế", "Huế", "顺化"),
  cityDaNang: T("Đà Nẵng", "Đà Nẵng", "岘港"),
  citySaigon: T("TP. Hồ Chí Minh", "TP. Hồ Chí Minh", "胡志明市"),
  tonesLabel: T("Tones", "Thanh điệu", "声调"),
  northTones: T(
    "Six tones. Hỏi and ngã sound different.",
    "Sáu thanh điệu. Hỏi và ngã khác nhau.",
    "六个声调。hỏi 和 ngã 听起来不同。",
  ),
  southTones: T(
    "Five tones. Hỏi and ngã sound the same.",
    "Năm thanh điệu. Hỏi và ngã nghe giống nhau.",
    "五个声调。hỏi 和 ngã 听起来相同。",
  ),
  soundsLabel: T("Sounds", "Âm", "发音"),
  northSounds: T(
    "The letter v sounds like the English v.",
    "Chữ v đọc như âm v.",
    "字母 v 发音像英语的 v。",
  ),
  southSounds: T(
    "The letter v often sounds like y.",
    "Chữ v thường đọc gần như y.",
    "字母 v 常常听起来像 y。",
  ),
  wordsLabel: T("Everyday words", "Từ thường ngày", "日常词汇"),
  chooseHeading: T("Which one should I learn?", "Nên học giọng nào?", "我该学哪一种？"),
  choose: T(
    "Going to Hà Nội or the north? Start with Northern. Going to Saigon? Try the Southern chapter. People from both places understand each other, though some everyday words differ.",
    "Đi Hà Nội hay miền Bắc? Hãy bắt đầu với giọng Bắc. Đi Sài Gòn? Hãy thử chương miền Nam. Người hai miền hiểu nhau, dù một số từ thường ngày khác nhau.",
    "要去河内或北方？先学北方口音。要去西贡？试试南方章节。两地的人可以互相听懂，只是一些日常词汇不同。",
  ),
  openNorth: T("Open the Northern chapter", "Mở chương Miền Bắc", "打开北方章节"),
  openSouth: T("Open the Southern chapter", "Mở chương Miền Nam", "打开南方章节"),
};

export type WordPair = { north: string; south: string; meaning: Text };

export const WORD_PAIRS: WordPair[] = [
  { north: "lợn", south: "heo", meaning: T("pig", "con vật", "猪") },
  { north: "tàu hỏa", south: "xe lửa", meaning: T("train", "phương tiện", "火车") },
  { north: "bát", south: "chén", meaning: T("bowl", "đồ dùng ăn", "碗") },
  { north: "bố mẹ", south: "ba má", meaning: T("parents", "cha mẹ", "父母") },
  { north: "ô tô", south: "xe hơi", meaning: T("car", "phương tiện", "汽车") },
  { north: "vâng", south: "dạ", meaning: T("yes (polite)", "đáp lễ phép", "是的（礼貌）") },
];
