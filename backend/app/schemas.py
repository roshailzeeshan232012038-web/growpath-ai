from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class UserOut(BaseModel):
    id: int
    full_name: str
    username: str
    role: str

    model_config = {"from_attributes": True}


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Learning content ----------

class TopicSummary(BaseModel):
    id: int
    title: str
    order_number: int

    model_config = {"from_attributes": True}


class SubjectOut(BaseModel):
    id: int
    name: str
    topics: list[TopicSummary]

    model_config = {"from_attributes": True}


class TopicDetail(BaseModel):
    id: int
    title: str
    lesson_content: str
    subject_id: int
    subject_name: str


# ---------- Quiz ----------

class OptionOut(BaseModel):
    id: int
    text: str

    model_config = {"from_attributes": True}


class QuestionOut(BaseModel):
    id: int
    text: str
    options: list[OptionOut]

    model_config = {"from_attributes": True}


class QuizOut(BaseModel):
    topic_id: int
    topic_title: str
    questions: list[QuestionOut]


class AnswerIn(BaseModel):
    question_id: int
    option_id: int


class QuizSubmission(BaseModel):
    answers: list[AnswerIn]


class QuestionResult(BaseModel):
    question_id: int
    question_text: str
    selected_option_id: int
    correct_option_id: int
    is_correct: bool
    explanation: str


class Recommendation(BaseModel):
    type: str  # "revise", "practise", "next_topic", "start", "all_done"
    message: str
    topic_id: int | None = None
    topic_title: str | None = None


class BadgeOut(BaseModel):
    code: str
    name: str
    emoji: str
    description: str
    earned: bool
    earned_at: str | None = None  # Pakistan time


class CoinReason(BaseModel):
    amount: int
    label: str  # e.g. "First completion"


class TopicPerformance(BaseModel):
    """One topic in the Smart feedback 'strong' or 'needs practice' lists."""
    topic_id: int
    topic_title: str
    subject_name: str
    best_percentage: int


class QuizResult(BaseModel):
    attempt_id: int
    score: int
    total: int
    percentage: int
    results: list[QuestionResult]
    recommendation: Recommendation
    # Smart feedback: built from ALL of the student's quiz history, not just this quiz
    strong_topics: list[TopicPerformance]
    weak_topics: list[TopicPerformance]
    practice: list[Recommendation]
    # Coins for this attempt
    coins_earned: int
    coin_reasons: list[CoinReason]
    new_balance: int
    coin_message: str | None = None  # e.g. the daily-cap message
    # Badges and streak
    new_badges: list[BadgeOut]
    streak: int



# ---------- Progress ----------

class TopicProgress(BaseModel):
    topic_id: int
    topic_title: str
    subject_name: str
    attempts: int
    best_percentage: int | None
    last_percentage: int | None
    status: str  # "not_started", "needs_revision", "practising", "mastered"


class AttemptSummary(BaseModel):
    topic_title: str
    subject_name: str
    score: int
    total: int
    percentage: int
    created_at: str


class StudentProgress(BaseModel):
    student_id: int
    student_name: str
    average_percentage: int | None
    topics_mastered: int
    topics_total: int
    topics: list[TopicProgress]
    recent_attempts: list[AttemptSummary]
    recommendations: list[Recommendation]
    coin_balance: int
    streak: int
    earned_badges: list[BadgeOut]


# ---------- AI tutor ----------

class TutorQuestion(BaseModel):
    question: str
    topic_id: int | None = None


class TutorAnswer(BaseModel):
    answer: str
    used_fallback: bool


# ---------- Coins ----------

class CoinEvent(BaseModel):
    amount: int
    reason: str
    created_at: str  # already formatted in Pakistan time


class CoinSummary(BaseModel):
    balance: int
    earned_today: int
    daily_cap: int
    history: list[CoinEvent]  # newest first, at most 10


# ---------- Badges ----------

class BadgeSummary(BaseModel):
    streak: int
    badges: list[BadgeOut]  # all badges, earned and locked


# ---------- Rewards ----------

class RewardOut(BaseModel):
    id: int
    title: str
    emoji: str
    coin_cost: int
    can_afford: bool | None = None  # only filled in for students


class RedemptionOut(BaseModel):
    id: int
    student_name: str
    reward_title: str
    reward_emoji: str
    coin_cost: int
    status: str  # "pending", "approved" or "rejected"
    created_at: str
    decided_at: str | None = None


class ParentRewardsOut(BaseModel):
    rewards: list[RewardOut]
    requests: list[RedemptionOut]
    emoji_choices: list[str]


class StudentRewardsOut(BaseModel):
    balance: int
    waiting: int     # coins tied up in requests waiting for the parent
    available: int   # balance - waiting
    rewards: list[RewardOut]
    requests: list[RedemptionOut]
