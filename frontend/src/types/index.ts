export type AnswerOption = {
  id?: number;
  content: string;
  is_correct: boolean;
  explanation?: string | null;
};

export type UserRole = "teacher" | "admin";

export type Question = {
  id: string;
  content: string;
  subject?: string;
  subject_id: string;
  topic?: string;
  topic_id: string;
  grade_id: number | string;
  grade_level?: number; // legacy alias for grade_id
  bloom_level: string; // remember, understand, apply, analyze, evaluate, create
  difficulty?: string; // legacy alias for bloom_level
  type: "single_choice" | "multi_choice" | "true_false";
  status?: string;
  answers: AnswerOption[];
  created_by?: string;
  is_deleted?: boolean;
  deleted_at?: string | null;
  created_at?: string;
  updated_at?: string;
  images?: string[] | string | null;
  description?: string | null;
};

export type QuestionPayload = {
  content: string;
  subject_id: string;
  topic_id: string;
  grade_id: number;
  bloom_level: string;
  type?: "single_choice" | "multi_choice" | "true_false";
  answers: AnswerOption[];
  images?: string[];
};

export type AIQuestionReviewPayload = {
  subject_id: string;
  grade_level: number;
  questions: Question[];
};

export type QuestionComment = {
  id: string;
  question_id: string;
  user_id: string;
  content: string;
  created_at: string;
};

export type QuestionHistory = {
  id: string;
  question_id: string;
  snapshot: Record<string, unknown>;
  updated_by?: string | null;
  updated_at: string;
};

export type Subject = { id: string; name: string };
export type Grade = { id: number | string; name: string };
export type Topic = { id: string; name: string; subject_id: string; parent_id?: string | null; grade_id?: number | string | null };

export type ExamQuestion = {
  id: string;
  exam_id: string;
  question_id: string;
  display_order: number;
  points?: number | null;
  question?: Question;
};

export type Exam = {
  id: string;
  title: string;
  subject_id: string;
  subject?: string | null;
  description?: string | null;
  teacher_id?: string;
  is_deleted?: boolean;
  created_at?: string | null;
  updated_at?: string | null;
  question_count?: number;
  total_points?: number;
  questions?: Question[];
  exam_questions?: ExamQuestion[];
  grade_level?: number;
  grade_id?: number | string;
  duration?: number | null;
  total_mark?: number;
  versions?: string[];
};

export type AIGenerateExamShortage = {
  topic?: string | null;
  difficulty?: string | null;
  requested: number;
  selected: number;
  generated: number;
  missing: number;
  reason?: string | null;
};

export type AIGenerateExamReportDetail = {
  requirement?: string | null;
  bloom_level?: string | null;
  requested: number;
  found?: number;
  generated?: number;
  missing?: number;
  avg_similarity?: number | null;
  best_similarity?: number | null;
};

export type AIGenerateExamReport = {
  mode?: "requirements" | "distribution";
  total_requested: number;
  found_in_bank: number;
  generated_new: number;
  missing: number;
  similarity_threshold?: number | null;
  warning?: string | null;
  details?: AIGenerateExamReportDetail[];
};

export type AIGenerateExamResponse = {
  exam: Exam;
  report?: AIGenerateExamReport;
  shortages?: AIGenerateExamShortage[];
};

export type ExamSchedule = {
  id: string;
  exam_id: string;
  starts_at: string;
  ends_at: string;
  status: string;
  access_code: string;
  join_url?: string;
  allow_review?: boolean;
};

export type ExamSubmissionAnswer = {
  question_id: string;
  selected_option_ids: number[];
  score?: number | null;
  is_correct: boolean;
};

export type ExamSubmission = {
  id: string;
  student_id: string;
  student_email?: string | null;
  score?: number | null;
  max_score?: number | null;
  status: string;
  submitted_at?: string | null;
  answers?: ExamSubmissionAnswer[];
};

export type StartExamSession = {
  submission_id: string;
  exam_id: string;
  schedule_id: string;
  title: string;
  duration?: number | null;
  ends_at: string;
  questions: {
    id: string;
    content: string;
    answers: { id: number; content: string }[];
    topic?: string;
    difficulty?: string;
  }[];
};

export type ExamAnalytics = {
  mean_score: number;
  max_score: number;
  min_score: number;
  pass_rate: number;
  difficulty_breakdown: Record<string, number>;
  question_stats: Record<string, { difficulty_index: number; discrimination_index: number; option_distribution: Record<string, number> }>;
  suggestions: string[];
};

export type LearningPathTopicStat = {
  topic: string;
  accuracy: number;
  total: number;
};

export type LearningPath = {
  summary: string;
  weak_topics: LearningPathTopicStat[];
  suggestions: string[];
};

export type AuditLog = {
  id: string;
  user_id?: string | null;
  action: string;
  resource: string;
  before_data?: Record<string, unknown> | null;
  after_data?: Record<string, unknown> | null;
  created_at?: string | null;
};

export type AnalyticsOverview = {
  total: number;
  status: Record<string, number>;
  difficulty: Record<string, number>;
  topics: Record<string, number>;
  by_teacher: Record<string, number>;
  need_revision: number;
};

export type AdminSystemOverview = {
  total_teachers: number;
  total_students: number;
  total_users: number;
  total_questions: number;
  total_exams: number;
  audit_log_entries: number;
  system_operator: string;
};

// Authentication types
export type User = {
  id: string;
  email: string;
  name: string;
  avatar?: string | null;
  school?: string | null;
  role: UserRole | null;
  is_locked?: boolean;
  created_at: string;
};

export type LoginRequest = {
  email: string;
  password: string;
};

export type RegisterRequest = {
  email: string;
  password: string;
  confirm_password: string;
  name: string;
  school: string;
};

export type AuthResponse = {
  access_token: string;
  refresh_token?: string;
  token_type: string;
};

export type ManagedUser = {
  id: string;
  email: string;
  name: string;
  role: UserRole;
  is_locked: boolean;
  locked_at?: string | null;
  created_at: string;
};

export type ChatReference = { id: string; content: string };
export type ChatReply = {
  reply: string;
  references?: ChatReference[];
};

export type RagChatReply = {
  reply: string;
  references?: {
    file_id: string;
    chunk_id: number;
    score: number;
    text: string;
    start: number;
    end: number;
  }[];
};

export type Notification = {
  id: string;
  title: string;
  message: string;
  type?: string | null;
  data?: Record<string, unknown> | null;
  is_read: boolean;
  created_at: string;
};

// Test/Exam Session types
export type Test = {
  id: string;
  title: string;
  description?: string | null;
  exam_paper_id: string;
  teacher_id: string;
  subject: string;
  subject_id?: string | null;
  grade_level: number;
  grade_id?: number | null;
  duration?: number | null;
  starts_at?: string | null;
  ends_at?: string | null;
  status: string; // draft, scheduled, in_progress, closed, archived
  access_code?: string | null;
  require_student_info: boolean;
  anti_cheat_enabled: boolean;
  anti_cheat_modes?: string[] | null;
  show_score: boolean;
  show_correct_answers: boolean;
  publish_answers_at?: string | null;
  allow_review: boolean;
  classroom_ids?: string[] | null;
  created_at?: string | null;
  updated_at?: string | null;
};

export type TestStatistics = {
  total_submissions: number;
  completed_submissions: number;
  average_score?: number | null;
  max_score?: number | null;
  min_score?: number | null;
  pass_rate?: number | null;
  wrong_answers_stats: Record<string, number>;
  score_distribution: Record<string, number>;
};

// Classroom types
export type Classroom = {
  id: string;
  name: string;
  description?: string | null;
  class_code: string;
  password?: string | null;
  teacher_id: string;
  status: string; // open, locked, closed
  member_count?: number;
  created_at?: string | null;
  updated_at?: string | null;
};

export type ClassroomMember = {
  id: string;
  student_id: string;
  student_name?: string | null;
  student_email?: string | null;
  joined_at?: string | null;
};

// Reference Dataset types
export type ReferenceDataset = {
  id: string;
  name: string;
  description?: string | null;
  created_by: string;
  file_count?: number;
  created_at?: string | null;
  updated_at?: string | null;
};

export type ReferenceFile = {
  id: string;
  filename: string;
  file_type: string;
  file_size: number;
  processed: boolean;
  uploaded_at?: string | null;
};

export type ReferenceSearchResult = {
  file_id: string;
  chunk_id: number;
  score: number;
  text: string;
  start: number;
  end: number;
};

export type AntiCheatEvent = {
  id: string;
  resource_type: string;
  resource_id: string;
  submission_id?: string | null;
  session_id?: string | null;
  event_type: string;
  payload?: Record<string, unknown> | null;
  created_at: string;
};

// ============================================================================
// Admin Dashboard Types
// ============================================================================

export type AdminUserStatistics = {
  total_users: number;
  total_teachers: number;
  total_admins: number;
  active_users: number;
  inactive_users: number;
  new_users_today: number;
  new_users_this_week: number;
  new_users_this_month: number;
  user_growth: Array<{ date: string; count: number }>;
};

export type AdminQuestionStatistics = {
  total_questions: number;
  active_questions: number;
  deleted_questions: number;
  ai_generated: number;
  manual_created: number;
  by_subject: Record<string, number>;
  by_bloom_level: Record<string, number>;
  by_question_type: Record<string, number>;
  by_grade: Record<string, number>;
  questions_today: number;
  questions_this_week: number;
  questions_this_month: number;
  question_growth: Array<{ date: string; count: number }>;
};

export type AdminExamStatistics = {
  total_exams: number;
  ai_generated: number;
  manual_created: number;
  avg_questions_per_exam: number;
  by_subject: Record<string, number>;
  exams_today: number;
  exams_this_week: number;
  exams_this_month: number;
  exam_growth: Array<{ date: string; count: number }>;
};

export type AdminDocumentStatistics = {
  total_libraries: number;
  total_files: number;
  total_file_size_mb: number;
  files_pending: number;
  files_processing: number;
  files_indexed: number;
  files_error: number;
  graph_documents: number;
  graph_chunks: number;
};

export type AdminSystemHealth = {
  database_size_mb: number;
  total_api_requests_today: number;
  avg_response_time_ms: number;
  error_rate: number;
  postgres_status: string;
  neo4j_status: string;
  minio_status: string;
  redis_status: string;
};

export type TopTeacher = {
  id: string;
  full_name: string;
  email: string;
  question_count: number;
  exam_count: number;
  last_active?: string | null;
};

export type AdminDashboard = {
  users: AdminUserStatistics;
  questions: AdminQuestionStatistics;
  exams: AdminExamStatistics;
  documents: AdminDocumentStatistics;
  system_health: AdminSystemHealth;
  top_teachers: TopTeacher[];
  generated_at: string;
};

export type AdminManagedUser = {
  id: string;
  email: string;
  full_name?: string | null;
  role: string;
  is_active: boolean;
  created_at: string;
  last_login?: string | null;
  question_count: number;
  exam_count: number;
  library_count: number;
};

export type AdminUserListResponse = {
  users: AdminManagedUser[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
};

// ============================================================================
// Document Library Types (New GraphRAG-based)
// ============================================================================

export type DocumentLibrary = {
  id: string;
  teacher_id: string;
  name: string;
  description?: string | null;
  graph_status: string; // pending, processing, ready, error
  graph_error?: string | null;
  created_at: string;
  updated_at: string;
  files?: DocumentFile[];
};

export type DocumentFile = {
  id: string;
  library_id: string;
  file_name: string;
  file_type: string;
  file_url: string;
  file_size: number;
  processing_status: string; // pending, processing, indexed, error
  processing_error?: string | null;
  created_at: string;
};

export type DocumentLibraryStats = {
  library_id: string;
  documents: number;
  chunks: number;
};

export type DocumentQueryResponse = {
  query: string;
  context: string;
  library_id: string;
};

// ============================================================================
// Chat/Q&A Agent Types
// ============================================================================

export type ChatMessage = {
  id: string;
  role: "user" | "bot";
  message: string;
  created_at: string;
};

export type ChatAnswerResponse = {
  answer: string;
  question: string;
  sources: Record<string, unknown>;
};

export type QuickStats = {
  questions: number;
  exams: number;
  libraries: number;
  bloom_distribution: Record<string, number>;
};
