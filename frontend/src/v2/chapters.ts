import hoGuomDay from "@/assets/v2/hoguom-day.jpg";
import hoGuomNight from "@/assets/v2/hoguom-night.jpg";
import saigonAerial from "@/assets/v2/saigon-aerial.jpg";
import saigonSunflowers from "@/assets/v2/saigon-sunflowers.jpg";

export type ChapterId = "north" | "south";

export type V2Lesson = {
  id: string;
  /** Section heading the lesson is listed under. */
  group: string;
  title: string;
  /** Short line shown under the title. */
  description: string;
  /**
   * The on/off switch for this lesson. Stubs ship with false and show "Coming soon".
   * Turn one on by setting enabled to true and giving it an href (for example "?list=practice").
   */
  enabled: boolean;
  href?: string;
};

export type V2Photo = {
  src: string;
  alt: string;
  /** Short caption shown on the photo, for example "Hồ Gươm, TP. Hà Nội". */
  place: string;
  /** CSS object-position for the square menu thumbnail and for the tall intro photo. */
  thumbPosition: string;
  heroPosition: string;
};

export type V2Chapter = {
  id: ChapterId;
  title: string;
  menuTitle: string;
  tag: string;
  tagTone: "main" | "preview";
  menuSummary: string;
  scoringNote: string;
  /** Shown as a notice when this chapter builds on another one. */
  buildsOn?: string;
  introTitle: string;
  introText: string;
  bullets: string[];
  /** City the chapter's accent belongs to, shown on the menu card. */
  city: string;
  /** Photos for the chapter; the first one is the cover. */
  photos: V2Photo[];
  lessons: V2Lesson[];
};

// One stub lesson per category of the v2 phrase list, in recording-wave order. Group names and
// descriptions are placeholders until the lessons exist.
export const V2_CHAPTERS: V2Chapter[] = [
  {
    id: "north",
    title: "Northern",
    menuTitle: "Northern",
    tag: "Main chapter",
    tagTone: "main",
    menuSummary: "Learn everyday Northern Vietnamese, from tones to full conversations.",
    scoringNote: "We check your tones and pronunciation against a native speaker.",
    introTitle: "Everyday Northern Vietnamese",
    introText:
      "Learn the six tones and the sounds that carry Northern speech, one short phrase at a time.",
    bullets: [
      "Listen to a native speaker first",
      "Say it and see your pitch next to theirs",
      "Build up to a real conversation",
    ],
    city: "TP. Hà Nội",
    photos: [
      {
        src: hoGuomNight,
        alt: "Hồ Gươm at night, with the Turtle Tower lit orange and reflected in the dark lake",
        place: "TP. Hà Nội",
        thumbPosition: "50% 45%",
        heroPosition: "50% 40%",
      },
      {
        src: hoGuomDay,
        alt: "The Turtle Tower on a small island in the green lake, framed by tree branches",
        place: "TP. Hà Nội",
        thumbPosition: "55% 50%",
        heroPosition: "50% 55%",
      },
    ],
    lessons: [
      { id: "north-01-essentials", group: "Start here", title: "Essentials", description: "Yes, no, please, thank you, sorry.", enabled: false },
      { id: "north-02-greetings-and-politeness", group: "Start here", title: "Greetings and politeness", description: "Hello, goodbye and being polite.", enabled: false },
      { id: "north-03-pronouns", group: "Start here", title: "Pronouns", description: "I, you, he, she, and the right word for each person.", enabled: false },
      { id: "north-09-ordering-in-a-restaurant", group: "Start here", title: "Ordering in a restaurant", description: "Order from a menu and ask for the bill.", enabled: false },
      { id: "north-12-asking-for-directions", group: "Start here", title: "Asking for directions", description: "Ask where things are and how to get there.", enabled: false },
      { id: "north-18-talking-with-elders-and-relatives", group: "Start here", title: "Talking with elders and relatives", description: "Polite pronouns and respectful phrases.", enabled: false },
      { id: "north-04-numbers-and-money", group: "Everyday life", title: "Numbers and money", description: "Count, say prices and ask how much.", enabled: false },
      { id: "north-05-classifiers", group: "Everyday life", title: "Classifiers", description: "The small words that go before nouns.", enabled: false },
      { id: "north-08-food-and-drink", group: "Everyday life", title: "Food and drink", description: "Name dishes and say what you like.", enabled: false },
      { id: "north-10-shopping-and-bargaining", group: "Everyday life", title: "Shopping and bargaining", description: "Ask prices, bargain and pay.", enabled: false },
      { id: "north-11-vehicles-and-travel", group: "Everyday life", title: "Vehicles and travel", description: "Taxis, buses, trains and tickets.", enabled: false },
      { id: "north-13-hotel-and-accommodation", group: "Everyday life", title: "Hotel and accommodation", description: "Check in, ask for a room and sort out problems.", enabled: false },
      { id: "north-22-health-and-emergencies", group: "Everyday life", title: "Health and emergencies", description: "Say what hurts and ask for help.", enabled: false },
      { id: "north-14-about-myself", group: "Talking with people", title: "About myself", description: "Say who you are, where you are from and what you do.", enabled: false },
      { id: "north-15-family", group: "Talking with people", title: "Family", description: "Talk about parents, siblings and relatives.", enabled: false },
      { id: "north-16-talking-to-friends", group: "Talking with people", title: "Talking to friends", description: "Casual phrases for friends your age.", enabled: false },
      { id: "north-17-hobbies", group: "Talking with people", title: "Hobbies", description: "Say what you do for fun.", enabled: false },
      { id: "north-19-reacting-and-keeping-a-conversation-going", group: "Talking with people", title: "Reacting and keeping a conversation going", description: "Short replies that keep a chat alive.", enabled: false },
      { id: "north-20-questions", group: "Talking with people", title: "Questions", description: "Who, what, where, when, why and how.", enabled: false },
      { id: "north-21-phone-and-messaging", group: "Talking with people", title: "Phone and messaging", description: "Calls, texts and voice messages.", enabled: false },
      { id: "north-06-colours", group: "Finishing touches", title: "Colours", description: "Name and describe colours.", enabled: false },
      { id: "north-07-time-days-and-weather", group: "Finishing touches", title: "Time, days and weather", description: "Tell the time, say the day and talk about the weather.", enabled: false },
      { id: "north-23-tone-practice", group: "Finishing touches", title: "Tone practice", description: "Drill the six tones on their own.", enabled: false },
    ],
  },
  {
    id: "south",
    title: "Southern to Northern",
    menuTitle: "Southern to Northern",
    tag: "Early preview",
    tagTone: "preview",
    menuSummary: "For learners with a Southern ear. Hear the Southern word, then the Northern one.",
    scoringNote:
      "A short chapter, still being built. We check your Northern pronunciation only. Southern words are for listening.",
    buildsOn: "Builds on the Northern chapter. If you are new to Vietnamese, start with Northern first.",
    introTitle: "Start from your Southern ear",
    introText:
      "Learn the Northern way to say everyday words, using what you already know as the starting point.",
    bullets: [
      "Hear the Northern sound next to the Southern one",
      "Practise the tones that differ most",
      "Try short phrases you can use with family",
    ],
    city: "TP. Hồ Chí Minh",
    photos: [
      {
        src: saigonAerial,
        alt: "Aerial view of Saigon from a tall building, with a fountain, a plaza and the old city hall",
        place: "TP. Hồ Chí Minh",
        thumbPosition: "50% 55%",
        heroPosition: "50% 50%",
      },
      {
        src: saigonSunflowers,
        alt: "Sunflowers beside the Saigon River with city towers behind",
        place: "TP. Hồ Chí Minh",
        thumbPosition: "27% 50%",
        heroPosition: "27% 50%",
      },
    ],
    lessons: [
      { id: "south-24-southern-vietnam", group: "Southern to Northern", title: "Southern Vietnam", description: "Southern words next to the Northern ones.", enabled: false },
    ],
  },
];

export function findChapter(id: string | null): V2Chapter | undefined {
  return V2_CHAPTERS.find((chapter) => chapter.id === id);
}
