import { T, type Text } from "@/v2/i18n";

export const GUIDE = {
  title: T("Northern, Central and Southern accents", "Giọng miền Bắc, miền Trung và miền Nam", "北方、中部与南方口音"),
  intro: T(
    "Vietnamese has three main regional accents. Every province sounds a little different, so treat the map as a rough guide.",
    "Tiếng Việt có ba giọng vùng miền chính. Mỗi tỉnh lại có nét riêng, nên hãy xem bản đồ như một gợi ý gần đúng.",
    "越南语有三大地区口音。每个省的口音都略有不同，所以请把地图当作大致参考。",
  ),
  mapLabel: T(
    "Map of Vietnam. The Northern accent is in the north around Hà Nội, the Central accent is in the middle, and the Southern accent is in the south around Sài Gòn.",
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
    "Sài Gòn, the Mekong Delta and the south.",
    "Sài Gòn, đồng bằng sông Cửu Long và miền Nam.",
    "西贡、湄公河三角洲和南部地区。",
  ),
  cityHanoi: T("Hà Nội", "Hà Nội", "河内"),
  cityHue: T("Huế", "Huế", "顺化"),
  cityDaNang: T("Đà Nẵng", "Đà Nẵng", "岘港"),
  citySaPa: T("Sa Pa", "Sa Pa", "沙坝"),
  cityThanhHoa: T("Thanh Hóa", "Thanh Hóa", "清化"),
  cityQuyNhon: T("Quy Nhơn", "Quy Nhơn", "归仁"),
  cityDaLat: T("Đà Lạt", "Đà Lạt", "大叻"),
  cityVungTau: T("Vũng Tàu", "Vũng Tàu", "头顿"),
  cityCaMau: T("Cà Mau", "Cà Mau", "金瓯"),
  cityHaiPhong: T("Hải Phòng", "Hải Phòng", "海防"),
  cityVinh: T("Vinh", "Vinh", "荣市"),
  cityNhaTrang: T("Nha Trang", "Nha Trang", "芽庄"),
  cityCanTho: T("Cần Thơ", "Cần Thơ", "芹苴"),
  cityPhuQuoc: T("Phú Quốc", "Phú Quốc", "富国岛"),
  citySaigon: T("TP. Hồ Chí Minh", "TP. Hồ Chí Minh", "胡志明市"),
  tonesLabel: T("Tones", "Thanh điệu", "声调"),
  northTones: T(
    "Six tones. Hỏi and ngã sound different.",
    "Sáu thanh điệu. Hỏi và ngã khác nhau.",
    "六个声调。hỏi 和 ngã 听起来不同。",
  ),
  centralTones: T(
    "Many areas merge hỏi and ngã like the South, but the pitch shapes differ. It varies by area.",
    "Nhiều nơi gộp hỏi và ngã như miền Nam, nhưng đường nét cao độ khác. Tùy từng vùng.",
    "许多地区像南方一样合并 hỏi 和 ngã，但音高曲线不同。各地不同。",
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
  centralSounds: T(
    "Often keeps sounds apart that Northern merges, such as tr and ch. It varies by area.",
    "Thường phân biệt các âm mà giọng Bắc đọc giống nhau, như tr và ch. Tùy từng vùng.",
    "常能区分北方口音中相同的发音，如 tr 和 ch。各地不同。",
  ),
  southSounds: T(
    "The letter v often sounds like y.",
    "Chữ v thường đọc gần như y.",
    "字母 v 常常听起来像 y。",
  ),
  continuumHeading: T("Is there one exact accent for each region?", "Mỗi vùng có một giọng chính xác không?", "每个地区只有一种固定的口音吗？"),
  continuumPoints: [
    T(
      "No. North, Central and South are a simple way to talk about it, not hard borders. Accents change gradually as you travel, and almost every province, sometimes every town, sounds a little different.",
      "Không. Bắc, Trung, Nam chỉ là cách chia đơn giản, không phải ranh giới cứng. Giọng nói thay đổi dần khi bạn đi từ nơi này sang nơi khác, và hầu như mỗi tỉnh, có khi mỗi thị xã, lại có nét riêng.",
      "没有。北、中、南只是一种简单的说法，不是严格的分界线。口音会随着路程逐渐变化，几乎每个省，有时每个城镇，听起来都略有不同。",
    ),
    T(
      "Places near a boundary, such as Nha Trang, can sound like a mix. Central speech varies the most, and a speaker from Huế can sound quite different from one in Đà Nẵng.",
      "Những nơi gần ranh giới, như Nha Trang, có thể nghe pha trộn. Giọng miền Trung khác nhau nhiều nhất, và người Huế có thể nói khác khá nhiều so với người Đà Nẵng.",
      "靠近分界的地方，比如芽庄，口音可能听起来是混合的。中部口音差异最大，顺化人和岘港人说话可能很不一样。",
    ),
    T(
      "Many people also change how they speak. On TV, at school and with visitors, they often use something closer to the Northern or Southern standard, so you may not hear the local accent every time.",
      "Nhiều người cũng thay đổi cách nói. Trên truyền hình, ở trường và khi nói với khách, họ thường dùng giọng gần với chuẩn miền Bắc hoặc miền Nam, nên không phải lúc nào bạn cũng nghe thấy giọng địa phương.",
      "许多人也会调整自己的说法。在电视上、学校里和面对游客时，他们常常使用更接近北方或南方标准的口音，所以你不一定每次都能听到当地口音。",
    ),
    T(
      "So learn one accent well. People across Vietnam will understand you, and your ear will adjust to the others over time.",
      "Vì vậy, hãy học tốt một giọng. Người ở khắp Việt Nam sẽ hiểu bạn, và tai bạn sẽ dần quen với các giọng khác.",
      "所以请先把一种口音学好。越南各地的人都能听懂你，你的耳朵也会慢慢适应其他口音。",
    ),
  ] as Text[],
  subHeading: T("Each accent has smaller groups", "Mỗi giọng còn chia thành các nhóm nhỏ hơn", "每种口音还可以分成更小的群体"),
  subIntro: T(
    "Three colours is a simple picture. Each accent is more complex, and researchers often group the smaller areas inside it. Central is the most complex. Some researchers split it into three groups, which makes five in all.",
    "Ba màu chỉ là bức tranh đơn giản. Mỗi giọng phức tạp hơn nhiều, và các nhà nghiên cứu thường chia thành những vùng nhỏ hơn. Miền Trung phức tạp nhất. Một số nhà nghiên cứu chia miền Trung thành ba nhóm, tổng cộng là năm nhóm.",
    "三种颜色只是一个简化的图景。每种口音都更复杂，研究者常常把其中较小的地区再分组。中部最为复杂。一些研究者把它分成三组，一共五组。",
  ),
  subToggle: T("Show smaller groups on the map", "Hiện các nhóm nhỏ trên bản đồ", "在地图上显示更小的分组"),
  subMapNote: T(
    "Northern also has the Red River Delta, Northeast and Northwest. They are side by side, not above one another, so they are not drawn here.",
    "Miền Bắc cũng có đồng bằng sông Hồng, Đông Bắc và Tây Bắc. Các vùng này nằm cạnh nhau, không chồng lên nhau theo chiều dọc, nên không vẽ ở đây.",
    "北方还包括红河三角洲、东北和西北。它们是左右并列的，而不是上下排列，所以这里没有画出来。",
  ),
  subNote: T(
    "These groups are a guide, not exact lines. People from neighbouring provinces can still sound different.",
    "Các nhóm này chỉ để tham khảo, không phải ranh giới chính xác. Người ở các tỉnh giáp nhau vẫn có thể nói khác nhau.",
    "这些分组仅供参考，并非精确的界线。相邻省份的人说话仍可能不同。",
  ),
  wordsNote: T(
    "A dash means we are not sure of a common Central word. Central speech varies a lot by area.",
    "Dấu gạch ngang nghĩa là chúng tôi chưa chắc về từ phổ biến của miền Trung. Giọng miền Trung khác nhau nhiều theo từng vùng.",
    "破折号表示我们不确定中部的常用词。中部口音各地差异很大。",
  ),
  wordsLabel: T("Everyday words", "Từ thường ngày", "日常词汇"),
  chooseHeading: T("Which one should I learn?", "Nên học giọng nào?", "我该学哪一种？"),
  choose: T(
    "Going to Hà Nội or the north? Start with Northern. Going to Sài Gòn? Try the Southern chapter. Heading to Huế, Đà Nẵng or Hội An? A Central chapter is coming soon. People from all three regions understand each other, though some everyday words differ.",
    "Đi Hà Nội hay miền Bắc? Hãy bắt đầu với giọng Bắc. Đi Sài Gòn? Hãy thử chương miền Nam. Đi Huế, Đà Nẵng hay Hội An? Chương miền Trung sắp ra mắt. Người ba miền hiểu nhau, dù một số từ thường ngày khác nhau.",
    "要去河内或北方？先学北方口音。要去西贡？试试南方章节。要去顺化、岘港或会安？中部章节即将推出。三个地区的人可以互相听懂，只是一些日常词汇不同。",
  ),
  openNorth: T("Open the Northern chapter", "Mở chương Miền Bắc", "打开北方章节"),
  openSouth: T("Open the Southern chapter", "Mở chương Miền Nam", "打开南方章节"),
};

export type WordPair = { north: string; central: string; south: string; meaning: Text };

/** Central is "—" where we are not sure of a common word: Central speech varies a lot by area. */
export const WORD_PAIRS: WordPair[] = [
  { north: "bát", central: "đọi", south: "chén", meaning: T("bowl", "đồ dùng ăn", "碗") },
  { north: "gì", central: "chi", south: "gì", meaning: T("what", "cái gì", "什么") },
  { north: "đâu", central: "mô", south: "đâu", meaning: T("where", "ở chỗ nào", "哪里") },
  { north: "sao", central: "răng", south: "sao", meaning: T("why, how", "vì sao", "为什么，怎么") },
  { north: "thế", central: "rứa", south: "vậy", meaning: T("like that", "như vậy", "这样") },
  { north: "lợn", central: "—", south: "heo", meaning: T("pig", "con vật", "猪") },
  { north: "tàu hỏa", central: "—", south: "xe lửa", meaning: T("train", "phương tiện", "火车") },
  { north: "bố mẹ", central: "cha mạ", south: "ba má", meaning: T("parents", "cha mẹ", "父母") },
  { north: "ô tô", central: "—", south: "xe hơi", meaning: T("car", "phương tiện", "汽车") },
  { north: "vâng", central: "—", south: "dạ", meaning: T("yes (polite)", "đáp lễ phép", "是的（礼貌）") },
];

export type SubRegion = { name: Text; places: string };
export type SubRegionGroup = { id: "north" | "central" | "south"; name: Text; parts: SubRegion[] };

/** Smaller groups inside each accent. The Central split follows the five-dialect scheme some researchers use. */
export const SUB_REGIONS: SubRegionGroup[] = [
  {
    id: "north",
    name: T("Northern", "Miền Bắc", "北方"),
    parts: [
      { name: T("Red River Delta", "Đồng bằng sông Hồng", "红河三角洲"), places: "Hà Nội, Hải Phòng" },
      { name: T("Northeast and Northwest", "Đông Bắc và Tây Bắc", "东北和西北"), places: "" },
    ],
  },
  {
    id: "central",
    name: T("Central", "Miền Trung", "中部"),
    parts: [
      { name: T("North-Central", "Bắc Trung Bộ", "中北部"), places: "Thanh Hóa, Nghệ An, Hà Tĩnh" },
      { name: T("Mid-Central", "Trung Trung Bộ", "中中部"), places: "Quảng Bình, Quảng Trị, Huế" },
      { name: T("South-Central", "Nam Trung Bộ", "中南部"), places: "Đà Nẵng, Quảng Nam, Quảng Ngãi, Bình Định, Phú Yên, Nha Trang" },
    ],
  },
  {
    id: "south",
    name: T("Southern", "Miền Nam", "南方"),
    parts: [
      { name: T("Southeast", "Đông Nam Bộ", "东南部"), places: "TP. Hồ Chí Minh" },
      { name: T("Mekong Delta", "Đồng bằng sông Cửu Long", "湄公河三角洲"), places: "Cần Thơ, Phú Quốc" },
    ],
  },
];
