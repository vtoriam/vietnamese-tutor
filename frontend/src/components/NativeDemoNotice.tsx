/**
 * Bilingual (English / Vietnamese) explanation shown on the start screen when the native-speaker
 * demo set is selected, so a Vietnamese speaker knows what the app does and why it may mark a
 * correct pronunciation as wrong. Recordings are deleted after analysis unless SAVE_DEBUG_AUDIO
 * is switched on in the backend (developer testing only): keep it off for demos.
 */
export function NativeDemoNotice() {
  return (
    <section className="demo-notice" aria-label="About this demo / Giới thiệu phần trình diễn">
      <div lang="en">
        <h2>About this demo</h2>
        <p>This app helps foreigners learning Vietnamese (Northern dialect) practise their tones.</p>
        <p>
          First, you say the six tones of “ma” (ma, má, mà, mả, mã, mạ) so the app can get used to your
          voice. Then you say 5 words and sentences.
        </p>
        <p>
          The app measures the pitch of your voice and compares it with the voice of one native Northern
          speaker. An AI then explains the result in English.
        </p>
        <p>
          Because it compares you with only one speaker, it may sometimes mark your correct pronunciation
          as wrong. That is a limitation of the app, not your mistake, and it is exactly what we want to test.
        </p>
        <p>Your recordings are deleted as soon as they have been analysed.</p>
      </div>
      <div lang="vi">
        <h2>Giới thiệu phần trình diễn</h2>
        <p>Ứng dụng này giúp người nước ngoài học tiếng Việt (giọng miền Bắc) luyện thanh điệu.</p>
        <p>
          Trước tiên, bạn đọc sáu thanh của tiếng “ma” (ma, má, mà, mả, mã, mạ) để ứng dụng làm quen với
          giọng của bạn. Sau đó, bạn đọc 5 từ và câu.
        </p>
        <p>
          Ứng dụng đo độ cao của giọng nói và so sánh với giọng của một người bản ngữ miền Bắc. Sau đó,
          trí tuệ nhân tạo (AI) giải thích kết quả bằng tiếng Anh.
        </p>
        <p>
          Vì ứng dụng chỉ so sánh với giọng của một người, đôi khi nó có thể đánh giá sai dù bạn phát âm
          đúng. Đó là hạn chế của ứng dụng, không phải lỗi của bạn, và cũng chính là điều chúng tôi muốn
          kiểm tra.
        </p>
        <p>Bản ghi âm của bạn sẽ được xóa ngay sau khi phân tích xong.</p>
      </div>
    </section>
  );
}
