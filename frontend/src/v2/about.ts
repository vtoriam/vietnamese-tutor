import { T, type Text } from "@/v2/i18n";

/**
 * DEVELOPER NOTE: all of the text below was generated as a placeholder.
 * Replace it with properly written, approved text before release.
 * Do not name the reference speaker anywhere in this file: the repo is public.
 */

export const ABOUT = {
  title: T("About this app", "Giới thiệu ứng dụng", "关于本应用"),
  devNote: "Developer note: the text on this page was generated and is only a placeholder. Properly written text needs to be added, and approved, before release.",
  sections: [
    {
      heading: T("What it does", "Ứng dụng làm gì", "它能做什么"),
      body: T(
        "This app helps you practise the tones and sounds of Northern Vietnamese. You listen to a native speaker, say the phrase yourself, and see how your pitch compares.",
        "Ứng dụng này giúp bạn luyện thanh điệu và âm của tiếng Việt giọng miền Bắc. Bạn nghe người bản ngữ, tự nói câu đó, rồi xem cao độ của mình so với họ như thế nào.",
        "本应用帮助你练习北方越南语的声调和发音。你先听母语者朗读，再自己说一遍，然后看看你的音高与对方相比如何。",
      ),
    },
    {
      heading: T("Who it is for", "Dành cho ai", "适合谁"),
      body: T(
        "People learning Vietnamese who want feedback on their pronunciation. Northern is the main chapter. Southern is an early preview, and Central is planned.",
        "Dành cho người học tiếng Việt muốn nhận phản hồi về cách phát âm. Chương miền Bắc là chương chính. Chương miền Nam đang xem trước sớm, và chương miền Trung đang được dự kiến.",
        "适合想要获得发音反馈的越南语学习者。北方章节是主章节，南方章节处于早期预览阶段，中部章节仍在计划中。",
      ),
    },
    {
      heading: T("A research project", "Một dự án nghiên cứu", "一个研究项目"),
      body: T(
        "This app is part of a university research project about helping people learn Vietnamese tones. Details about the team and supervisors will be added here.",
        "Ứng dụng này là một phần của dự án nghiên cứu đại học về việc giúp mọi người học thanh điệu tiếng Việt. Thông tin về nhóm thực hiện và người hướng dẫn sẽ được bổ sung ở đây.",
        "本应用是一个大学研究项目的一部分，旨在帮助人们学习越南语声调。团队和导师的详细信息将在此补充。",
      ),
    },
    {
      heading: T("Your recordings", "Bản ghi âm của bạn", "你的录音"),
      body: T(
        "Information about how recordings are used, stored and deleted will be added here before release.",
        "Thông tin về cách sử dụng, lưu trữ và xóa các bản ghi âm sẽ được bổ sung ở đây trước khi phát hành.",
        "有关录音如何使用、保存和删除的信息，将在发布前补充在此。",
      ),
    },
    {
      heading: T("The voice you hear", "Giọng bạn nghe", "你听到的声音"),
      body: T(
        "The reference voice is a native speaker of Northern Vietnamese.",
        "Giọng mẫu là của một người bản ngữ nói tiếng Việt giọng miền Bắc.",
        "示范声音来自一位北方越南语母语者。",
      ),
    },
    {
      heading: T("Contact", "Liên hệ", "联系方式"),
      body: T(
        "A contact address will be added here.",
        "Địa chỉ liên hệ sẽ được bổ sung ở đây.",
        "联系方式将在此补充。",
      ),
    },
  ] as { heading: Text; body: Text }[],
};
