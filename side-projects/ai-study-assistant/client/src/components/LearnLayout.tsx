import { Link } from "wouter";
import { useState } from "react";
import { ChevronLeft, ChevronRight, Home, Menu, X, CheckCircle2, Circle } from "lucide-react";

export const stages = [
  {
    id: 1,
    title: "理解本质",
    subtitle: "AI 是如何思考的？",
    color: "from-blue-400 to-sky-300",
    chapters: [
      { id: "1-1", title: "Token：AI 的语言积木" },
      { id: "1-2", title: "Next-Token Prediction" },
      { id: "1-3", title: "幻觉问题" },
      { id: "1-4", title: "训练与微调" },
    ],
  },
  {
    id: 2,
    title: "解构系统",
    subtitle: "AI 应用如何运作？",
    color: "from-violet-400 to-purple-300",
    chapters: [
      { id: "2-1", title: "上下文窗口" },
      { id: "2-2", title: "提示词工程" },
      { id: "2-3", title: "RAG 检索增强生成" },
      { id: "2-4", title: "Agent 智能体" },
    ],
  },
  {
    id: 3,
    title: "实践应用",
    subtitle: "用 AI 解决真实问题",
    color: "from-emerald-400 to-teal-300",
    chapters: [
      { id: "3-1", title: "需求拆解方法论" },
      { id: "3-2", title: "AI 技术映射" },
      { id: "3-3", title: "提示词设计实战" },
    ],
  },
  {
    id: 4,
    title: "扩展应用",
    subtitle: "更广阔的 AI 世界",
    color: "from-rose-400 to-pink-300",
    chapters: [
      { id: "4-1", title: "多模态与向量" },
      { id: "4-2", title: "AI 产品设计方法论" },
      { id: "4-3", title: "用户旅程设计" },
    ],
  },
];

function loadProgress(): string[] {
  try {
    const saved = localStorage.getItem("ai-learn-progress");
    return saved ? JSON.parse(saved) : [];
  } catch {
    return [];
  }
}

interface LearnLayoutProps {
  stageId: number;
  children: React.ReactNode;
}

export function LearnLayout({ stageId, children }: LearnLayoutProps) {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [readChapters, setReadChapters] = useState<string[]>(() => loadProgress());

  const currentStage = stages.find((s) => s.id === stageId)!;
  const totalChapters = stages.reduce((acc, s) => acc + s.chapters.length, 0);
  const completedCount = readChapters.length;
  const progressPct = Math.round((completedCount / totalChapters) * 100);

  const isRead = (id: string) => readChapters.includes(id);

  const markRead = (chapterId: string) => {
    setReadChapters((prev) => {
      if (prev.includes(chapterId)) return prev;
      const next = [...prev, chapterId];
      localStorage.setItem("ai-learn-progress", JSON.stringify(next));
      return next;
    });
  };

  return (
    <div className="min-h-screen bg-background flex">
      {/* Sidebar */}
      <aside
        className={`fixed top-0 left-0 h-full z-30 bg-card border-r border-border transition-all duration-300 flex flex-col ${
          sidebarOpen ? "w-72" : "w-0 overflow-hidden"
        }`}
      >
        {/* Logo */}
        <div className="p-5 border-b border-border shrink-0">
          <Link href="/">
            <a className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
                <span className="text-white text-sm font-bold">AI</span>
              </div>
              <span className="font-bold text-foreground text-sm">AI 学习助手</span>
            </a>
          </Link>
        </div>

        {/* Progress */}
        <div className="px-5 py-4 border-b border-border shrink-0">
          <div className="flex justify-between text-xs text-muted-foreground mb-2">
            <span>总体进度</span>
            <span>{completedCount}/{totalChapters} 章节</span>
          </div>
          <div className="h-1.5 bg-muted rounded-full overflow-hidden">
            <div className="progress-bar h-full" style={{ width: `${progressPct}%` }} />
          </div>
        </div>

        {/* Nav */}
        <nav className="flex-1 overflow-y-auto py-4 px-3">
          {stages.map((stage) => (
            <div key={stage.id} className="mb-4">
              <Link href={`/stage/${stage.id}`}>
                <a className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-semibold mb-1 transition-colors ${
                  stage.id === stageId
                    ? "bg-primary/10 text-primary"
                    : "text-muted-foreground hover:text-foreground hover:bg-muted"
                }`}>
                  <span className={`w-5 h-5 rounded-full bg-gradient-to-br ${stage.color} flex items-center justify-center text-white text-xs font-bold shrink-0`}>
                    {stage.id}
                  </span>
                  {stage.title}
                </a>
              </Link>
              {stage.id === stageId && (
                <div className="ml-3 pl-4 border-l border-border space-y-0.5">
                  {stage.chapters.map((ch) => (
                    <button
                      key={ch.id}
                      onClick={() => markRead(ch.id)}
                      className="w-full flex items-center gap-2 px-2 py-1.5 rounded text-xs text-left transition-colors hover:bg-muted group"
                    >
                      {isRead(ch.id) ? (
                        <CheckCircle2 className="w-3.5 h-3.5 text-primary shrink-0" />
                      ) : (
                        <Circle className="w-3.5 h-3.5 text-muted-foreground shrink-0 group-hover:text-primary transition-colors" />
                      )}
                      <span className={isRead(ch.id) ? "text-primary font-medium" : "text-muted-foreground"}>
                        {ch.title}
                      </span>
                    </button>
                  ))}
                </div>
              )}
            </div>
          ))}
        </nav>

        {/* Stage nav */}
        <div className="p-4 border-t border-border flex gap-2 shrink-0">
          {stageId > 1 && (
            <Link href={`/stage/${stageId - 1}`}>
              <a className="flex-1 flex items-center justify-center gap-1 py-2 px-3 rounded-lg bg-muted text-muted-foreground text-xs font-medium hover:bg-secondary transition-colors">
                <ChevronLeft className="w-3.5 h-3.5" />
                上一阶段
              </a>
            </Link>
          )}
          {stageId < 4 && (
            <Link href={`/stage/${stageId + 1}`}>
              <a className="flex-1 flex items-center justify-center gap-1 py-2 px-3 rounded-lg bg-primary text-white text-xs font-medium hover:bg-primary/90 transition-colors">
                下一阶段
                <ChevronRight className="w-3.5 h-3.5" />
              </a>
            </Link>
          )}
        </div>
      </aside>

      {/* Main */}
      <div className={`flex-1 transition-all duration-300 ${sidebarOpen ? "ml-72" : "ml-0"}`}>
        {/* Top bar */}
        <header className="sticky top-0 z-20 bg-background/80 backdrop-blur-md border-b border-border px-6 py-3 flex items-center gap-4">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-1.5 rounded-lg hover:bg-muted transition-colors text-muted-foreground"
          >
            {sidebarOpen ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
          </button>
          <Link href="/">
            <a className="p-1.5 rounded-lg hover:bg-muted transition-colors text-muted-foreground">
              <Home className="w-4 h-4" />
            </a>
          </Link>
          <div className="h-4 w-px bg-border" />
          <div className="flex items-center gap-2">
            <span className={`w-5 h-5 rounded-full bg-gradient-to-br ${currentStage.color} flex items-center justify-center text-white text-xs font-bold`}>
              {stageId}
            </span>
            <span className="text-sm font-semibold text-foreground">{currentStage.title}</span>
            <span className="text-sm text-muted-foreground hidden sm:inline">— {currentStage.subtitle}</span>
          </div>
        </header>

        {/* Content */}
        <main className="max-w-4xl mx-auto px-6 py-10">
          {children}
        </main>
      </div>
    </div>
  );
}
