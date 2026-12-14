import { useState } from "react";
import { CheckCircle2, XCircle, RefreshCw, ChevronRight } from "lucide-react";
import { trpc } from "@/lib/trpc";
import { toast } from "sonner";

interface QuizQuestion {
  question: string;
  options: string[];
  answer: number;
  explanation: string;
}

interface QuizProps {
  stageId: number;
  chapterId: string;
  chapterTitle: string;
}

export function Quiz({ stageId, chapterId, chapterTitle }: QuizProps) {
  const [started, setStarted] = useState(false);
  const [questions, setQuestions] = useState<QuizQuestion[]>([]);
  const [current, setCurrent] = useState(0);
  const [selected, setSelected] = useState<number | null>(null);
  const [showResult, setShowResult] = useState(false);
  const [score, setScore] = useState(0);
  const [answers, setAnswers] = useState<number[]>([]);

  const generateMutation = trpc.quiz.generate.useMutation({
    onSuccess: (data) => {
      setQuestions(data.questions);
      setCurrent(0);
      setSelected(null);
      setShowResult(false);
      setScore(0);
      setAnswers([]);
      setStarted(true);
    },
    onError: () => {
      toast.error("生成题目失败，请重试");
    },
  });

  const handleStart = () => {
    generateMutation.mutate({ stageId, chapterId, chapterTitle });
  };

  const handleSelect = (idx: number) => {
    if (selected !== null) return;
    setSelected(idx);
    const newAnswers = [...answers, idx];
    setAnswers(newAnswers);
    if (idx === questions[current].answer) {
      setScore((s) => s + 1);
    }
  };

  const handleNext = () => {
    if (current + 1 >= questions.length) {
      setShowResult(true);
    } else {
      setCurrent((c) => c + 1);
      setSelected(null);
    }
  };

  const handleRetry = () => {
    setStarted(false);
    setQuestions([]);
  };

  if (!started) {
    return (
      <div className="mt-12 border-t border-border pt-10">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
            <span className="text-white text-sm">✓</span>
          </div>
          <h3 className="text-xl font-black text-foreground">章节小测验</h3>
        </div>
        <p className="text-muted-foreground text-sm mb-6">
          完成本章学习了吗？来测试一下你的理解程度吧。系统会根据本章内容为你生成 3 道题目。
        </p>
        <button
          onClick={handleStart}
          disabled={generateMutation.isPending}
          className="flex items-center gap-2 px-6 py-3 bg-primary text-white rounded-xl font-semibold text-sm hover:bg-primary/90 transition-colors disabled:opacity-50"
        >
          {generateMutation.isPending ? (
            <>
              <RefreshCw className="w-4 h-4 animate-spin" />
              正在生成题目...
            </>
          ) : (
            <>
              开始测验
              <ChevronRight className="w-4 h-4" />
            </>
          )}
        </button>
      </div>
    );
  }

  if (showResult) {
    const pct = Math.round((score / questions.length) * 100);
    return (
      <div className="mt-12 border-t border-border pt-10">
        <div className="text-center py-8">
          <div className={`text-6xl font-black mb-2 ${pct >= 70 ? "text-gradient-blue" : "text-gradient-rose"}`}>
            {score}/{questions.length}
          </div>
          <p className="text-muted-foreground mb-1">答对 {score} 题，得分 {pct} 分</p>
          <p className="font-semibold text-foreground mb-8">
            {pct === 100 ? "🎉 满分！掌握得非常扎实！" :
             pct >= 70 ? "👍 不错！基本掌握了本章内容。" :
             "💪 还需要再复习一下，加油！"}
          </p>
          <div className="space-y-4 text-left mb-8">
            {questions.map((q, i) => (
              <div key={i} className={`p-4 rounded-xl border ${answers[i] === q.answer ? "bg-emerald-50 border-emerald-200" : "bg-rose-50 border-rose-200"}`}>
                <div className="flex items-start gap-2 mb-2">
                  {answers[i] === q.answer
                    ? <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0 mt-0.5" />
                    : <XCircle className="w-4 h-4 text-rose-500 shrink-0 mt-0.5" />}
                  <span className="text-sm font-medium text-foreground">{q.question}</span>
                </div>
                <p className="text-xs text-muted-foreground ml-6">{q.explanation}</p>
              </div>
            ))}
          </div>
          <button
            onClick={handleRetry}
            className="flex items-center gap-2 px-6 py-3 bg-muted text-foreground rounded-xl font-semibold text-sm hover:bg-secondary transition-colors mx-auto"
          >
            <RefreshCw className="w-4 h-4" />
            重新测验
          </button>
        </div>
      </div>
    );
  }

  const q = questions[current];
  return (
    <div className="mt-12 border-t border-border pt-10">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-xl font-black text-foreground">章节小测验</h3>
        <span className="text-sm text-muted-foreground">{current + 1} / {questions.length}</span>
      </div>
      <div className="h-1.5 bg-muted rounded-full overflow-hidden mb-8">
        <div className="progress-bar h-full" style={{ width: `${((current) / questions.length) * 100}%` }} />
      </div>
      <p className="text-base font-semibold text-foreground mb-5">{q.question}</p>
      <div className="space-y-3 mb-6">
        {q.options.map((opt, idx) => {
          let cls = "border-border bg-card hover:bg-muted";
          if (selected !== null) {
            if (idx === q.answer) cls = "border-emerald-400 bg-emerald-50";
            else if (idx === selected) cls = "border-rose-400 bg-rose-50";
            else cls = "border-border bg-card opacity-50";
          }
          return (
            <button
              key={idx}
              onClick={() => handleSelect(idx)}
              className={`w-full text-left px-4 py-3 rounded-xl border text-sm transition-all ${cls}`}
            >
              <span className="font-semibold mr-2 text-muted-foreground">{String.fromCharCode(65 + idx)}.</span>
              {opt}
            </button>
          );
        })}
      </div>
      {selected !== null && (
        <div className={`p-4 rounded-xl mb-6 ${selected === q.answer ? "bg-emerald-50 border border-emerald-200" : "bg-rose-50 border border-rose-200"}`}>
          <div className="flex items-center gap-2 mb-1">
            {selected === q.answer
              ? <CheckCircle2 className="w-4 h-4 text-emerald-500" />
              : <XCircle className="w-4 h-4 text-rose-500" />}
            <span className="text-sm font-semibold">{selected === q.answer ? "回答正确！" : "回答错误"}</span>
          </div>
          <p className="text-xs text-muted-foreground">{q.explanation}</p>
        </div>
      )}
      {selected !== null && (
        <button
          onClick={handleNext}
          className="flex items-center gap-2 px-6 py-3 bg-primary text-white rounded-xl font-semibold text-sm hover:bg-primary/90 transition-colors"
        >
          {current + 1 >= questions.length ? "查看结果" : "下一题"}
          <ChevronRight className="w-4 h-4" />
        </button>
      )}
    </div>
  );
}
