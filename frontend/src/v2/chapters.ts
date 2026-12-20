import hoGuomDay from "@/assets/v2/hoguom-day.jpg";
import hueLanterns from "@/assets/v2/hue-lanterns.jpg";
import hoGuomNight from "@/assets/v2/hoguom-night.jpg";
import saigonAerial from "@/assets/v2/saigon-aerial.jpg";
import saigonSunflowers from "@/assets/v2/saigon-sunflowers.jpg";
import { T, type Text } from "@/v2/i18n";

export type ChapterId = "north" | "central" | "south";

export type V2Lesson = {
  id: string;
  /** Section heading the lesson is listed under. */
  group: Text;
  title: Text;
  /** Short line shown under the title. */
  description: Text;
  /**
   * The on/off switch for this lesson. Stubs ship with false and show "Coming soon".
   * Turn one on by setting enabled to true and giving it an href (for example "?list=practice").
   */
  enabled: boolean;
  href?: string;
};

export type V2Photo = {
  src: string;
  alt: Text;
  /** Short caption shown on the photo: the city. */
  place: Text;
  /** CSS object-position for the square menu thumbnail and for the tall intro photo. */
  thumbPosition: string;
  heroPosition: string;
};

export type V2Chapter = {
  id: ChapterId;
  menuTitle: Text;
  tag: Text;
  tagTone: "main" | "preview" | "soon";
  /** Shown on the menu but not openable yet: no intro page, no lessons. */
  comingSoon?: boolean;
  menuSummary: Text;
  /** Places where this accent is heard, shown on the menu card. */
  heardIn: Text;
  scoringNote: Text;
  /** Shown as a notice when this chapter builds on another one. */
  buildsOn?: Text;
  introTitle: Text;
  introText: Text;
  bullets: Text[];
  /** City the chapter's accent belongs to, shown on the menu card. */
  city: Text;
  /** Photos for the chapter; the first one is the cover. */
  photos: V2Photo[];
  lessons: V2Lesson[];
};

const HANOI = T("TP. Hà Nội", "TP. Hà Nội", "河内市");
const HCMC = T("TP. Hồ Chí Minh", "TP. Hồ Chí Minh", "胡志明市");

const START_HERE = T("Start here", "Bắt đầu từ đây", "从这里开始");
const EVERYDAY = T("Everyday life", "Cuộc sống hằng ngày", "日常生活");
const PEOPLE = T("Talking with people", "Trò chuyện với mọi người", "与人交谈");
const FINISHING = T("Finishing touches", "Hoàn thiện", "收尾");
const HUE = T("Huế", "Huế", "顺化");

const SOUTH_GROUP = T("Sài Gòn and the South", "Sài Gòn và miền Nam", "西贡与南方");

// One stub lesson per category of the v2 phrase list, in recording-wave order. Group names and
// descriptions are placeholders until the lessons exist.
const stub = (id: string, group: Text, title: Text, description: Text): V2Lesson => ({
  id,
  group,
  title,
  description,
  enabled: false,
});

export const V2_CHAPTERS: V2Chapter[] = [
  {
    id: "north",
    menuTitle: T("Northern", "Miền Bắc", "北方"),
    tag: T("Main chapter", "Chương chính", "主章节"),
    tagTone: "main",
    menuSummary: T(
      "Learn everyday Northern Vietnamese, from tones to full conversations.",
      "Học tiếng Việt giọng miền Bắc hằng ngày, từ thanh điệu đến hội thoại hoàn chỉnh.",
      "学习日常北方越南语，从声调到完整对话。",
    ),
    heardIn: T("Hà Nội, Hải Phòng and the Red River Delta", "Hà Nội, Hải Phòng và đồng bằng sông Hồng", "河内、海防和红河三角洲"),
    scoringNote: T(
      "We check your tones and pronunciation against a native speaker.",
      "Chúng tôi so sánh thanh điệu và cách phát âm của bạn với người bản ngữ.",
      "我们会把你的声调和发音与母语者进行对比。",
    ),
    introTitle: T("Everyday Northern Vietnamese", "Tiếng Việt miền Bắc hằng ngày", "日常北方越南语"),
    introText: T(
      "Learn the six tones and the sounds that carry Northern speech, one short phrase at a time.",
      "Học sáu thanh điệu và các âm làm nên giọng miền Bắc, từng câu ngắn một.",
      "学习六个声调和北方口音的特色发音，一次一个短句。",
    ),
    bullets: [
      T("Listen to a native speaker first", "Nghe người bản ngữ trước", "先听母语者朗读"),
      T(
        "Say it and see your pitch next to theirs",
        "Tự nói và xem đường cao độ của bạn bên cạnh của họ",
        "自己说一遍，并对照你和母语者的音高",
      ),
      T("Build up to a real conversation", "Từng bước tiến tới một cuộc hội thoại thật", "循序渐进，走向真实对话"),
    ],
    city: HANOI,
    photos: [
      {
        src: hoGuomNight,
        alt: T(
          "Hồ Gươm at night, with the Turtle Tower lit orange and reflected in the dark lake",
          "Hồ Gươm về đêm, Tháp Rùa sáng màu cam và phản chiếu trên mặt hồ tối",
          "夜晚的还剑湖，龟塔亮着橙色灯光，倒映在漆黑的湖面上",
        ),
        place: HANOI,
        thumbPosition: "50% 45%",
        heroPosition: "50% 40%",
      },
      {
        src: hoGuomDay,
        alt: T(
          "The Turtle Tower on a small island in the green lake, framed by tree branches",
          "Tháp Rùa trên đảo nhỏ giữa hồ xanh, được khung bởi những cành cây",
          "绿色湖面小岛上的龟塔，周围有树枝环绕",
        ),
        place: HANOI,
        thumbPosition: "55% 50%",
        heroPosition: "50% 55%",
      },
    ],
    lessons: [
      stub("north-01-essentials", START_HERE, T("Essentials", "Những câu thiết yếu", "基本用语"),
        T("Yes, no, please, thank you, sorry.", "Vâng, không, làm ơn, cảm ơn, xin lỗi.", "是、不是、请、谢谢、对不起。")),
      stub("north-02-greetings-and-politeness", START_HERE, T("Greetings and politeness", "Chào hỏi và phép lịch sự", "问候与礼貌"),
        T("Hello, goodbye and being polite.", "Xin chào, tạm biệt và cách nói lịch sự.", "你好、再见和礼貌用语。")),
      stub("north-03-pronouns", START_HERE, T("Pronouns", "Đại từ nhân xưng", "人称代词"),
        T("I, you, he, she, and the right word for each person.", "Tôi, bạn, anh ấy, cô ấy và cách xưng hô đúng với từng người.", "我、你、他、她，以及对不同的人使用合适的称呼。")),
      stub("north-09-ordering-in-a-restaurant", START_HERE, T("Ordering in a restaurant", "Gọi món ở nhà hàng", "在餐厅点餐"),
        T("Order from a menu and ask for the bill.", "Gọi món theo thực đơn và xin tính tiền.", "照着菜单点菜并要求结账。")),
      stub("north-12-asking-for-directions", START_HERE, T("Asking for directions", "Hỏi đường", "问路"),
        T("Ask where things are and how to get there.", "Hỏi một nơi ở đâu và đi đến đó thế nào.", "询问地点在哪里以及怎么走。")),
      stub("north-18-talking-with-elders-and-relatives", START_HERE, T("Talking with elders and relatives", "Nói chuyện với người lớn tuổi và họ hàng", "与长辈和亲戚交谈"),
        T("Polite pronouns and respectful phrases.", "Đại từ lịch sự và những câu nói kính trọng.", "礼貌的称呼和尊敬的表达。")),
      stub("north-04-numbers-and-money", EVERYDAY, T("Numbers and money", "Số đếm và tiền bạc", "数字与金钱"),
        T("Count, say prices and ask how much.", "Đếm số, nói giá và hỏi giá bao nhiêu.", "数数、说价格、询问多少钱。")),
      stub("north-05-classifiers", EVERYDAY, T("Classifiers", "Loại từ", "量词"),
        T("The small words that go before nouns.", "Những từ nhỏ đứng trước danh từ.", "放在名词前的小词。")),
      stub("north-08-food-and-drink", EVERYDAY, T("Food and drink", "Đồ ăn và thức uống", "饮食"),
        T("Name dishes and say what you like.", "Gọi tên món ăn và nói bạn thích gì.", "说出菜名，表达你喜欢什么。")),
      stub("north-10-shopping-and-bargaining", EVERYDAY, T("Shopping and bargaining", "Mua sắm và trả giá", "购物与砍价"),
        T("Ask prices, bargain and pay.", "Hỏi giá, trả giá và thanh toán.", "询问价格、讲价和付款。")),
      stub("north-11-vehicles-and-travel", EVERYDAY, T("Vehicles and travel", "Phương tiện và đi lại", "交通与出行"),
        T("Taxis, buses, trains and tickets.", "Taxi, xe buýt, tàu hỏa và vé.", "出租车、公交、火车和车票。")),
      stub("north-13-hotel-and-accommodation", EVERYDAY, T("Hotel and accommodation", "Khách sạn và chỗ ở", "酒店与住宿"),
        T("Check in, ask for a room and sort out problems.", "Nhận phòng, hỏi phòng và giải quyết sự cố.", "办理入住、询问房间并解决问题。")),
      stub("north-22-health-and-emergencies", EVERYDAY, T("Health and emergencies", "Sức khỏe và trường hợp khẩn cấp", "健康与紧急情况"),
        T("Say what hurts and ask for help.", "Nói bạn đau ở đâu và nhờ giúp đỡ.", "说明哪里不舒服并寻求帮助。")),
      stub("north-14-about-myself", PEOPLE, T("About myself", "Giới thiệu bản thân", "介绍自己"),
        T("Say who you are, where you are from and what you do.", "Nói bạn là ai, đến từ đâu và làm nghề gì.", "说出你是谁、来自哪里、做什么工作。")),
      stub("north-15-family", PEOPLE, T("Family", "Gia đình", "家庭"),
        T("Talk about parents, siblings and relatives.", "Nói về bố mẹ, anh chị em và họ hàng.", "谈论父母、兄弟姐妹和亲戚。")),
      stub("north-16-talking-to-friends", PEOPLE, T("Talking to friends", "Nói chuyện với bạn bè", "和朋友聊天"),
        T("Casual phrases for friends your age.", "Những câu thân mật dùng với bạn bè cùng tuổi.", "适合同龄朋友之间的随意用语。")),
      stub("north-17-hobbies", PEOPLE, T("Hobbies", "Sở thích", "兴趣爱好"),
        T("Say what you do for fun.", "Nói bạn thích làm gì khi rảnh.", "说说你平时玩什么。")),
      stub("north-19-reacting-and-keeping-a-conversation-going", PEOPLE, T("Reacting and keeping a conversation going", "Phản hồi và duy trì cuộc trò chuyện", "回应与保持对话"),
        T("Short replies that keep a chat alive.", "Những câu đáp ngắn giúp cuộc trò chuyện tiếp tục.", "让聊天继续下去的简短回应。")),
      stub("north-20-questions", PEOPLE, T("Questions", "Câu hỏi", "提问"),
        T("Who, what, where, when, why and how.", "Ai, gì, ở đâu, khi nào, tại sao và như thế nào.", "谁、什么、哪里、什么时候、为什么和怎么样。")),
      stub("north-21-phone-and-messaging", PEOPLE, T("Phone and messaging", "Điện thoại và tin nhắn", "电话与消息"),
        T("Calls, texts and voice messages.", "Cuộc gọi, tin nhắn và tin nhắn thoại.", "通话、短信和语音消息。")),
      stub("north-06-colours", FINISHING, T("Colours", "Màu sắc", "颜色"),
        T("Name and describe colours.", "Gọi tên và miêu tả màu sắc.", "说出并描述颜色。")),
      stub("north-07-time-days-and-weather", FINISHING, T("Time, days and weather", "Thời gian, ngày và thời tiết", "时间、日期与天气"),
        T("Tell the time, say the day and talk about the weather.", "Xem giờ, nói ngày và nói về thời tiết.", "说时间、日期并谈论天气。")),
      stub("north-23-tone-practice", FINISHING, T("Tone practice", "Luyện thanh điệu", "声调练习"),
        T("Drill the six tones on their own.", "Luyện riêng từng thanh trong sáu thanh điệu.", "单独练习六个声调。")),
    ],
  },
  {
    id: "south",
    menuTitle: T("Southern: travelling to Sài Gòn", "Miền Nam: du lịch Sài Gòn", "南方：前往西贡旅行"),
    tag: T("Early preview", "Bản xem trước", "抢先预览"),
    tagTone: "preview",
    menuSummary: T(
      "Heading to Sài Gòn? Learn the Southern words and phrases you will hear while you are there.",
      "Sắp đến Sài Gòn? Học những từ và câu giọng miền Nam mà bạn sẽ nghe thấy ở đó.",
      "要去西贡？学习你在那里会听到的南方词汇和短句。",
    ),
    heardIn: T("Sài Gòn and the Mekong Delta", "Sài Gòn và đồng bằng sông Cửu Long", "西贡和湄公河三角洲"),
    scoringNote: T(
      "A short chapter, still being built. We check your Northern pronunciation only. Southern words are for listening.",
      "Chương ngắn, vẫn đang được xây dựng. Chúng tôi chỉ chấm phát âm giọng Bắc của bạn. Từ giọng Nam chỉ để nghe.",
      "这是一个较短的章节，仍在制作中。我们只检查你的北方发音，南方词汇仅用于听。",
    ),
    buildsOn: T(
      "Builds on the Northern chapter, which covers the tones. If you are new to Vietnamese, start there first.",
      "Chương này tiếp nối chương Miền Bắc, nơi dạy các thanh điệu. Nếu bạn mới học tiếng Việt, hãy bắt đầu ở đó.",
      "本章建立在北方章节之上，北方章节讲解声调。如果你刚开始学越南语，请先从那里开始。",
    ),
    introTitle: T("Getting ready for Sài Gòn", "Chuẩn bị cho chuyến đi Sài Gòn", "为西贡之行做准备"),
    introText: T(
      "Learn the Southern words and phrases you will hear in Sài Gòn, with the Northern word beside each one so you can connect them.",
      "Học các từ và câu giọng miền Nam bạn sẽ nghe ở Sài Gòn, kèm từ giọng miền Bắc bên cạnh để bạn dễ liên hệ.",
      "学习你在西贡会听到的南方词汇和短句，每个词旁边都有北方说法，方便你对照。",
    ),
    bullets: [
      T(
        "Hear the Southern words you will meet in Sài Gòn",
        "Nghe những từ giọng Nam bạn sẽ gặp ở Sài Gòn",
        "听听你在西贡会遇到的南方词汇",
      ),
      T("See where Southern and Northern differ", "Xem giọng Nam và giọng Bắc khác nhau ở đâu", "看看南北说法有哪些不同"),
      T("Pick up everyday phrases for your trip", "Học những câu thường ngày cho chuyến đi", "学会旅行中的日常短句"),
    ],
    city: HCMC,
    photos: [
      {
        src: saigonAerial,
        alt: T(
          "Aerial view of Sài Gòn from a tall building, with a fountain, a plaza and the old city hall",
          "Toàn cảnh Sài Gòn nhìn từ trên cao, có đài phun nước, quảng trường và tòa thị chính cũ",
          "从高楼俯瞰西贡，可见喷泉、广场和旧市政厅",
        ),
        place: HCMC,
        thumbPosition: "50% 55%",
        heroPosition: "50% 50%",
      },
      {
        src: saigonSunflowers,
        alt: T(
          "Sunflowers beside the Sài Gòn River with city towers behind",
          "Hoa hướng dương bên sông Sài Gòn, phía sau là các tòa nhà cao tầng",
          "西贡河畔的向日葵，背后是城市高楼",
        ),
        place: HCMC,
        thumbPosition: "27% 50%",
        heroPosition: "27% 50%",
      },
    ],
    lessons: [
      stub("south-24-southern-vietnam", SOUTH_GROUP, T("Southern Vietnam", "Miền Nam Việt Nam", "越南南方"),
        T("The Southern words you will hear in Sài Gòn, next to the Northern ones.", "Những từ giọng Nam bạn sẽ nghe ở Sài Gòn, cạnh từ giọng Bắc.", "你在西贡会听到的南方词汇，旁边附北方说法。")),
    ],
  },
  {
    id: "central",
    menuTitle: T("Central", "Miền Trung", "中部"),
    tag: T("Coming soon", "Sắp ra mắt", "即将推出"),
    tagTone: "soon",
    comingSoon: true,
    menuSummary: T(
      "The accents of Huế and the central coast. Not available yet.",
      "Giọng Huế và dải ven biển miền Trung. Chưa có.",
      "顺化和中部沿海的口音。暂未开放。",
    ),
    heardIn: T("Huế, Đà Nẵng, Hội An and the coast in between", "Huế, Đà Nẵng, Hội An và dải ven biển ở giữa", "顺化、岘港、会安及沿海一带"),
    scoringNote: T(
      "We are still planning this chapter.",
      "Chúng tôi vẫn đang lên kế hoạch cho chương này.",
      "我们仍在规划这个章节。",
    ),
    introTitle: T("Central Vietnam", "Miền Trung Việt Nam", "越南中部"),
    introText: T("Coming soon.", "Sắp ra mắt.", "即将推出。"),
    bullets: [],
    city: HUE,
    photos: [
      {
        src: hueLanterns,
        alt: T(
          "Rows of red, yellow and blue paper lanterns hanging over a courtyard in Huế",
          "Những hàng đèn lồng giấy đỏ, vàng và xanh treo trên sân ở Huế",
          "顺化庭院上方悬挂的成排红、黄、蓝纸灯笼",
        ),
        place: HUE,
        thumbPosition: "50% 40%",
        heroPosition: "50% 40%",
      },
    ],
    lessons: [],
  },
];

export function findChapter(id: string | null): V2Chapter | undefined {
  return V2_CHAPTERS.find((chapter) => chapter.id === id && !chapter.comingSoon);
}
