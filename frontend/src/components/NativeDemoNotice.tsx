import { useState } from "react";
import { Button } from "@/components/ui/button";

/**
 * Shown once, after Begin, when the native-speaker demo set (demo1) is chosen: explains to a
 * Vietnamese speaker what the app is, what the project is for and why their help matters.
 * Starts in Vietnamese with a toggle to English; the demo itself stays in English.
 * "Recordings are deleted" holds while SAVE_DEBUG_AUDIO is off in the backend (keep it off for demos).
 */
export function NativeDemoNotice({ onContinue }: { onContinue: () => void }) {
  const [lang, setLang] = useState<"vi" | "en">("vi");

  return (
    <main className="stage-one">
      <section className="survey-card demo-notice" lang={lang}>
        <div className="demo-notice-toggle" role="group" aria-label="Ngôn ngữ / Language">
          <button type="button" aria-pressed={lang === "vi"} onClick={() => setLang("vi")}>Tiếng Việt</button>
          <button type="button" aria-pressed={lang === "en"} onClick={() => setLang("en")}>English</button>
        </div>

        {lang === "vi" ? (
          <>
            <h2>Giới thiệu dự án</h2>
            <p>
              Chúng tôi là sinh viên Đại học Tây Úc (UWA). Dự án nghiên cứu của chúng tôi tìm hiểu xem trí
              tuệ nhân tạo (AI) có thể giúp người nước ngoài học tiếng Việt phát âm đúng thanh điệu hay không.
            </p>
            <h3>Ứng dụng này làm gì?</h3>
            <p>
              Ứng dụng dành cho người nước ngoài học tiếng Việt giọng miền Bắc. Người học đọc một từ hoặc một
              câu, ứng dụng nghe và cho biết thanh điệu nào đúng, thanh điệu nào chưa đúng, rồi giải thích
              bằng tiếng Anh cách sửa.
            </p>
            <p>
              Ứng dụng đo độ cao của giọng nói ở từng tiếng (lên, xuống hay giữ ngang) và so sánh với giọng
              của một người bản ngữ miền Bắc. Máy tính tìm lỗi; AI chỉ giải thích kết quả cho dễ hiểu.
            </p>
            <h3>Vì sao chúng tôi cần bạn?</h3>
            <p>
              Bạn là người bản ngữ, nên bạn giúp chúng tôi kiểm tra ứng dụng. Ứng dụng chỉ so sánh với giọng
              của một người, nên đôi khi bạn phát âm đúng mà ứng dụng vẫn báo sai. Đó là lỗi của ứng dụng,
              không phải của bạn, và điều đó giúp chúng tôi biết ứng dụng cần cải thiện ở đâu.
            </p>
            <h3>Bạn sẽ làm gì?</h3>
            <p>
              Trước tiên, bạn đọc sáu thanh của tiếng “ma” (ma, má, mà, mả, mã, mạ) để ứng dụng làm quen với
              giọng của bạn. Sau đó, bạn đọc 5 từ và câu. Giao diện và phần nhận xét của ứng dụng bằng tiếng Anh.
            </p>
            <p>Bản ghi âm của bạn sẽ được xóa ngay sau khi phân tích xong.</p>
          </>
        ) : (
          <>
            <h2>About the project</h2>
            <p>
              We are students from the University of Western Australia (UWA). Our research project looks at
              whether artificial intelligence (AI) can help foreigners learning Vietnamese pronounce tones correctly.
            </p>
            <h3>What does the app do?</h3>
            <p>
              The app is for foreigners learning Northern Vietnamese. A learner says a word or sentence, and the
              app listens, shows which tones were right and which were not, and explains in English how to fix them.
            </p>
            <p>
              The app measures the pitch of the voice on each syllable (rising, falling or level) and compares it
              with the voice of one native Northern speaker. The computer finds the errors; the AI only explains
              the result in plain language.
            </p>
            <h3>Why do we need you?</h3>
            <p>
              As a native speaker, you help us test the app. Because it compares you with only one speaker, it may
              sometimes mark your correct pronunciation as wrong. That is the app's mistake, not yours, and it shows
              us where the app needs to improve.
            </p>
            <h3>What will you do?</h3>
            <p>
              First, you say the six tones of “ma” (ma, má, mà, mả, mã, mạ) so the app can get used to your voice.
              Then you say 5 words and sentences. The app's screens and feedback are in English.
            </p>
            <p>Your recordings are deleted as soon as they have been analysed.</p>
          </>
        )}

        <Button type="button" className="begin-button" onClick={onContinue}>
          {lang === "vi" ? "Tiếp tục" : "Continue"}
        </Button>
      </section>
    </main>
  );
}
