import {
  Question,
  QuestionPayload,
  QuestionComment,
  QuestionHistory,
  Subject,
  Grade,
  Topic,
  Exam,
  ExamAnalytics,
  ExamSchedule,
  ExamSubmission,
  StartExamSession,
  AuditLog,
  AnalyticsOverview,
  User,
  LoginRequest,
  RegisterRequest,
  AuthResponse,
  AdminSystemOverview,
  AIGenerateExamResponse,
  Test,
  TestStatistics,
  Classroom,
  ClassroomMember,
  ReferenceDataset,
  ReferenceFile,
  ReferenceSearchResult,
  AntiCheatEvent,
  ManagedUser,
  UserRole,
  ChatReply,
  RagChatReply,
  LearningPath,
  // New types
  AdminDashboard,
  AdminUserStatistics,
  AdminQuestionStatistics,
  AdminExamStatistics,
  AdminDocumentStatistics,
  AdminSystemHealth,
  TopTeacher,
  AdminManagedUser,
  AdminUserListResponse,
  DocumentLibrary,
  DocumentFile,
  DocumentLibraryStats,
  DocumentQueryResponse,
  ChatMessage,
  ChatAnswerResponse,
  QuickStats,
} from "@/types";

// ============================================================================
// API Configuration for MVC Backend
// ============================================================================
// New backend uses /api/v1/* for all endpoints
// Auth endpoints are now at /api/v1/auth/*
// ============================================================================

// Token storage keys
const ACCESS_TOKEN_KEY = "mm_token";
const USER_KEY = "mm_user";

export function getGoogleOAuthStartUrl(): string {
  return "/api/v1/auth/google";
}

// Get JWT token from localStorage
export function getAuthToken(): string | null {
  return localStorage.getItem(ACCESS_TOKEN_KEY);
}

// Save token to localStorage
export function setTokens(access: string, user?: any) {
  localStorage.setItem(ACCESS_TOKEN_KEY, access);
  if (user) {
    localStorage.setItem(USER_KEY, JSON.stringify(user));
  }
}

// Backward compatibility
export function setAuthToken(token: string) {
  setTokens(token);
}

// Remove JWT token from localStorage
export function clearAuthToken() {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
  // Also clear old keys for migration
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
}

function withAvatarVersion(user: User): User {
  if (!user.avatar) return user;
  const joiner = user.avatar.includes("?") ? "&" : "?";
  return { ...user, avatar: `${user.avatar}${joiner}v=${Date.now()}` };
}

// Simplified request function
async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getAuthToken();
  const headers: HeadersInit = {
    ...(options.headers || {}),
  };
  if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  // Add Authorization header if token exists
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  // Use current page origin when on HTTPS to avoid Mixed Content issues
  const url = window.location.protocol === "https:"
    ? `${window.location.origin}${path.startsWith("/") ? path : `/${path}`}`
    : (path.startsWith("/") ? path : `/${path}`);

  const res = await fetch(url, {
    credentials: "include",
    headers,
    ...options,
  });

  if (!res.ok) {
    // If 401 Unauthorized, clear token and redirect to auth
    if (res.status === 401) {
      clearAuthToken();
      if (window.location.pathname !== "/auth") {
        window.location.href = "/auth";
      }
    }

    let message = res.statusText;
    try {
      const data = await res.json();
      message = data.detail || JSON.stringify(data);
    } catch {
      // ignore parse error
    }
    throw new Error(message);
  }

  if (res.status === 204) return undefined as unknown as T;
  return res.json() as Promise<T>;
}

type QuestionExportFormat = "docx" | "json" | "excel";

async function fetchQuestionsExport(questionIds: string[], format: QuestionExportFormat): Promise<Blob> {
  const token = getAuthToken();
  const res = await fetch(`/api/v1/questions/export?format=${format}`, {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(questionIds),
  });
  if (!res.ok) throw new Error("Không thể xuất file");
  return res.blob();
}

export const api = {
  // ============================================================================
  // Authentication APIs - Updated to /api/v1/auth/*
  // ============================================================================

  register: (payload: RegisterRequest) =>
    request<{ access_token: string; refresh_token: string; token_type: string; user: User }>("/api/v1/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  login: (payload: LoginRequest) =>
    request<{ access_token: string; refresh_token: string; token_type: string; user: User }>("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify({
        email: payload.email,
        password: payload.password,
      }),
    }),

  logout: () => {
    clearAuthToken();
  },

  getCurrentUser: () => request<User>("/api/v1/auth/me", { cache: "no-store" }).then(withAvatarVersion),

  loginWithGoogle: async () => {
    try {
      // Use request helper which handles HTTPS properly
      const data = await request<{ auth_url: string }>("/api/v1/auth/google");
      if (data.auth_url) {
        window.location.href = data.auth_url;
      } else {
        throw new Error("Thiếu auth_url từ backend");
      }
    } catch (error) {
      if (error instanceof TypeError && error.message.includes("fetch")) {
        throw new Error("Không thể kết nối đến server. Vui lòng kiểm tra kết nối mạng.");
      }
      throw error;
    }
  },

  refreshToken: (refresh_token: string) =>
    request<{ access_token: string; refresh_token: string; token_type: string }>("/api/v1/auth/refresh", {
      method: "POST",
      body: JSON.stringify({ refresh_token }),
    }),

  forgotPassword: (email: string) =>
    request<{ message: string; reset_token?: string; expires_in_minutes?: number }>(
      "/api/v1/auth/forgot-password",
      {
        method: "POST",
        body: JSON.stringify({ email }),
      }
    ),

  resetPassword: (token: string, new_password: string, confirm_password?: string) =>
    request<{ message: string }>("/api/v1/auth/reset-password", {
      method: "POST",
      body: JSON.stringify({ token, new_password, confirm_password: confirm_password || new_password }),
    }),

  // ============================================================================
  // Questions - Updated to /api/v1/questions
  // ============================================================================

  getQuestions: (params: Record<string, string | number | undefined>) => {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") query.set(k, String(v));
    });
    return request<Question[]>(`/api/v1/questions?${query.toString()}`);
  },

  getQuestion: (id: string) => request<Question>(`/api/v1/questions/${id}`),

  createQuestion: (payload: QuestionPayload) =>
    request<Question>("/api/v1/questions", { method: "POST", body: JSON.stringify(payload) }),

  uploadQuestionImages: async (files: File[]) => {
    const formData = new FormData();
    files.forEach((file) => formData.append("files", file));
    return request<{ urls: string[]; message?: string }>("/api/v1/questions/upload-images", {
      method: "POST",
      body: formData,
    });
  },

  bulkCreateQuestions: (payload: QuestionPayload[]) =>
    request<Question[]>("/api/v1/questions/bulk-create", { method: "POST", body: JSON.stringify(payload) }),

  updateQuestion: (id: string, payload: QuestionPayload) =>
    request<Question>(`/api/v1/questions/${id}`, { method: "PUT", body: JSON.stringify(payload) }),

  deleteQuestion: (id: string) => request<void>(`/api/v1/questions/${id}`, { method: "DELETE" }),

  // Legacy endpoints - may need backend implementation
  checkSimilarity: (content: string, questionId?: string, threshold: number = 0.7, maxResults: number = 10) =>
    request<{
      similar_questions: Array<{
        id: string;
        content: string;
        subject: string;
        topic: string;
        grade_level: number;
        difficulty: string;
        similarity_score: number;
      }>;
      has_similar: boolean;
      max_similarity: number;
    }>("/api/v1/questions/check-similarity", {
      method: "POST",
      body: JSON.stringify({ content, question_id: questionId, threshold, max_results: maxResults }),
    }),

  getQuestionHistory: (id: string) => request<QuestionHistory[]>(`/api/v1/questions/${id}/history`),

  getQuestionComments: (id: string) => request<QuestionComment[]>(`/api/v1/questions/${id}/comments`),

  addQuestionComment: (id: string, content: string) =>
    request<QuestionComment>(`/api/v1/questions/${id}/comments`, {
      method: "POST",
      body: JSON.stringify({ content }),
    }),

  needRevision: (id: string) => request<Question>(`/api/v1/questions/${id}/need-revision`, { method: "POST" }),

  resubmitQuestion: (id: string) => request<Question>(`/api/v1/questions/${id}/resubmit`, { method: "POST" }),

  approveQuestion: (id: string) => request<Question>(`/api/v1/questions/${id}/approve`, { method: "POST" }),

  rejectQuestion: (id: string) => request<Question>(`/api/v1/questions/${id}/reject`, { method: "POST" }),

  getDeletedQuestions: () => request<Question[]>(`/api/v1/questions/deleted`),

  restoreQuestion: (id: string) => request<Question>(`/api/v1/questions/${id}/restore`, { method: "POST" }),

  forceDeleteQuestion: (id: string) => request<void>(`/api/v1/questions/${id}/force`, { method: "DELETE" }),

  // Updated to match backend /api/v1/questions/generate-ai
  generateQuestions: (payload: {
    subject_id: string;
    topic_id: string;
    grade_id: number;
    bloom_level: string;
    type?: string; // "single_choice" | "multi_choice" | "true_false"
    num_questions: number;
    context?: string;
    use_react_agent?: boolean;
    use_document?: boolean;
    document_mode?: "reference_library" | "upload";
    library_id?: string;
    document_content?: string;
  }) => {
    const { use_react_agent, ...body } = payload;
    const query = use_react_agent ? "?use_react_agent=true" : "";
    return request<Question[]>(`/api/v1/questions/generate-ai${query}`, {
      method: "POST",
      body: JSON.stringify(body),
    });
  },

  importQuestions: async (file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return request<{ imported: number; ids: string[] }>("/api/v1/questions/import", { method: "POST", body: formData });
  },

  // ============================================================================
  // AI Features - Updated to /api/v1/ai/*
  // ============================================================================

  improveQuestion: (content: string, answers?: string[]) =>
    request<{ improved_content: string }>("/api/v1/ai/improve-question", {
      method: "POST",
      body: JSON.stringify({ content, answers }),
    }),

  generateDistractors: (question: string, correct_answer: string) =>
    request<{ distractors: string[] }>("/api/v1/ai/generate-distractors", {
      method: "POST",
      body: JSON.stringify({ question, correct_answer }),
    }),

  autoTag: (content: string) =>
    request<{ subject: string; topic: string; grade_level: number; difficulty: string }>("/api/v1/ai/auto-tag", {
      method: "POST",
      body: JSON.stringify({ content }),
    }),

  checkDuplicate: (content: string) =>
    request<{ duplicate: boolean; matched_ids: string[] }>("/api/v1/ai/check-duplicate", {
      method: "POST",
      body: JSON.stringify({ content }),
    }),

  chatSystem: (message: string) =>
    request<ChatReply>("/api/v1/ai/chat/system", { method: "POST", body: JSON.stringify({ message }) }),

  chatQuestionBank: (message: string) =>
    request<ChatReply>("/api/v1/ai/chat/question-bank", { method: "POST", body: JSON.stringify({ message }) }),

  chatRag: (payload: { dataset_id: string; query: string; top_k?: number }) =>
    request<RagChatReply>("/api/v1/ai/chat/rag", { method: "POST", body: JSON.stringify(payload) }),

  getLearningPath: (max_exams = 10) =>
    request<LearningPath>("/api/v1/ai/student/learning-path", {
      method: "POST",
      body: JSON.stringify({ max_exams }),
    }),

  getExamSuggestion: (payload: { subject: string; grade_level: number; desired_number: number; topics?: string[] }) =>
    request<{ difficulty_distribution: Record<string, number>; topic_distribution?: Record<string, number> }>(
      "/api/v1/ai/exam-suggestion",
      { method: "POST", body: JSON.stringify(payload) },
    ),

  // ============================================================================
  // Taxonomy - Updated to /api/v1/*
  // ============================================================================

  getSubjects: () => request<Subject[]>("/api/v1/subjects"),
  createSubject: (name: string) => request<Subject>("/api/v1/subjects", { method: "POST", body: JSON.stringify({ name }) }),
  updateSubject: (id: string, name: string) =>
    request<Subject>(`/api/v1/subjects/${id}`, { method: "PUT", body: JSON.stringify({ name }) }),
  deleteSubject: (id: string) => request<void>(`/api/v1/subjects/${id}`, { method: "DELETE" }),

  getGrades: () => request<Grade[]>("/api/v1/grades"),
  createGrade: (payload: { id?: string; name: string }) =>
    request<Grade>("/api/v1/grades", { method: "POST", body: JSON.stringify(payload) }),
  updateGrade: (id: string, payload: { name: string }) =>
    request<Grade>(`/api/v1/grades/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteGrade: (id: string) => request<void>(`/api/v1/grades/${id}`, { method: "DELETE" }),

  getTopics: (subject_id?: string) => {
    const query = subject_id ? `?subject_id=${subject_id}` : "";
    return request<Topic[]>(`/api/v1/topics${query}`);
  },
  createTopic: (payload: { name: string; subject_id: string; parent_id?: string; grade_id?: string }) =>
    request<Topic>("/api/v1/topics", { method: "POST", body: JSON.stringify(payload) }),
  updateTopic: (id: string, payload: { name: string; subject_id: string; parent_id?: string; grade_id?: string }) =>
    request<Topic>(`/api/v1/topics/${id}`, { method: "PUT", body: JSON.stringify(payload) }),
  deleteTopic: (id: string) => request<void>(`/api/v1/topics/${id}`, { method: "DELETE" }),

  // ============================================================================
  // Exams - Updated to /api/v1/exams
  // ============================================================================

  createExam: (payload: {
    title: string;
    subject_id: string;
    description?: string;
    questions?: Array<{
      question_id: string;
      display_order: number;
      points?: number;
    }>;
  }) => request<Exam>("/api/v1/exams", { method: "POST", body: JSON.stringify(payload) }),

  updateExam: (id: string, payload: {
    title?: string;
    subject_id?: string;
    description?: string;
    questions?: Array<{
      question_id: string;
      display_order: number;
      points?: number;
    }>;
  }) => request<Exam>(`/api/v1/exams/${id}`, { method: "PUT", body: JSON.stringify(payload) }),

  deleteExam: (id: string) => request<void>(`/api/v1/exams/${id}`, { method: "DELETE" }),

  generateExamWithAI: (payload: {
    title: string;
    subject_id: string;
    grade_id: string;
    description?: string;
    topic_ids: string[];
    num_questions: number;
    requirements?: Array<{ text: string; count: number }>;
    difficulty_distribution?: Record<string, number>;
    requirement_text?: string;
    auto_generate_if_missing?: boolean;
  }) => request<AIGenerateExamResponse>("/api/v1/exams/generate-ai", { method: "POST", body: JSON.stringify(payload) }),

  getExam: (id: string, params?: { include_questions?: boolean }) => {
    const query = new URLSearchParams();
    if (params?.include_questions) query.set("include_questions", "true");
    const qs = query.toString();
    return request<Exam>(`/api/v1/exams/${id}${qs ? `?${qs}` : ""}`);
  },

  getExams: (params?: { skip?: number; limit?: number; subject_id?: string; search?: string; page?: number; page_size?: number }) => {
    const query = new URLSearchParams();
    if (params?.subject_id) query.set("subject_id", params.subject_id);
    if (params?.search) query.set("search", params.search);

    const limit = params?.limit ?? params?.page_size;
    const skip =
      params?.skip ??
      (params?.page && params?.page_size ? Math.max(0, (params.page - 1) * params.page_size) : undefined);
    if (typeof limit === "number") query.set("limit", String(limit));
    if (typeof skip === "number") query.set("skip", String(skip));
    return request<Exam[]>(`/api/v1/exams?${query.toString()}`);
  },

  addQuestionToExam: (id: string, payload: { question_id: string; order?: number }) =>
    request<Exam>(`/api/v1/exams/${id}/add-question`, { method: "POST", body: JSON.stringify(payload) }),

  autoPickExam: (id: string, payload: { subject?: string; grade_level?: number; topics?: string[]; difficulty_distribution?: Record<string, number>; desired_number: number }) =>
    request<Exam>(`/api/v1/exams/${id}/auto-pick`, { method: "POST", body: JSON.stringify(payload) }),

  generateExamVersions: (id: string, payload: { number_of_versions: number }) =>
    request<{ versions: string[] }>(`/api/v1/exams/${id}/generate-versions`, { method: "POST", body: JSON.stringify(payload) }),

  // Updated to match backend /api/v1/exams/generate-ai
  aiGenerateExam: (payload: {
    title: string;
    subject_id: string;
    topic_ids: string[];
    grade_id: number;
    num_questions: number;
    description?: string;
    difficulty_distribution?: Record<string, number>;
  }) => request<Exam>("/api/v1/exams/generate-ai", { method: "POST", body: JSON.stringify(payload) }),

  // NEW: Suggest questions for existing exam
  suggestQuestionsForExam: (exam_id: string, payload: {
    num_questions: number;
    preferred_topics?: string[];
    difficulty_level?: string;
  }) => request<{
    exam_id: string;
    suggestions: Array<{
      question_id: string;
      content: string;
      bloom_level: string;
      topic_id: string;
      suggested_order: number;
      suggested_points: number;
    }>;
    note: string;
  }>(`/api/v1/exams/${exam_id}/suggest-questions`, { method: "POST", body: JSON.stringify(payload) }),

  exportExamPdf: async (id: string, type: "pdf" | "docx" = "pdf") => {
    const token = getAuthToken();
    const res = await fetch(`/api/v1/exams/${id}/export/${type}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) throw new Error("Không thể xuất đề thi");
    return res.blob();
  },

  // Legacy exam scheduling - may need migration
  scheduleExam: (id: string, payload: { starts_at: string; ends_at: string; access_code?: string; allow_review?: boolean }) =>
    request<ExamSchedule>(`/api/v1/teacher/exams/${id}/schedule`, { method: "POST", body: JSON.stringify(payload) }),

  getExamSchedule: (id: string) => request<ExamSchedule>(`/api/v1/teacher/exams/${id}/schedule`),

  getExamSubmissions: (id: string) => request<ExamSubmission[]>(`/api/v1/teacher/exams/${id}/submissions`),

  regradeExam: (id: string) => request<{ regraded: number; submission_ids: string[] }>(`/api/v1/teacher/exams/${id}/regrade`, { method: "POST" }),

  getUpcomingExams: () => request<ExamSchedule[]>(`/api/v1/student/exams/upcoming`),

  startExam: (id: string, access_code: string) =>
    request<StartExamSession>(`/api/v1/student/exams/${id}/start?access_code=${encodeURIComponent(access_code)}`),

  autosaveExam: (id: string, payload: { submission_id: string; answers: { question_id: string; option_ids: number[] }[] }) =>
    request<{ status: string }>(`/api/v1/student/exams/${id}/autosave`, { method: "POST", body: JSON.stringify(payload) }),

  submitExam: (id: string, payload: { submission_id?: string; answers: { question_id: string; option_ids: number[] }[] }) =>
    request<ExamSubmission>(`/api/v1/student/exams/${id}/submit`, { method: "POST", body: JSON.stringify(payload) }),

  logExamEvent: (id: string, payload: { schedule_id: string; submission_id?: string; event_type: string; payload?: any }) =>
    request<{ status: string }>(`/api/v1/student/exams/${id}/events`, { method: "POST", body: JSON.stringify(payload) }),

  getStudentHistory: () => request<any[]>(`/api/v1/student/exams/history`),

  getSubmissionDetail: (submission_id: string) => request<ExamSubmission>(`/api/v1/student/submissions/${submission_id}`),

  scoreSubmission: (id: string, payload: { submission_id: string }) =>
    request<ExamSubmission>(`/api/v1/exams/${id}/score`, { method: "POST", body: JSON.stringify(payload) }),

  getExamAnalytics: (id: string) => request<ExamAnalytics>(`/api/v1/teacher/exams/${id}/analytics`),

  // ============================================================================
  // Profile - Updated to /api/v1/auth/*
  // ============================================================================

  getProfile: () => request<User>("/api/v1/auth/me", { cache: "no-store" }).then(withAvatarVersion),

  updateProfile: (payload: {
    name?: string;
    school?: string;
    role?: UserRole;
    avatar?: string;
    current_password?: string;
    new_password?: string;
  }) =>
    request<User>("/api/v1/auth/me", { method: "PUT", body: JSON.stringify(payload) }).then(withAvatarVersion),

  uploadAvatar: async (file: File) => {
    const form = new FormData();
    form.append("file", file);
    const response = await request<{ url: string; message: string }>("/api/v1/auth/upload-avatar", {
      method: "POST",
      body: form
    });
    // After uploading, update profile with the avatar URL
    return api.updateProfile({ avatar: response.url });
  },

  // ============================================================================
  // Tests (New Unified System) - Updated to /api/v1/tests
  // ============================================================================

  createTest: (payload: {
    title: string;
    description?: string;
    exam_paper_id: string;
    subject: string;
    subject_id?: string;
    grade_level: number;
    grade_id?: number;
    duration?: number;
    starts_at?: string;
    ends_at?: string;
    access_code?: string;
    require_student_info?: boolean;
    anti_cheat_enabled?: boolean;
    anti_cheat_modes?: string[];
    show_score?: boolean;
    show_correct_answers?: boolean;
    publish_answers_at?: string;
    allow_review?: boolean;
    classroom_ids?: string[];
  }) => request<Test>("/api/v1/tests", { method: "POST", body: JSON.stringify(payload) }),

  getTests: (params?: { page?: number; page_size?: number }) => {
    const query = new URLSearchParams();
    if (params?.page) query.set("page", String(params.page));
    if (params?.page_size) query.set("page_size", String(params.page_size));
    return request<Test[]>(`/api/v1/tests?${query.toString()}`);
  },

  getTest: (id: string) => request<Test>(`/api/v1/tests/${id}`),

  updateTest: (id: string, payload: Partial<Test>) =>
    request<Test>(`/api/v1/tests/${id}`, { method: "PUT", body: JSON.stringify(payload) }),

  deleteTest: (id: string) => request<void>(`/api/v1/tests/${id}`, { method: "DELETE" }),

  publishTest: (id: string) => request<Test>(`/api/v1/tests/${id}/publish`, { method: "POST" }),

  getTestStatistics: (id: string) => request<TestStatistics>(`/api/v1/tests/${id}/statistics`),

  exportTestResults: async (id: string, format: "csv" | "excel" | "json" = "csv") => {
    const token = getAuthToken();
    const res = await fetch(`/api/v1/tests/${id}/export?format=${format}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) throw new Error("Không thể xuất kết quả");
    return res.blob();
  },

  getUpcomingTests: () => request<Test[]>("/api/v1/tests/upcoming"),

  startTest: (testId: string) =>
    request<{
      submission_id: string;
      test_id: string;
      test_title: string;
      duration: number | null;
      ends_at: string | null;
      questions: {
        id: string;
        content: string;
        type: string;
        topic?: string;
        difficulty: string;
        images?: string[];
        answers: { id: number; content: string }[];
      }[];
    }>(`/api/v1/tests/${testId}/start`),

  submitTest: (testId: string, payload: { submission_id: string; answers: { question_id: string; selected_option_ids: number[] }[] }) =>
    request<{
      submission: {
        id: string;
        test_id: string;
        student_id: string;
        status: string;
        score: number | null;
        max_score: number | null;
        started_at: string | null;
        submitted_at: string | null;
        answers?: any[];
      };
      score: number;
      max_score: number;
      passed: boolean;
    }>(`/api/v1/tests/${testId}/submit`, { method: "POST", body: JSON.stringify(payload) }),

  autosaveTest: (testId: string, payload: { submission_id: string; payload: any }) =>
    request<{ submission_id: string; saved_at: string }>(`/api/v1/tests/${testId}/autosave`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getTestSubmission: (submissionId: string) =>
    request<any>(`/api/v1/tests/submissions/${submissionId}`),

  logTestEvent: (testId: string, payload: { submission_id?: string; event_type: string; payload?: any }) =>
    request<{ status: string; event_id: string }>(`/api/v1/tests/${testId}/events`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // ============================================================================
  // Classrooms - Updated to /api/v1/classrooms
  // ============================================================================

  createClassroom: (payload: { name: string; description?: string; password: string }) =>
    request<Classroom>("/api/v1/classrooms", { method: "POST", body: JSON.stringify(payload) }),

  getClassrooms: (params?: { page?: number; page_size?: number }) => {
    const query = new URLSearchParams();
    if (params?.page) query.set("page", String(params.page));
    if (params?.page_size) query.set("page_size", String(params.page_size));
    return request<Classroom[]>(`/api/v1/classrooms?${query.toString()}`);
  },

  getClassroom: (id: string) => request<Classroom>(`/api/v1/classrooms/${id}`),

  updateClassroom: (id: string, payload: Partial<Classroom>) =>
    request<Classroom>(`/api/v1/classrooms/${id}`, { method: "PUT", body: JSON.stringify(payload) }),

  deleteClassroom: (id: string) => request<void>(`/api/v1/classrooms/${id}`, { method: "DELETE" }),

  lockClassroom: (id: string) => request<Classroom>(`/api/v1/classrooms/${id}/lock`, { method: "POST" }),

  unlockClassroom: (id: string) => request<Classroom>(`/api/v1/classrooms/${id}/unlock`, { method: "POST" }),

  getClassroomMembers: (id: string) => request<ClassroomMember[]>(`/api/v1/classrooms/${id}/members`),

  removeClassroomMember: (classroomId: string, memberId: string) =>
    request<void>(`/api/v1/classrooms/${classroomId}/members/${memberId}`, { method: "DELETE" }),

  joinClassroom: (payload: { class_code: string; password: string; student_name?: string }) =>
    request<Classroom>("/api/v1/classrooms/join", { method: "POST", body: JSON.stringify(payload) }),

  inviteClassroom: (classroomId: string, emails: string[]) =>
    request<{ status: string; emails: string[] }>(`/api/v1/classrooms/${classroomId}/invite`, {
      method: "POST",
      body: JSON.stringify({ emails }),
    }),

  // ============================================================================
  // Reference Datasets - Updated to /api/v1/*
  // ============================================================================

  createReferenceDataset: (payload: { name: string; description?: string }) =>
    request<ReferenceDataset>("/api/v1/reference-datasets", { method: "POST", body: JSON.stringify(payload) }),

  getReferenceDatasets: (params?: { page?: number; page_size?: number }) => {
    const query = new URLSearchParams();
    if (params?.page) query.set("page", String(params.page));
    if (params?.page_size) query.set("page_size", String(params.page_size));
    return request<ReferenceDataset[]>(`/api/v1/reference-datasets?${query.toString()}`);
  },

  getReferenceDataset: (id: string) => request<ReferenceDataset>(`/api/v1/reference-datasets/${id}`),

  updateReferenceDataset: (id: string, payload: Partial<ReferenceDataset>) =>
    request<ReferenceDataset>(`/api/v1/reference-datasets/${id}`, { method: "PUT", body: JSON.stringify(payload) }),

  deleteReferenceDataset: (id: string) => request<void>(`/api/v1/reference-datasets/${id}`, { method: "DELETE" }),

  uploadReferenceFile: async (datasetId: string, file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    const token = getAuthToken();
    const res = await fetch(`/api/v1/reference-datasets/${datasetId}/files`, {
      method: "POST",
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      body: formData,
    });
    if (!res.ok) throw new Error("Không thể upload file");
    return res.json() as Promise<ReferenceFile>;
  },

  getReferenceFiles: (datasetId: string) => request<ReferenceFile[]>(`/api/v1/reference-datasets/${datasetId}/files`),

  deleteReferenceFile: (datasetId: string, fileId: string) =>
    request<void>(`/api/v1/reference-datasets/${datasetId}/files/${fileId}`, { method: "DELETE" }),

  processReferenceDataset: (id: string) =>
    request<{ message: string; vectors?: number }>(`/api/v1/reference-datasets/${id}/process`, { method: "POST" }),

  searchReferenceDataset: (id: string, payload: { query: string; top_k?: number }) =>
    request<ReferenceSearchResult[]>(`/api/v1/reference-datasets/${id}/search`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // ============================================================================
  // Anti-Cheat & Analytics - Updated to /api/v1/*
  // ============================================================================

  getAntiCheatEvents: (params?: {
    resource_type?: "test";
    resource_id?: string;
    submission_id?: string;
    session_id?: string;
    event_type?: string;
    limit?: number;
    offset?: number;
  }) => {
    const query = new URLSearchParams();
    Object.entries(params || {}).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") query.set(k, String(v));
    });
    return request<AntiCheatEvent[]>(`/api/v1/anti-cheat/events?${query.toString()}`);
  },

  getAuditLogs: (limit = 50) => request<AuditLog[]>(`/api/v1/audit-logs?limit=${limit}`),

  getAnalyticsOverview: () => request<AnalyticsOverview>("/api/v1/analytics/overview"),

  getAdminSystemOverview: () => request<AdminSystemOverview>("/api/v1/analytics/system-overview"),

  // ============================================================================
  // Admin User Management - Updated to /api/v1/admin/*
  // ============================================================================

  adminListUsers: (role?: UserRole) => {
    const query = role ? `?role=${role}` : "";
    return request<ManagedUser[]>(`/api/v1/admin/users${query}`);
  },

  adminCreateUser: (payload: { email: string; name: string; password: string; role: UserRole }) =>
    request<ManagedUser>("/api/v1/admin/users", { method: "POST", body: JSON.stringify(payload) }),

  adminLockUser: (id: string) => request<ManagedUser>(`/api/v1/admin/users/${id}/lock`, { method: "POST" }),

  adminUnlockUser: (id: string) => request<ManagedUser>(`/api/v1/admin/users/${id}/unlock`, { method: "POST" }),

  adminResetPassword: (id: string, new_password: string) =>
    request<ManagedUser>(`/api/v1/admin/users/${id}/reset-password`, {
      method: "POST",
      body: JSON.stringify({ new_password }),
    }),

  // ============================================================================
  // NEW: Admin Dashboard & Statistics - /api/v1/admin/*
  // ============================================================================

  getAdminDashboard: () => request<AdminDashboard>("/api/v1/admin/dashboard"),

  getAdminUserStats: () => request<AdminUserStatistics>("/api/v1/admin/stats/users"),

  getAdminQuestionStats: () => request<AdminQuestionStatistics>("/api/v1/admin/stats/questions"),

  getAdminExamStats: () => request<AdminExamStatistics>("/api/v1/admin/stats/exams"),

  getAdminDocumentStats: () => request<AdminDocumentStatistics>("/api/v1/admin/stats/documents"),

  getAdminSystemHealth: () => request<AdminSystemHealth>("/api/v1/admin/stats/system-health"),

  getTopTeachers: (limit = 10) => request<TopTeacher[]>(`/api/v1/admin/stats/top-teachers?limit=${limit}`),

  // NEW: Admin User Management (enhanced)
  getAdminUsers: (params?: {
    page?: number;
    page_size?: number;
    search?: string;
    role?: string;
    is_active?: boolean;
    sort_by?: string;
    sort_order?: string;
  }) => {
    const query = new URLSearchParams();
    if (params?.page) query.set("page", String(params.page));
    if (params?.page_size) query.set("page_size", String(params.page_size));
    if (params?.search) query.set("search", params.search);
    if (params?.role) query.set("role", params.role);
    if (params?.is_active !== undefined) query.set("is_active", String(params.is_active));
    if (params?.sort_by) query.set("sort_by", params.sort_by);
    if (params?.sort_order) query.set("sort_order", params.sort_order);
    return request<AdminUserListResponse>(`/api/v1/admin/users?${query.toString()}`);
  },

  getAdminUser: (id: string) => request<AdminManagedUser>(`/api/v1/admin/users/${id}`),

  createAdminUser: (payload: { email: string; password: string; full_name: string; role?: string }) =>
    request<AdminManagedUser>("/api/v1/admin/users", { method: "POST", body: JSON.stringify(payload) }),

  updateAdminUser: (id: string, payload: { email?: string; full_name?: string; role?: string; is_active?: boolean }) =>
    request<AdminManagedUser>(`/api/v1/admin/users/${id}`, { method: "PUT", body: JSON.stringify(payload) }),

  activateUser: (id: string) => request<{ message: string }>(`/api/v1/admin/users/${id}/activate`, { method: "POST" }),

  deactivateUser: (id: string) => request<{ message: string }>(`/api/v1/admin/users/${id}/deactivate`, { method: "POST" }),

  deleteAdminUser: (id: string, hard = false) =>
    request<{ message: string }>(`/api/v1/admin/users/${id}?hard=${hard}`, { method: "DELETE" }),

  bulkActivateUsers: (user_ids: string[]) =>
    request<{ message: string; updated_count: number }>("/api/v1/admin/users/bulk-activate", {
      method: "POST",
      body: JSON.stringify(user_ids),
    }),

  bulkDeactivateUsers: (user_ids: string[]) =>
    request<{ message: string; updated_count: number }>("/api/v1/admin/users/bulk-deactivate", {
      method: "POST",
      body: JSON.stringify(user_ids),
    }),

  getUserActivity: (id: string, limit = 50) =>
    request<{ user_id: string; activities: any[] }>(`/api/v1/admin/users/${id}/activity?limit=${limit}`),

  resetUserPassword: (id: string, new_password: string) =>
    request<{ message: string }>(`/api/v1/admin/users/${id}/reset-password`, {
      method: "POST",
      body: JSON.stringify({ new_password }),
    }),

  // ============================================================================
  // NEW: Document Libraries - /api/v1/documents/*
  // ============================================================================

  getDocumentLibraries: (params?: { skip?: number; limit?: number }) => {
    const query = new URLSearchParams();
    if (params?.skip) query.set("skip", String(params.skip));
    if (params?.limit) query.set("limit", String(params.limit));
    return request<DocumentLibrary[]>(`/api/v1/documents/libraries?${query.toString()}`);
  },

  getDocumentLibrary: (id: string) => request<DocumentLibrary>(`/api/v1/documents/libraries/${id}`),

  createDocumentLibrary: (payload: { name: string; description?: string }) =>
    request<DocumentLibrary>("/api/v1/documents/libraries", { method: "POST", body: JSON.stringify(payload) }),

  updateDocumentLibrary: (id: string, payload: { name?: string; description?: string }) =>
    request<DocumentLibrary>(`/api/v1/documents/libraries/${id}`, { method: "PUT", body: JSON.stringify(payload) }),

  deleteDocumentLibrary: (id: string) =>
    request<{ message: string }>(`/api/v1/documents/libraries/${id}`, { method: "DELETE" }),

  getDocumentFiles: (libraryId: string, params?: { skip?: number; limit?: number }) => {
    const query = new URLSearchParams();
    if (params?.skip) query.set("skip", String(params.skip));
    if (params?.limit) query.set("limit", String(params.limit));
    return request<DocumentFile[]>(`/api/v1/documents/libraries/${libraryId}/files?${query.toString()}`);
  },

  uploadDocumentFile: async (libraryId: string, file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    const token = getAuthToken();
    const res = await fetch(`/api/v1/documents/libraries/${libraryId}/files`, {
      method: "POST",
      headers: token ? { Authorization: `Bearer ${token}` } : {},
      body: formData,
    });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data.detail || "Không thể upload file");
    }
    return res.json() as Promise<DocumentFile>;
  },

  deleteDocumentFile: (libraryId: string, fileId: string) =>
    request<{ message: string }>(`/api/v1/documents/libraries/${libraryId}/files/${fileId}`, { method: "DELETE" }),

  queryDocumentLibrary: (libraryId: string, payload: { query: string; top_k?: number }) =>
    request<DocumentQueryResponse>(`/api/v1/documents/libraries/${libraryId}/query`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getDocumentLibraryStats: (libraryId: string) =>
    request<DocumentLibraryStats>(`/api/v1/documents/libraries/${libraryId}/stats`),

  // ============================================================================
  // NEW: Chat/Q&A Agent - /api/v1/chat/*
  // ============================================================================

  chatAsk: (payload: { message: string; library_id?: string }) =>
    request<ChatAnswerResponse>("/api/v1/chat/ask", { method: "POST", body: JSON.stringify(payload) }),

  getChatHistory: (params?: { skip?: number; limit?: number }) => {
    const query = new URLSearchParams();
    if (params?.skip) query.set("skip", String(params.skip));
    if (params?.limit) query.set("limit", String(params.limit));
    return request<{ messages: ChatMessage[]; total: number }>(`/api/v1/chat/history?${query.toString()}`);
  },

  clearChatHistory: () => request<{ message: string; deleted_count: number }>("/api/v1/chat/history", { method: "DELETE" }),

  getChatSuggestions: () => request<{ suggestions: string[] }>("/api/v1/chat/suggestions"),

  getQuickStats: () => request<QuickStats>("/api/v1/chat/quick-stats", { method: "POST" }),

  // ============================================================================
  // NEW: Questions - Bulk operations & Export
  // ============================================================================

  bulkDeleteQuestions: (question_ids: string[]) =>
    request<{ deleted_count: number; message: string }>("/api/v1/questions/bulk-delete", {
      method: "POST",
      body: JSON.stringify(question_ids),
    }),

  restoreQuestion: (id: string) => request<Question>(`/api/v1/questions/${id}/restore`, { method: "POST" }),

  exportQuestions: (question_ids: string[], format: QuestionExportFormat) =>
    fetchQuestionsExport(question_ids, format),

  exportQuestionsDocx: (question_ids: string[]) =>
    fetchQuestionsExport(question_ids, "docx"),

  // ============================================================================
  // NEW: Exams - Export DOCX
  // ============================================================================

  exportExamDocx: async (id: string, include_answers = true) => {
    const token = getAuthToken();
    const res = await fetch(`/api/v1/exams/${id}/export-docx?include_answers=${include_answers}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) throw new Error("Không thể xuất đề thi");
    return res.blob();
  },
};
