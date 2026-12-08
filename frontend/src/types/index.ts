/**
 * Shared TypeScript type definitions.
 */

/** User entity returned from authentication endpoints. */
export interface User {
  id: string;
  email: string;
  full_name: string | null;
  is_active: boolean;
  is_admin: boolean;
  has_password: boolean;
  created_at: string;
}

/** Authentication token response from POST /api/auth/login. */
export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

/** Supported exam categories. */
export type ExamCategory = "ssc" | "railway" | "banking" | "police";

/** SSC subjects. */
export type SSCSubject = "gk-gs" | "maths" | "english" | "reasoning";

/** Question difficulty levels. */
export type Difficulty = "easy" | "medium" | "hard" | "pyq";

/** Supported test lengths, including short tests when a verified pool is smaller than ten. */
export type QuestionCount = number;

/** Practice mode selected for question availability checks. */
export type PracticeLevel = "EASY" | "MEDIUM" | "HARD" | "PYQ";

/** Database-backed exam catalog records. */
export interface CatalogExam {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  is_active: boolean;
}

export interface CatalogSubject {
  id: string;
  exam_id: string;
  name: string;
  slug: string;
  description: string | null;
  display_order: number;
  is_active: boolean;
}

export interface CatalogSubcategory {
  id: string;
  subject_id: string;
  name: string;
  slug: string;
  description: string | null;
  display_order: number;
  is_active: boolean;
}

export interface CatalogChapter {
  id: string;
  subject_id: string;
  subcategory_id: string | null;
  name: string;
  slug: string;
  description: string | null;
  display_order: number;
  is_active: boolean;
}

export interface ChapterAvailability {
  chapter_id: string;
  level: PracticeLevel;
  available_question_count: number;
  allowed_question_counts: number[];
  requested_question_count: number | null;
  can_satisfy_request: boolean | null;
}

export interface SscMathsPracticeTest {
  number: number;
  target_count: number;
  available_count: number;
  duration_seconds: number;
  can_start: boolean;
  section_filter: string;
}

export interface SscMathsDifficulty {
  level: "EASY" | "MEDIUM" | "HARD";
  label: string;
  available_question_count: number;
  sections: SscMathsPracticeTest[];
}

export interface SscMathsChapterPractice {
  key: string;
  name: string;
  chapter_id: string | null;
  chapter_slugs: string[];
  total_question_count: number;
  difficulties: SscMathsDifficulty[];
  mixed_tests: SscMathsPracticeTest[];
}

export interface SscMathsCategoryPractice {
  key: string;
  name: string;
  slug: string;
  subcategory_id: string | null;
  chapter_count: number;
  total_question_count: number;
  chapters: SscMathsChapterPractice[];
}

export interface SscMathsPractice {
  subject_id: string;
  seconds_per_question: number;
  section_sizes: number[];
  mixed_test_count: number;
  categories: SscMathsCategoryPractice[];
}

/** Seconds allocated per question. */
export const SECONDS_PER_QUESTION = 36 as const;

/** Exam category metadata for display. */
export interface ExamCategoryInfo {
  id: ExamCategory;
  label: string;
  available: boolean;
}

/** Subject metadata for display. */
export interface SubjectInfo {
  id: SSCSubject;
  label: string;
}

/** Difficulty level metadata for display. */
export interface DifficultyInfo {
  id: Difficulty;
  label: string;
  description: string;
}
