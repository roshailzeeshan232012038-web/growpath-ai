// All the words used on the landing page live here,
// so they can be changed without touching the components.

export const TAGLINE = "Learn, play and grow every day! 🌱";
export const SUBLINE = "GrowPath AI is your friendly study buddy for Class 5.";

// Sprout's speech bubble: fun facts and encouragement (kid-safe)
export const SPROUT_MESSAGES = [
  "🐙 An octopus has three hearts!",
  "🦩 A group of flamingos is called a \"flamboyance\"!",
  "🍌 Bananas are berries, but strawberries are not!",
  "🦈 Sharks have been around longer than trees!",
  "🐝 Each honeycomb cell is a hexagon, which has 6 sides!",
  "🏛️ Roman numerals have no symbol for zero!",
  "➕ Add up all the numbers from 1 to 10 and you get 55!",
  "🔤 The word \"alphabet\" comes from the first two Greek letters, alpha and beta!",
  "📚 Reading a little every day helps you learn lots of new words!",
  "💪 Mistakes help your brain grow. Keep trying!",
  "🌟 You're doing great! Every quiz makes you stronger.",
  "🙋 Asking questions is how smart people learn!",
  "🌱 Small steps every day make big growth!",
];

// "Try a question!" (answer = the exact text of the correct option)
export const TRY_QUESTIONS = [
  { subject: "Maths", question: "What is 1/4 + 2/4?", options: ["3/4", "3/8", "2/4", "1/2"], answer: "3/4" },
  { subject: "Maths", question: "Which fraction is the same as 0.5?", options: ["1/5", "1/2", "5/1", "1/4"], answer: "1/2" },
  { subject: "Maths", question: "What is 12 × 5?", options: ["50", "55", "60", "65"], answer: "60" },
  { subject: "English", question: "Which word is an adjective?", options: ["run", "happy", "table", "quickly"], answer: "happy" },
  { subject: "English", question: "What is the plural of \"mouse\"?", options: ["mouses", "mice", "mices", "mousees"], answer: "mice" },
  { subject: "English", question: "Which is a proper noun?", options: ["city", "river", "Lahore", "school"], answer: "Lahore" },
];

// "How it works" steps
export const HOW_STEPS = [
  { icon: "📝", title: "Take quizzes", text: "Fun English and Maths quizzes made for Class 5." },
  { icon: "🔍", title: "Find your strengths", text: "Smart feedback shows what you're great at and what to practise." },
  { icon: "🪙", title: "Earn coins", text: "Finish quizzes and improve your score to collect coins and badges." },
  { icon: "👪", title: "Parents track progress", text: "Parents see how you're growing and cheer you on." },
];

// Flip cards: front = icon + title, back = text or a list
export const VISION = {
  icon: "🔭",
  title: "Our Vision",
  text: "Every child discovers their strengths and enjoys learning.",
};

export const MISSION = {
  icon: "🚀",
  title: "Our Mission",
  text: "To help Class 5 students learn with fun quizzes, smart feedback and rewards, and to keep parents connected to their child's progress.",
};

export const FOR_STUDENTS = {
  icon: "🎒",
  title: "For Students",
  points: [
    "Fun quizzes in English and Maths",
    "Smart feedback on what you're great at",
    "Earn coins and badges",
    "More Class 5 subjects coming soon!",
  ],
};

export const FOR_PARENTS = {
  icon: "👪",
  title: "For Parents",
  points: [
    "See your child's progress",
    "Know which topics need help",
    "Celebrate their wins together",
  ],
};
