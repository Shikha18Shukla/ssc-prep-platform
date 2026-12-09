import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "@/hooks";
import { ApiError } from "@/services/api";
import { createTest, getTestAvailability } from "@/services/tests";
import type { TestSelection } from "@/services/tests";
import { getActiveExams, getExamSubjects, getSubjectSubcategories, getSubjectChapters, getSscMathsPractice } from "@/services/catalog";
import type { CatalogChapter, CatalogExam, CatalogSubject, CatalogSubcategory, PracticeLevel, QuestionCount, SscMathsCategoryPractice, SscMathsChapterPractice, SscMathsPractice, SscMathsPracticeTest } from "@/types";

const SECONDS_PER_QUESTION = 36;
const OTHER_EXAMS = ["Banking", "Railway", "Police"] as const;
const LEVELS: Array<{ id: PracticeLevel; title: string; description: string }> = [
  { id: "EASY", title: "Easy", description: "Concept building" },
  { id: "MEDIUM", title: "Medium", description: "Build consistency" },
  { id: "HARD", title: "Hard", description: "Challenge yourself" },
  { id: "PYQ", title: "Previous Year Questions", description: "Practice SSC PYQs" },
];

function errorMessage(error: unknown): string {
  if (error instanceof ApiError || error instanceof Error) return error.message;
  return "Something went wrong while loading the SSC practice options.";
}

const cardClass = "w-full rounded-lg border border-[#2D3436]/15 bg-white p-5 text-left transition hover:border-[#007BFF] hover:shadow-sm focus:outline-none focus-visible:ring-2 focus-visible:ring-[#007BFF] focus-visible:ring-offset-2";
const primaryButtonClass = "inline-flex min-h-11 items-center justify-center rounded-md bg-[#007BFF] px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-[#0069d9] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#007BFF] focus-visible:ring-offset-2 disabled:cursor-wait disabled:opacity-60";
const secondaryButtonClass = "inline-flex min-h-11 items-center justify-center rounded-md border border-[#2D3436]/25 bg-white px-5 py-2.5 text-sm font-semibold text-[#2D3436] transition hover:border-[#007BFF] hover:text-[#007BFF] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#007BFF] focus-visible:ring-offset-2";
const mathsModeLabels = { EASY: "Easy", MEDIUM: "Medium", HARD: "Hard", MIXED: "Mixed" } as const;
function durationLabel(seconds: number): string {
  const minutes = seconds / 60;
  return `${Number.isInteger(minutes) ? minutes : minutes.toFixed(1)} minutes`;
}

export default function SSCPage() {
  const { token } = useAuth();
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [exams, setExams] = useState<CatalogExam[]>([]);
  const [subjects, setSubjects] = useState<CatalogSubject[]>([]);
  const [subcategories, setSubcategories] = useState<CatalogSubcategory[]>([]);
  const [chapters, setChapters] = useState<CatalogChapter[]>([]);
  const [examId, setExamId] = useState<string | null>(null);
  const [subjectId, setSubjectId] = useState<string | null>(null);
  const [testType, setTestType] = useState<"CHAPTER_WISE" | "MISCELLANEOUS" | null>(null);
  const [subcategoryId, setSubcategoryId] = useState<string | null>(null);
  const [categoryChosen, setCategoryChosen] = useState(false);
  const [chapterId, setChapterId] = useState<string | null>(null);
  const [level, setLevel] = useState<PracticeLevel | null>(null);
  const [questionCount, setQuestionCount] = useState<QuestionCount | null>(null);
  const [availableCount, setAvailableCount] = useState<number | null>(null);
  const [availableCounts, setAvailableCounts] = useState<QuestionCount[]>([]);
  const [chaptersLoaded, setChaptersLoaded] = useState(false);
  const [chaptersError, setChaptersError] = useState("");
  const [subcategoriesError, setSubcategoriesError] = useState("");
  const [mathsPractice, setMathsPractice] = useState<SscMathsPractice | null>(null);
  const [mathsCategoryKey, setMathsCategoryKey] = useState<string | null>(null);
  const [mathsChapterKey, setMathsChapterKey] = useState<string | null>(null);
  const [mathsMode, setMathsMode] = useState<"EASY" | "MEDIUM" | "HARD" | "MIXED" | null>(null);
  const [mathsLoading, setMathsLoading] = useState(false);
  const [mathsError, setMathsError] = useState("");
  const [loading, setLoading] = useState({ exams: true, subjects: false, subcategories: false, chapters: false, availability: false, count: false, start: false });
  const [error, setError] = useState("");

  useEffect(() => {
    if (!token) { setError("Your session has expired. Please sign in again."); setLoading(v => ({ ...v, exams: false })); return; }
    let current = true;
    getActiveExams(token).then(items => current && setExams(items.filter(item => item.slug === "ssc"))).catch(e => current && setError(errorMessage(e))).finally(() => current && setLoading(v => ({ ...v, exams: false })));
    return () => { current = false; };
  }, [token]);

  useEffect(() => {
    if (!token || !examId) return;
    let current = true;
    setLoading(v => ({ ...v, subjects: true }));
    getExamSubjects(token, examId).then(items => current && setSubjects(items)).catch(e => current && setError(errorMessage(e))).finally(() => current && setLoading(v => ({ ...v, subjects: false })));
    return () => { current = false; };
  }, [token, examId]);

  useEffect(() => {
    if (!token || !subjectId) return;
    let current = true;
    setSubcategories([]);
    setSubcategoriesError("");
    setLoading(v => ({ ...v, subcategories: true }));
    getSubjectSubcategories(token, subjectId).then(items => current && setSubcategories(items)).catch(e => current && setSubcategoriesError(errorMessage(e))).finally(() => current && setLoading(v => ({ ...v, subcategories: false })));
    return () => { current = false; };
  }, [token, subjectId]);

  useEffect(() => {
    if (!token || !subjectId || testType !== "CHAPTER_WISE" || step !== 4) return;
    let current = true;
    setChapters([]);
    setChaptersLoaded(false);
    setChaptersError("");
    setLoading(v => ({ ...v, chapters: true }));
    getSubjectChapters(token, subjectId, subcategoryId ?? undefined).then(items => {
      if (!current) return;
      setChapters(items);
      setChaptersLoaded(true);
    }).catch(e => {
      if (current) setChaptersError(errorMessage(e));
    }).finally(() => current && setLoading(v => ({ ...v, chapters: false })));
    return () => { current = false; };
  }, [token, subjectId, testType, subcategoryId, step]);

  const selectedExam = exams.find(item => item.id === examId);
  const sscExam = exams.find(item => item.slug === "ssc");
  const selectedSubject = subjects.find(item => item.id === subjectId);
  const selectedChapter = chapters.find(item => item.id === chapterId);
  // English catalogue never shows the Introduction unit (hidden at API level too).
  const visibleChapters = selectedSubject?.slug === "english" ? chapters.filter(item => item.slug !== "introduction") : chapters;
  // Reasoning keeps Chapter-wise / Miscellaneous test types; no PYQ or source screen.
  const isReasoning = selectedSubject?.slug === "reasoning";
  const [reasoningAvailability, setReasoningAvailability] = useState<Record<number, { available: number; can: boolean }>>({});
  const selectedSubcategory = subcategories.find(item => item.id === subcategoryId);
  const isMaths = selectedSubject?.slug === "maths";
  const isEnglish = selectedSubject?.slug === "english";
  // GK/GS: seven subjects (subcategories) → chapters → three fixed sections.
  const isGk = selectedSubject?.slug === "gk-gs";
  const [englishAvailability, setEnglishAvailability] = useState<Record<number, { available: number; can: boolean }>>({});
  const [gkAvailability, setGkAvailability] = useState<Record<number, { available: number; can: boolean }>>({});
  const mathsCategory = mathsPractice?.categories.find(item => item.key === mathsCategoryKey) ?? null;
  const mathsChapter = mathsCategory?.chapters.find(item => item.key === mathsChapterKey) ?? null;
  const mathsDifficulty = mathsChapter?.difficulties.find(item => item.level === mathsMode) ?? null;

  useEffect(() => {
    if (!token || !subjectId || !isMaths) {
      setMathsPractice(null);
      setMathsCategoryKey(null);
      setMathsChapterKey(null);
      setMathsMode(null);
      return;
    }
    let current = true;
    setMathsLoading(true);
    setMathsError("");
    getSscMathsPractice(token, subjectId)
      .then(result => current && setMathsPractice(result))
      .catch(error => current && setMathsError(errorMessage(error)))
      .finally(() => current && setMathsLoading(false));
    return () => { current = false; };
  }, [token, subjectId, isMaths]);

  const ENGLISH_SECTIONS = [
    { part: 1, count: 20 },
    { part: 2, count: 30 },
    { part: 3, count: 40 },
  ] as const;

  const REASONING_SECTIONS = [
    { part: 1, count: 10 },
    { part: 2, count: 20 },
    { part: 3, count: 30 },
    { part: 4, count: 40 },
  ] as const;

  const GK_SECTIONS = [
    { part: 1, count: 20 },
    { part: 2, count: 30 },
    { part: 3, count: 40 },
  ] as const;
  const gkSectionFilter = (part: number) =>
    `ssc_gk_${selectedSubcategory?.slug.replace(/-/g, "_")}_${selectedChapter?.slug.replace(/-/g, "_")}_part_${part}`;

  useEffect(() => {
    if (!token || !examId || !subjectId || !isGk || !chapterId || !subcategoryId || step !== 5 || testType !== "CHAPTER_WISE") return;
    let current = true;
    const base = { exam_id: examId, subject_id: subjectId, test_type: "CHAPTER_WISE" as const, subcategory_id: subcategoryId, chapter_id: chapterId, difficulty: null };
    (async () => {
      const entries: Array<[number, { available: number; can: boolean }]> = [];
      for (const section of GK_SECTIONS) {
        try {
          const result = await getTestAvailability(token, { ...base, section_filter: gkSectionFilter(section.part), question_count: section.count });
          entries.push([section.part, { available: result.available_question_count, can: result.can_satisfy_request }]);
        } catch {
          entries.push([section.part, { available: 0, can: false }]);
        }
      }
      if (current) setGkAvailability(Object.fromEntries(entries));
    })();
    return () => { current = false; };
  }, [token, examId, subjectId, isGk, chapterId, subcategoryId, step, testType, selectedChapter?.slug, selectedSubcategory?.slug]);

  async function startGkSection(part: number, count: number) {
    if (!token || !examId || !subjectId || !chapterId || !subcategoryId || !selectedChapter || !selectedSubcategory) return;
    setLoading(v => ({ ...v, start: true })); setError("");
    try {
      const selectionForTest = {
        exam_id: examId, subject_id: subjectId, test_type: "CHAPTER_WISE" as const,
        subcategory_id: subcategoryId, chapter_id: chapterId, difficulty: null,
        section_filter: gkSectionFilter(part),
      };
      const availability = await getTestAvailability(token, { ...selectionForTest, question_count: count });
      if (!availability.can_satisfy_request) {
        setError(`This section needs ${count} eligible questions, but ${availability.available_question_count} are available right now.`);
        return;
      }
      const attempt = await createTest(token, { ...selectionForTest, question_count: count });
      navigate(`/tests/${attempt.id}`);
    } catch (e) { setError(errorMessage(e)); } finally { setLoading(v => ({ ...v, start: false })); }
  }

  useEffect(() => {
    if (!token || !examId || !subjectId || !isReasoning || !chapterId || step !== 5 || testType !== "CHAPTER_WISE") return;
    let current = true;
    const base = { exam_id: examId, subject_id: subjectId, test_type: "CHAPTER_WISE" as const, subcategory_id: null, chapter_id: chapterId, difficulty: null };
    (async () => {
      const entries: Array<[number, { available: number; can: boolean }]> = [];
      for (const section of REASONING_SECTIONS) {
        const filter = `ssc_reasoning_${selectedChapter?.slug.replace(/-/g, "_")}_part_${section.part}`;
        try {
          const result = await getTestAvailability(token, { ...base, section_filter: filter, question_count: section.count });
          entries.push([section.part, { available: result.available_question_count, can: result.can_satisfy_request }]);
        } catch {
          entries.push([section.part, { available: 0, can: false }]);
        }
      }
      if (current) setReasoningAvailability(Object.fromEntries(entries));
    })();
    return () => { current = false; };
  }, [token, examId, subjectId, isReasoning, chapterId, step, testType, selectedChapter?.slug]);

  async function startReasoningSection(part: number, count: number) {
    if (!token || !examId || !subjectId || !chapterId || !selectedChapter) return;
    setLoading(v => ({ ...v, start: true })); setError("");
    try {
      const selectionForTest = {
        exam_id: examId, subject_id: subjectId, test_type: "CHAPTER_WISE" as const,
        subcategory_id: null, chapter_id: chapterId, difficulty: null,
        section_filter: `ssc_reasoning_${selectedChapter.slug.replace(/-/g, "_")}_part_${part}`,
      };
      const availability = await getTestAvailability(token, { ...selectionForTest, question_count: count });
      if (!availability.can_satisfy_request) {
        setError(`This section needs ${count} verified questions, but ${availability.available_question_count} are available right now.`);
        return;
      }
      const attempt = await createTest(token, { ...selectionForTest, question_count: count });
      navigate(`/tests/${attempt.id}`);
    } catch (e) { setError(errorMessage(e)); } finally { setLoading(v => ({ ...v, start: false })); }
  }

  useEffect(() => {
    if (!token || !examId || !subjectId || !isEnglish || !chapterId || step !== 5 || testType !== "CHAPTER_WISE") return;
    let current = true;
    const base = { exam_id: examId, subject_id: subjectId, test_type: "CHAPTER_WISE" as const, subcategory_id: null, chapter_id: chapterId, difficulty: null };
    (async () => {
      const entries: Array<[number, { available: number; can: boolean }]> = [];
      for (const section of ENGLISH_SECTIONS) {
        const filter = `ssc_english_${selectedChapter?.slug.replace(/-/g, "_")}_part_${section.part}`;
        try {
          const result = await getTestAvailability(token, { ...base, section_filter: filter, question_count: section.count });
          entries.push([section.part, { available: result.available_question_count, can: result.can_satisfy_request }]);
        } catch {
          entries.push([section.part, { available: 0, can: false }]);
        }
      }
      if (current) setEnglishAvailability(Object.fromEntries(entries));
    })();
    return () => { current = false; };
  }, [token, examId, subjectId, isEnglish, chapterId, step, testType, selectedChapter?.slug]);

  async function startEnglishSection(part: number, count: number) {
    if (!token || !examId || !subjectId || !chapterId || !selectedChapter) return;
    setLoading(v => ({ ...v, start: true })); setError("");
    try {
      const selectionForTest = {
        exam_id: examId, subject_id: subjectId, test_type: "CHAPTER_WISE" as const,
        subcategory_id: null, chapter_id: chapterId, difficulty: null,
        section_filter: `ssc_english_${selectedChapter.slug.replace(/-/g, "_")}_part_${part}`,
      };
      const availability = await getTestAvailability(token, { ...selectionForTest, question_count: count });
      if (!availability.can_satisfy_request) {
        setError(`This section needs ${count} verified questions, but ${availability.available_question_count} are available right now.`);
        return;
      }
      const attempt = await createTest(token, { ...selectionForTest, question_count: count });
      navigate(`/tests/${attempt.id}`);
    } catch (e) { setError(errorMessage(e)); } finally { setLoading(v => ({ ...v, start: false })); }
  }

  function selection(count?: number): Omit<TestSelection, "question_count"> & { question_count?: number } {
    return { exam_id: examId!, subject_id: subjectId!, test_type: testType!, subcategory_id: testType === "CHAPTER_WISE" ? subcategoryId : null, chapter_id: testType === "CHAPTER_WISE" ? chapterId : null, difficulty: level, ...(count === undefined ? {} : { question_count: count }) };
  }

  useEffect(() => {
    if (step !== 6 || !token || !examId || !subjectId || !testType || (testType === "CHAPTER_WISE" && !chapterId)) return;
    let current = true;
    setLoading(value => ({ ...value, availability: true }));
    setAvailableCount(null);
    setAvailableCounts([]);
    setError("");
    getTestAvailability(token, {
      exam_id: examId,
      subject_id: subjectId,
      test_type: testType,
      subcategory_id: testType === "CHAPTER_WISE" ? subcategoryId : null,
      chapter_id: testType === "CHAPTER_WISE" ? chapterId : null,
      difficulty: level,
    }).then(result => {
      if (!current) return;
      setAvailableCount(result.available_question_count);
      setAvailableCounts(result.allowed_question_counts);
    }).catch(error => {
      if (current) setError(errorMessage(error));
    }).finally(() => current && setLoading(value => ({ ...value, availability: false })));
    return () => { current = false; };
  }, [step, token, examId, subjectId, testType, chapterId, subcategoryId, level]);

  function chooseExam(item: CatalogExam) {
    setExamId(item.id); setSubjectId(null); setTestType(null); setChapterId(null); setSubcategoryId(null); setLevel(null); setQuestionCount(null); setMathsPractice(null); setMathsCategoryKey(null); setMathsChapterKey(null); setMathsMode(null); setMathsError(""); setError(""); setStep(1);
  }
  function chooseSubject(item: CatalogSubject) {
    // English and Reasoning use the test-type screen. GK/GS goes straight to
    // its seven subjects (no category-selection step).
    const gk = item.slug === "gk-gs";
    setSubjectId(item.id); setTestType(gk ? "CHAPTER_WISE" : null); setChapterId(null); setSubcategoryId(null); setCategoryChosen(false); setLevel(null); setQuestionCount(null); setMathsCategoryKey(null); setMathsChapterKey(null); setMathsMode(null); setMathsError(""); setError(""); setStep(2);
  }
  function chooseGkSubject(id: string) {
    setSubcategoryId(id);
    setCategoryChosen(true);
    setChapterId(null);
    setChapters([]);
    setChaptersLoaded(false);
    setChaptersError("");
    setGkAvailability({});
    setError("");
    setStep(4);
  }
  function continueFromType() {
    if (!testType) return;
    setError(""); setLevel(null); setQuestionCount(null);
    setStep(testType === "CHAPTER_WISE" ? (isEnglish || isReasoning ? 4 : 3) : 6);
  }
  function chooseChapter(item: CatalogChapter) {
    setChapterId(item.id); setLevel(null); setQuestionCount(null); setAvailableCount(null); setAvailableCounts([]); setEnglishAvailability({}); setReasoningAvailability({}); setGkAvailability({}); setError(""); setStep(isEnglish || isReasoning || isGk ? 5 : 6);
  }
  function chooseCategory(id: string | null) {
    setSubcategoryId(id);
    setCategoryChosen(true);
    setChapterId(null);
    setChapters([]);
    setChaptersLoaded(false);
    setChaptersError("");
    setLoading(v => ({ ...v, chapters: true }));
    setStep(4);
  }
  function chooseMathsCategory(item: SscMathsCategoryPractice) {
    setMathsCategoryKey(item.key);
    setMathsChapterKey(null);
    setMathsMode(null);
    setMathsError("");
    setError("");
    setStep(3);
  }
  function chooseMathsChapter(item: SscMathsChapterPractice) {
    if (!item.chapter_id) {
      setMathsError("This chapter is not available in the question bank yet.");
      return;
    }
    setMathsChapterKey(item.key);
    setMathsMode(null);
    setMathsError("");
    setError("");
    setStep(4);
  }
  function chooseMathsMode(mode: "EASY" | "MEDIUM" | "HARD" | "MIXED") {
    setMathsMode(mode);
    setMathsError("");
    setError("");
    setStep(5);
  }
  async function startMathsTest(test: SscMathsPracticeTest) {
    if (!token || !examId || !subjectId || !mathsChapter || !mathsMode) return;
    const chapterId = mathsChapter.chapter_id;
    if (!chapterId) {
      setMathsError("This chapter is not available in the question bank yet.");
      return;
    }
    const difficulty = mathsMode === "MIXED" ? null : mathsMode;
    setLoading(v => ({ ...v, start: true }));
    setMathsError("");
    setError("");
    try {
      const selection = {
        exam_id: examId,
        subject_id: subjectId,
        test_type: "CHAPTER_WISE" as const,
        subcategory_id: mathsCategory?.subcategory_id ?? null,
        chapter_id: chapterId,
        difficulty,
        section_filter: test.section_filter,
      };
      const availability = await getTestAvailability(token, { ...selection, question_count: test.target_count });
      if (!availability.can_satisfy_request) {
        setMathsError(`This test needs ${test.target_count} verified questions, but ${availability.available_question_count} are available right now.`);
        return;
      }
      const attempt = await createTest(token, { ...selection, question_count: test.target_count });
      navigate(`/tests/${attempt.id}`);
    } catch (e) {
      setMathsError(errorMessage(e));
    } finally {
      setLoading(v => ({ ...v, start: false }));
    }
  }
  async function chooseCount(count: QuestionCount) {
    if (!token || !examId || !subjectId || !testType || (testType === "CHAPTER_WISE" && !chapterId)) return;
    setLoading(v => ({ ...v, count: true })); setError("");
    try {
      const result = await getTestAvailability(token, selection(count));
      setAvailableCount(result.available_question_count);
      if (!result.can_satisfy_request) {
        setError(`Only ${result.available_question_count} eligible questions are available for this selection. Choose another option or a smaller question count.`);
        return;
      }
      setQuestionCount(count); setStep(7);
    } catch (e) { setError(errorMessage(e)); }
    finally { setLoading(v => ({ ...v, count: false })); }
  }
  async function startTest() {
    if (!token || !examId || !subjectId || !testType || !questionCount || (testType === "CHAPTER_WISE" && !chapterId)) return;
    setLoading(v => ({ ...v, start: true })); setError("");
    try { const attempt = await createTest(token, { ...selection(questionCount), question_count: questionCount }); navigate(`/tests/${attempt.id}`); }
    catch (e) { setError(errorMessage(e)); }
    finally { setLoading(v => ({ ...v, start: false })); }
  }

  function back() {
    if (isMaths) {
      setError("");
      setMathsError("");
      if (step === 5) { setMathsMode(null); setStep(4); }
      else if (step === 4) { setMathsChapterKey(null); setMathsMode(null); setStep(3); }
      else if (step === 3) { setMathsCategoryKey(null); setMathsChapterKey(null); setMathsMode(null); setStep(2); }
      else if (step > 0) setStep(step - 1);
      return;
    }
    if (isGk) {
      if (step === 5) setStep(4);
      else if (step === 4) setStep(2);
      else if (step === 2) setStep(1);
      else if (step > 0) setStep(step - 1);
      setError("");
      return;
    }
    if (isEnglish || isReasoning) {
      if (step === 7) setStep(6);
      else if (step === 6) setStep(2);
      else if (step === 5) setStep(4);
      else if (step === 4) setStep(2);
      else if (step === 2) setStep(1);
      else if (step > 0) setStep(step - 1);
      setError("");
      return;
    }
    if (step === 7) setStep(6);
    else if (step === 6) setStep(testType === "CHAPTER_WISE" ? 4 : 2);
    else if (step === 5) setStep(testType === "CHAPTER_WISE" ? 4 : 2);
    else if (step === 4) setStep(3);
    else if (step === 3) setStep(2);
    else if (step > 0) setStep(step - 1);
    setError("");
  }

  const steps: Array<{ step: number; label: string }> = isMaths ? [
    { step: 0, label: "Exam" }, { step: 1, label: "Subject" }, { step: 2, label: "Category" },
    { step: 3, label: "Chapter" }, { step: 4, label: "Difficulty" }, { step: 5, label: "Test" },
  ] : isGk ? [
    { step: 0, label: "Exam" }, { step: 1, label: "Subject" }, { step: 2, label: "GK Subject" },
    { step: 4, label: "Chapter" }, { step: 5, label: "Sections" },
  ] : isEnglish || isReasoning ? [
    { step: 0, label: "Exam" }, { step: 1, label: "Subject" }, { step: 2, label: "Test type" },
    ...(testType === "CHAPTER_WISE"
      ? [{ step: 4, label: "Chapter" }, { step: 5, label: "Sections" }]
      : [{ step: 6, label: "Questions" }, { step: 7, label: "Summary" }]),
  ] : [
    { step: 0, label: "Exam" }, { step: 1, label: "Subject" }, { step: 2, label: "Test type" },
    ...(testType === "CHAPTER_WISE" ? [{ step: 3, label: "Category" }, { step: 4, label: "Chapter" }] : []),
    { step: 6, label: "Questions" }, { step: 7, label: "Summary" },
  ];
  const activeProgress = steps.findIndex(item => item.step === step);
  const durationSeconds = (questionCount ?? 0) * SECONDS_PER_QUESTION;

  return <main className="mx-auto max-w-4xl bg-[#F8F9FA] text-[#2D3436]">
    <div className="rounded-lg border border-[#2D3436]/10 bg-white p-5 shadow-sm sm:p-8">
      <header className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div><p className="text-sm font-semibold uppercase tracking-wide text-[#007BFF]">{step === 0 ? "Practice" : "SSC Practice"}</p><h1 className="mt-1 text-2xl font-bold sm:text-3xl">{step === 0 ? "Choose an exam" : isMaths ? (step === 2 ? "Choose a Maths category" : step === 3 ? "Choose a chapter" : step === 4 ? "Choose a difficulty" : step === 5 ? (mathsMode === "MIXED" ? "Choose a mixed test" : `${mathsMode ? mathsModeLabels[mathsMode] : ""} sections`) : "Set up your practice") : "Set up your practice"}</h1><p className="mt-2 text-sm text-[#2D3436]/70">{step === 0 ? "Choose the exam you are preparing for." : isMaths ? "Choose a category, chapter, difficulty, and a fixed section or mixed test." : "Choose a subject, test type, and question count."}</p></div>
        <Link to="/dashboard" className={secondaryButtonClass}>Back to Dashboard</Link>
      </header>
      <ol aria-label="Practice setup progress" className={`mt-7 grid gap-2 ${isMaths ? "grid-cols-2 sm:grid-cols-6" : "grid-cols-3 sm:grid-cols-4 lg:grid-cols-8"}`}>{steps.map(({ label }, index) => <li key={label} aria-current={activeProgress === index ? "step" : undefined} className={`rounded-md px-2 py-2 text-center text-xs font-semibold sm:text-sm ${activeProgress === index ? "bg-[#007BFF] text-white" : index < activeProgress ? "bg-[#28C76F]/15 text-[#197a45]" : "bg-[#F8F9FA] text-[#2D3436]/55"}`}><span className="mr-1">{index + 1}.</span>{label}</li>)}</ol>
      <div className="mt-8" aria-live="polite">
        {step > 0 && (isMaths ? step <= 5 : step < 7) && <button type="button" onClick={back} className={`${secondaryButtonClass} mb-5`}>{isMaths ? "← Back" : step === 4 && !isReasoning && !isEnglish && !isGk ? "← Back to categories" : "← Back"}</button>}
        {!isMaths && error && (step === 1 || step === 3) && <p role="alert" className="mb-5 rounded-md bg-red-50 p-4 text-sm text-red-800">{error}</p>}
        {isMaths && (error || mathsError) && <p role="alert" className="mb-5 rounded-md bg-red-50 p-4 text-sm text-red-800">{mathsError || error}</p>}
        {step === 0 && <section aria-labelledby="exam-heading"><h2 id="exam-heading" className="text-xl font-bold">Choose an exam</h2>{loading.exams && <p role="status" className="mt-2 text-sm text-gray-600">Loading SSC practice…</p>}{error && <p role="alert" className="mt-2 text-sm text-red-700">{error}</p>}<div className="mt-4 grid gap-3 sm:grid-cols-2"><button type="button" disabled={!sscExam || loading.exams} onClick={() => sscExam && chooseExam(sscExam)} className={`${cardClass} disabled:cursor-wait disabled:opacity-60`}><span className="text-lg font-bold">SSC</span><span className="mt-1 block text-sm text-[#2D3436]/70">{sscExam?.description || "Staff Selection Commission examinations"}</span></button>{OTHER_EXAMS.map(name => name === "Banking" ? <button key={name} type="button" onClick={() => navigate("/banking")} className={cardClass}><span className="text-lg font-bold">Banking</span><span className="mt-1 block text-sm text-[#2D3436]/70">Banking PO and Clerk exams</span></button> : <div key={name} aria-disabled="true" className="rounded-lg border border-dashed border-[#2D3436]/20 bg-white/60 p-5 text-[#2D3436]/55"><span className="text-lg font-bold">{name}</span><span className="mt-1 block text-sm">Coming Soon</span></div>)}</div></section>}
        {step === 1 && <section aria-labelledby="subject-heading"><h2 id="subject-heading" className="text-xl font-bold">Choose a subject</h2><p className="mt-1 text-sm text-gray-600">{selectedExam?.name}</p>{loading.subjects ? <p role="status" className="mt-4">Loading subjects…</p> : <div className="mt-4 grid gap-3 sm:grid-cols-2">{subjects.map(item => <button key={item.id} type="button" onClick={() => chooseSubject(item)} className={cardClass}><span className="text-lg font-bold">{item.name}</span>{item.description && <span className="mt-1 block text-sm text-gray-600">{item.description}</span>}</button>)}</div>}</section>}
        {step === 2 && isMaths && <section aria-labelledby="maths-category-heading">
          <h2 id="maths-category-heading" className="text-xl font-bold">Choose a Maths category</h2>
          <p className="mt-1 text-sm text-gray-600">Arithmetic Maths and Advanced Maths have separate chapters, questions and progress.</p>
          {mathsLoading ? <p role="status" className="mt-4 text-sm text-gray-600">Loading SSC Maths practice…</p> : mathsPractice ? <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {mathsPractice.categories.map(category => <button key={category.key} type="button" disabled={!category.chapter_count} onClick={() => chooseMathsCategory(category)} className={`${cardClass} disabled:cursor-not-allowed disabled:opacity-60`}>
              <span className="text-lg font-bold">{category.name}</span>
              <span className="mt-1 block text-sm text-[#2D3436]/70">{category.chapter_count} chapters · {category.total_question_count} questions</span>
              <span className="mt-2 block text-xs font-semibold uppercase tracking-wide text-[#007BFF]">{category.chapters.reduce((total, chapter) => total + chapter.mixed_tests.filter(test => test.can_start).length, 0)} mixed tests ready</span>
            </button>)}
          </div> : null}
        </section>}
        {step === 3 && isMaths && mathsCategory && <section aria-labelledby="maths-chapter-heading">
          <h2 id="maths-chapter-heading" className="text-xl font-bold">{mathsCategory.name} chapters</h2>
          <p className="mt-1 text-sm text-gray-600">{mathsCategory.chapter_count} chapters · Easy, Medium and Hard sections plus 10 mixed tests</p>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {mathsCategory.chapters.map((chapter, index) => <button key={chapter.key} type="button" disabled={!chapter.chapter_id} onClick={() => chooseMathsChapter(chapter)} className={`${cardClass} disabled:cursor-not-allowed disabled:opacity-60`}>
              <span className="text-lg font-bold">{index + 1}. {chapter.name}</span>
              <span className="mt-1 block text-sm text-[#2D3436]/70">{chapter.chapter_id ? `${chapter.total_question_count} questions · ${chapter.mixed_tests.filter(test => test.can_start).length} of ${chapter.mixed_tests.length} mixed tests ready` : "Question bank coming soon"}</span>
            </button>)}
          </div>
        </section>}
        {step === 2 && isGk && <section aria-labelledby="gk-subject-heading">
          <h2 id="gk-subject-heading" className="text-xl font-bold">Choose a subject</h2>
          <p className="mt-1 text-sm text-gray-600">GK / GS · 3 fixed sections per chapter · questions are being added gradually</p>
          {loading.subcategories ? <p role="status" className="mt-4 text-sm text-gray-600">Loading subjects…</p> : subcategoriesError ? <p role="alert" className="mt-4 rounded-md bg-red-50 p-4 text-sm text-red-800">Unable to load subjects: {subcategoriesError}</p> : <div className="mt-4 grid gap-3 sm:grid-cols-2">{subcategories.map(item => <button key={item.id} type="button" onClick={() => chooseGkSubject(item.id)} className={cardClass}><span className="text-lg font-bold">{item.name}</span><span className="mt-1 block text-sm text-gray-600">Browse chapters and their three fixed sections</span></button>)}</div>}
        </section>}
        {step === 2 && !isMaths && !isGk && <section aria-labelledby="type-heading"><h2 id="type-heading" className="text-xl font-bold">Choose a test type</h2><p className="mt-1 text-sm text-gray-600">{selectedSubject?.name}</p><div className="mt-4 grid gap-3 sm:grid-cols-2">{(["CHAPTER_WISE", "MISCELLANEOUS"] as const).map(type => { const selected = testType === type; return <button key={type} type="button" aria-pressed={selected} onClick={() => setTestType(type)} className={`${cardClass} ${selected ? "border-[#007BFF] bg-blue-50 ring-2 ring-[#007BFF]/30" : ""}`}><span className="text-lg font-bold">{type === "CHAPTER_WISE" ? "Chapter-wise Test" : "Miscellaneous Test"}</span><span className="mt-2 block text-sm text-[#2D3436]/70">{type === "CHAPTER_WISE" ? "Practice questions from one selected chapter." : "Practice questions randomly drawn across this subject’s chapters."}</span><span className="mt-3 block text-sm font-semibold text-[#007BFF]">{selected ? "Selected" : "Select test type"}</span></button>; })}</div><button type="button" disabled={!testType} onClick={continueFromType} className={`${primaryButtonClass} mt-5`}>Continue</button></section>}
        {step === 4 && isMaths && mathsChapter && <section aria-labelledby="maths-level-heading">
          <h2 id="maths-level-heading" className="text-xl font-bold">Choose a difficulty</h2>
          <p className="mt-1 text-sm text-gray-600">{mathsCategory?.name} · {mathsChapter.name} · {mathsChapter.total_question_count} eligible questions</p>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {mathsChapter.difficulties.map(difficulty => <button key={difficulty.level} type="button" onClick={() => chooseMathsMode(difficulty.level)} className={cardClass}>
              <span className="text-lg font-bold">{difficulty.label}</span>
              <span className="mt-1 block text-sm text-[#2D3436]/70">{difficulty.available_question_count} questions · 4 sections</span>
              <span className="mt-2 block text-xs font-semibold uppercase tracking-wide text-[#007BFF]">{difficulty.sections.filter(section => section.can_start).length} of 4 sections ready</span>
            </button>)}
            <button type="button" onClick={() => chooseMathsMode("MIXED")} className={cardClass}>
              <span className="text-lg font-bold">Mixed Tests</span>
              <span className="mt-1 block text-sm text-[#2D3436]/70">10 tests · 30 questions each</span>
              <span className="mt-1 block text-xs text-[#2D3436]/60">10 Easy · 10 Medium · 10 Hard</span>
              <span className="mt-2 block text-xs font-semibold uppercase tracking-wide text-[#007BFF]">{mathsChapter.mixed_tests.filter(test => test.can_start).length} of 10 tests ready</span>
            </button>
          </div>
        </section>}
        {step === 3 && testType === "CHAPTER_WISE" && !isReasoning && !isEnglish && !isGk && <section aria-labelledby="category-heading"><h2 id="category-heading" className="text-xl font-bold">Choose a category</h2><p className="mt-1 text-sm text-gray-600">{selectedSubject?.name}</p><nav aria-label={`${selectedSubject?.name ?? "Subject"} categories`} className="mt-4 max-w-lg"><div className="flex flex-col gap-2"><button type="button" aria-pressed={categoryChosen && subcategoryId === null} onClick={() => chooseCategory(null)} className={`${secondaryButtonClass} w-full justify-start text-left ${categoryChosen && subcategoryId === null ? "border-[#007BFF] bg-blue-50 text-[#007BFF]" : ""}`}>All categories</button>{subcategories.map(item => <button key={item.id} type="button" aria-pressed={categoryChosen && subcategoryId === item.id} onClick={() => chooseCategory(item.id)} className={`${secondaryButtonClass} w-full justify-start text-left ${categoryChosen && subcategoryId === item.id ? "border-[#007BFF] bg-blue-50 text-[#007BFF]" : ""}`}>{item.name}</button>)}</div>{loading.subcategories && <p role="status" className="mt-3 text-sm text-gray-600">Loading categories…</p>}{subcategoriesError && <p role="alert" className="mt-3 rounded-md bg-red-50 p-3 text-sm text-red-800">Unable to load categories: {subcategoriesError}</p>}{!loading.subcategories && !subcategoriesError && subcategories.length === 0 && <p className="mt-3 text-sm text-gray-600">No categories are configured for this subject. Choose All categories to browse its chapters.</p>}</nav></section>}
        {step === 5 && isMaths && mathsChapter && mathsMode && <section aria-labelledby="maths-test-heading">
          <h2 id="maths-test-heading" className="text-xl font-bold">{mathsMode === "MIXED" ? "Mixed tests" : `${mathsModeLabels[mathsMode]} sections`}</h2>
          <p className="mt-1 text-sm text-gray-600">{mathsChapter.name} · {mathsMode === "MIXED" ? "Each test has 10 Easy, 10 Medium and 10 Hard questions." : "Each section is a fixed-length practice test."}</p>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            {(mathsMode === "MIXED" ? mathsChapter.mixed_tests : mathsDifficulty?.sections ?? []).map(test => <div key={test.section_filter} className="flex h-full flex-col rounded-lg border border-[#2D3436]/15 bg-white p-5">
              <h3 className="font-semibold text-sm uppercase text-[#007BFF]">{mathsMode === "MIXED" ? `Mixed Test ${test.number}` : `Section ${test.number}`}</h3>
              <p className="mt-1 text-sm text-[#2D3436]/70">{test.target_count} Questions · {durationLabel(test.duration_seconds)}</p>
              {mathsMode === "MIXED" && <p className="mt-1 text-xs font-semibold uppercase tracking-wide text-gray-500">10 Easy · 10 Medium · 10 Hard</p>}
              <p className={`mt-2 text-sm font-semibold ${test.can_start ? "text-[#197a45]" : "text-[#8a4b00]"}`}>{test.available_count} of {test.target_count} questions ready</p>
              <button type="button" className={`${primaryButtonClass} mt-3`} disabled={!test.can_start || loading.start} onClick={() => void startMathsTest(test)}>{loading.start ? "Starting…" : test.can_start ? "Start Test" : "Not enough questions"}</button>
            </div>)}
          </div>
        </section>}
        {step === 4 && testType === "CHAPTER_WISE" && <section aria-labelledby="chapter-heading"><h2 id="chapter-heading" className="text-xl font-bold">Choose a chapter</h2><p className="mt-1 text-sm text-gray-600">{selectedSubject?.name}{categoryChosen ? ` · ${selectedSubcategory?.name ?? "All categories"}` : ""}{isGk ? " · 20/30/40 questions per chapter (questions being added)" : ""}</p><div aria-live="polite" className="mt-4">{loading.chapters || (!chaptersLoaded && !chaptersError) ? <p role="status" className="text-sm text-gray-600">Loading chapters…</p> : chaptersError ? <p role="alert" className="rounded-md bg-red-50 p-4 text-sm text-red-800">Unable to load chapters: {chaptersError}</p> : visibleChapters.length ? <div className="grid gap-3 sm:grid-cols-2">{visibleChapters.map(item => <button key={item.id} type="button" onClick={() => chooseChapter(item)} className={cardClass}><span className="text-lg font-bold">{item.name}</span>{item.description && <span className="mt-1 block text-sm text-gray-600">{item.description}</span>}</button>)}</div> : <p role="status" className="rounded-md bg-orange-50 p-4 text-sm">No chapters are available for the selected category.</p>}</div></section>}
        {step === 5 && isEnglish && testType === "CHAPTER_WISE" && <section aria-labelledby="english-section-heading">
          <h2 id="english-section-heading" className="text-xl font-bold">Choose a section</h2>
          <p className="mt-1 text-sm text-gray-600">{selectedChapter?.name ?? ""} · 36 seconds per question</p>
          {error && <p role="alert" className="mt-3 rounded-md bg-red-50 p-3 text-sm text-red-800">{error}</p>}
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            {ENGLISH_SECTIONS.map(section => {
              const availability = englishAvailability[section.part];
              const canStart = Boolean(availability?.can);
              return <div key={section.part} className="flex h-full flex-col rounded-lg border border-[#2D3436]/15 bg-white p-5">
                <h3 className="font-semibold text-sm uppercase text-[#007BFF]">Section {section.part}</h3>
                <p className="mt-1 text-sm text-[#2D3436]/70">{section.count} Questions · {section.count * SECONDS_PER_QUESTION / 60} minutes</p>
                <p className={`mt-2 text-sm font-semibold ${canStart ? "text-[#197a45]" : "text-[#8a4b00]"}`}>{availability ? `${availability.available} of ${section.count} questions ready` : "Checking availability…"}</p>
                <button type="button" className={`${primaryButtonClass} mt-3`} disabled={!canStart || loading.start} onClick={() => void startEnglishSection(section.part, section.count)}>{loading.start ? "Starting…" : canStart ? "Start Test" : "Not enough questions"}</button>
              </div>;
            })}
          </div>
        </section>}
        {step === 5 && isReasoning && testType === "CHAPTER_WISE" && <section aria-labelledby="reasoning-section-heading">
          <h2 id="reasoning-section-heading" className="text-xl font-bold">Choose a section</h2>
          <p className="mt-1 text-sm text-gray-600">{selectedChapter?.name ?? ""} · 36 seconds per question</p>
          {error && <p role="alert" className="mt-3 rounded-md bg-red-50 p-3 text-sm text-red-800">{error}</p>}
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            {REASONING_SECTIONS.map(section => {
              const availability = reasoningAvailability[section.part];
              const canStart = Boolean(availability?.can);
              return <div key={section.part} className="flex h-full flex-col rounded-lg border border-[#2D3436]/15 bg-white p-5">
                <h3 className="font-semibold text-sm uppercase text-[#007BFF]">Section {section.part}</h3>
                <p className="mt-1 text-sm text-[#2D3436]/70">{section.count} Questions · {section.count * SECONDS_PER_QUESTION / 60} minutes</p>
                <p className={`mt-2 text-sm font-semibold ${canStart ? "text-[#197a45]" : "text-[#8a4b00]"}`}>{availability ? `${availability.available} of ${section.count} questions ready` : "Checking availability…"}</p>
                <button type="button" className={`${primaryButtonClass} mt-3`} disabled={!canStart || loading.start} onClick={() => void startReasoningSection(section.part, section.count)}>{loading.start ? "Starting…" : canStart ? "Start Test" : "Not enough questions"}</button>
              </div>;
            })}
          </div>
        </section>}
        {step === 5 && isGk && testType === "CHAPTER_WISE" && <section aria-labelledby="gk-section-heading">
          <h2 id="gk-section-heading" className="text-xl font-bold">Choose a section</h2>
          <p className="mt-1 text-sm text-gray-600">{selectedSubcategory?.name ?? ""} · {selectedChapter?.name ?? ""} · 36 seconds per question</p>
          {error && <p role="alert" className="mt-3 rounded-md bg-red-50 p-3 text-sm text-red-800">{error}</p>}
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            {GK_SECTIONS.map(section => {
              const availability = gkAvailability[section.part];
              const canStart = Boolean(availability?.can);
              const ready = availability && availability.available > 0;
              return <div key={section.part} className="flex h-full flex-col rounded-lg border border-[#2D3436]/15 bg-white p-5">
                <h3 className="font-semibold text-sm uppercase text-[#007BFF]">Section {section.part}</h3>
                <p className="mt-1 text-sm text-[#2D3436]/70">{section.count} Questions · {section.count * SECONDS_PER_QUESTION / 60} minutes</p>
                <p className={`mt-2 text-sm font-semibold ${canStart ? "text-[#197a45]" : "text-[#8a4b00]"}`}>{availability ? canStart ? `${availability.available} of ${section.count} questions ready` : ready ? `Questions being added · ${availability.available} of ${section.count} eligible questions` : "Not available yet · Questions being added" : "Checking availability…"}</p>
                <button type="button" className={`${primaryButtonClass} mt-3`} disabled={!canStart || loading.start} onClick={() => void startGkSection(section.part, section.count)}>{loading.start ? "Starting…" : canStart ? "Start Test" : "Not available yet"}</button>
              </div>;
            })}
          </div>
        </section>}
        {step === 6 && <section aria-labelledby="count-heading"><h2 id="count-heading" className="text-xl font-bold">Choose question count</h2><p className="mt-1 text-sm text-gray-600">{level ? LEVELS.find(item => item.id === level)?.title : "All difficulty levels"} · 36 seconds per question</p>{!isReasoning && !isEnglish && !isGk && <fieldset className="mt-4"><legend className="text-sm font-semibold">Question set</legend><div className="mt-2 flex flex-wrap gap-2"><button type="button" aria-pressed={!level} onClick={() => { setLevel(null); setAvailableCount(null); setAvailableCounts([]); }} className={`${secondaryButtonClass} ${!level ? "border-[#007BFF] text-[#007BFF]" : ""}`}>Standard questions</button><button type="button" aria-pressed={level === "PYQ"} onClick={() => { setLevel("PYQ"); setAvailableCount(null); setAvailableCounts([]); }} className={`${secondaryButtonClass} ${level === "PYQ" ? "border-[#007BFF] text-[#007BFF]" : ""}`}>Previous Year Questions (PYQ)</button></div></fieldset>}{loading.availability ? <p role="status" className="mt-4 text-sm">Checking eligible questions…</p> : availableCount !== null && <p className="mt-4 text-sm text-gray-600">{availableCount} eligible active questions available.</p>}{!loading.availability && availableCounts.length === 0 && availableCount === 0 && <p role="status" className="mt-4 rounded-md bg-orange-50 p-4 text-sm text-orange-900">No eligible verified questions are available for this selection yet. More verified questions are needed before a test can start.</p>}<div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">{availableCounts.map(count => <button key={count} type="button" disabled={loading.count || loading.availability} onClick={() => void chooseCount(count)} className={`${cardClass} text-center disabled:opacity-50`}><span className="block text-2xl font-bold">{count}</span><span className="mt-1 block text-sm text-gray-600">{count * SECONDS_PER_QUESTION / 60} minutes</span></button>)}</div>{loading.count && <p role="status" className="mt-3 text-sm">Confirming question availability…</p>}{error && <p role="alert" className="mt-3 rounded-md bg-red-50 p-3 text-sm text-red-800">{error}</p>}</section>}
        {step === 7 && <section aria-labelledby="summary-heading"><h2 id="summary-heading" className="text-xl font-bold">Review your selection</h2><dl className="mt-4 grid gap-3 sm:grid-cols-2">{[["Exam", selectedExam?.name], ["Subject", selectedSubject?.name], ["Test type", testType === "CHAPTER_WISE" ? "Chapter-wise" : "Miscellaneous"], ...(selectedSubcategory && testType === "CHAPTER_WISE" ? [["Category", selectedSubcategory.name] as [string, string]] : []), ...(selectedChapter ? [["Chapter", selectedChapter.name] as [string, string]] : []), ["Question set", level ? LEVELS.find(item => item.id === level)?.title : "Standard questions"], ["Question count", questionCount ? `${questionCount} questions` : ""], ["Duration", `${durationSeconds / 60} minutes (${durationSeconds} seconds)`]].map(([label, value]) => <div key={label} className="rounded-md bg-[#F8F9FA] p-4"><dt className="text-xs font-semibold uppercase tracking-wide text-gray-500">{label}</dt><dd className="mt-1 font-semibold">{value}</dd></div>)}</dl>{error && <p role="alert" className="mt-4 rounded-md bg-red-50 p-4 text-sm text-red-800">{error}</p>}<div className="mt-5 flex flex-col gap-3 sm:flex-row"><button type="button" onClick={() => setStep(6)} className={secondaryButtonClass}>← Change question count</button><button type="button" disabled={loading.start} onClick={() => void startTest()} className={primaryButtonClass}>{loading.start ? "Creating test…" : "Start Test"}</button></div></section>}
      </div>
    </div>
  </main>;
}
