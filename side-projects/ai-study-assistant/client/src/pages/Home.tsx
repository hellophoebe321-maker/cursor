import { Link } from "wouter";
import { ArrowRight, Sparkles, Brain, Layers, Rocket, ChevronRight } from "lucide-react";

const stages = [
  {
    id: 1,
    num: "01",
    title: "理解本质",
    subtitle: "AI 是如何思考的？",
    desc: "从 Token 到预测，理解大语言模型的底层逻辑，揭开 AI 神秘面纱。",
    color: "from-blue-400 to-sky-300",
    bg: "bg-[oklch(0.96_0.04_230)]",
    border: "border-[oklch(0.82_0.08_230)]",
    icon: <Brain className="w-5 h-5 text-white" />,
    chapters: ["Token 概念", "Next-Token Prediction", "幻觉问题", "训练与微调"],
  },
  {
    id: 2,
    num: "02",
    title: "解构系统",
    subtitle: "AI 应用如何运作？",
    desc: "上下文窗口、提示词工程、RAG、Agent——拆解 AI 应用的每一层。",
    color: "from-violet-400 to-purple-300",
    bg: "bg-[oklch(0.97_0.03_280)]",
    border: "border-[oklch(0.85_0.06_280)]",
    icon: <Layers className="w-5 h-5 text-white" />,
    chapters: ["上下文窗口", "提示词工程", "RAG 检索增强", "Agent 智能体"],
  },
  {
    id: 3,
    num: "03",
    title: "实践应用",
    subtitle: "用 AI 解决真实问题",
    desc: "学会需求拆解和提示词设计，像产品经理一样思考 AI 应用。",
    color: "from-emerald-400 to-teal-300",
    bg: "bg-[oklch(0.96_0.04_170)]",
    border: "border-[oklch(0.82_0.07_170)]",
    icon: <Rocket className="w-5 h-5 text-white" />,
    chapters: ["需求拆解", "AI 技术映射", "提示词实战"],
  },
  {
    id: 4,
    num: "04",
    title: "扩展应用",
    subtitle: "更广阔的 AI 世界",
    desc: "多模态、向量、AI 产品设计——探索 AI 的更多可能。",
    color: "from-rose-400 to-pink-300",
    bg: "bg-[oklch(0.97_0.03_350)]",
    border: "border-[oklch(0.88_0.06_350)]",
    icon: <Sparkles className="w-5 h-5 text-white" />,
    chapters: ["多模态与向量", "AI 产品设计", "用户旅程设计"],
  },
];

export default function Home() {
  return (
    <div className="min-h-screen bg-background">
      {/* Nav */}
      <nav className="sticky top-0 z-20 bg-background/80 backdrop-blur-md border-b border-border px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
            <span className="text-white text-sm font-bold">AI</span>
          </div>
          <span className="font-bold text-foreground">AI 学习助手</span>
        </div>
        <Link href="/stage/1">
          <a className="flex items-center gap-1.5 px-4 py-2 bg-primary text-white rounded-lg text-sm font-semibold hover:bg-primary/90 transition-colors">
            开始学习
            <ArrowRight className="w-3.5 h-3.5" />
          </a>
        </Link>
      </nav>

      {/* Hero */}
      <section className="relative overflow-hidden px-6 pt-20 pb-24">
        {/* Geometric decorations */}
        <div className="absolute top-10 right-10 w-64 h-64 geo-circle opacity-40 blur-3xl pointer-events-none" />
        <div className="absolute bottom-0 left-0 w-48 h-48 geo-rect opacity-30 blur-2xl pointer-events-none" />
        <div className="absolute top-1/2 left-1/3 w-32 h-32 rounded-full bg-[oklch(0.88_0.06_350_/_0.25)] blur-2xl pointer-events-none" />

        <div className="max-w-4xl mx-auto relative">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 bg-primary/10 text-primary rounded-full text-xs font-semibold mb-6">
            <Sparkles className="w-3.5 h-3.5" />
            专为高中生设计的 AI 入门课程
          </div>
          <h1 className="text-5xl sm:text-6xl font-black text-foreground leading-[1.1] mb-6">
            AI 不是魔法，<br />
            <span className="text-gradient-blue">它只是在玩</span><br />
            <span className="text-gradient-rose">文字接龙</span>
          </h1>
          <p className="text-lg text-muted-foreground max-w-2xl leading-relaxed mb-10">
            从第一性原理出发，用通俗类比和可视化图解，帮你从零开始系统理解 AI 的原理与应用。
            不需要任何编程基础，只需要好奇心。
          </p>
          <div className="flex flex-wrap gap-4">
            <Link href="/stage/1">
              <a className="flex items-center gap-2 px-6 py-3.5 bg-primary text-white rounded-xl font-bold text-base hover:bg-primary/90 transition-all hover:scale-[1.02] active:scale-[0.98]">
                从第一阶段开始
                <ArrowRight className="w-4 h-4" />
              </a>
            </Link>
            <a
              href="#stages"
              className="flex items-center gap-2 px-6 py-3.5 bg-card border border-border text-foreground rounded-xl font-semibold text-base hover:bg-muted transition-colors"
            >
              查看全部内容
            </a>
          </div>
        </div>
      </section>

      {/* Analogy Section */}
      <section className="px-6 py-16 bg-card border-y border-border">
        <div className="max-w-4xl mx-auto">
          <div className="text-xs font-semibold text-muted-foreground uppercase tracking-widest mb-4">先来一个类比</div>
          <h2 className="text-3xl font-black text-foreground mb-8">AI 到底是什么？</h2>
          <div className="grid md:grid-cols-3 gap-6">
            {[
              {
                emoji: "📚",
                title: "海量阅读",
                desc: "AI 读过了互联网上几乎所有的文字——书籍、文章、对话……相当于一个读了几亿本书的学者。",
                color: "bg-[oklch(0.96_0.04_230)]",
              },
              {
                emoji: "🎯",
                title: "文字接龙",
                desc: "它的核心能力只有一个：预测下一个词。给它'床前明月'，它知道接'光'的概率最高。",
                color: "bg-[oklch(0.97_0.03_280)]",
              },
              {
                emoji: "🧩",
                title: "概率预测",
                desc: "它不是在'理解'你，而是在计算：在这个语境下，下一个最合理的词是什么。",
                color: "bg-[oklch(0.97_0.03_350)]",
              },
            ].map((item) => (
              <div key={item.title} className={`${item.color} rounded-2xl p-6`}>
                <div className="text-3xl mb-3">{item.emoji}</div>
                <h3 className="font-bold text-foreground mb-2">{item.title}</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Stages */}
      <section id="stages" className="px-6 py-20">
        <div className="max-w-4xl mx-auto">
          <div className="text-xs font-semibold text-muted-foreground uppercase tracking-widest mb-4">学习路径</div>
          <h2 className="text-3xl font-black text-foreground mb-2">四个阶段，循序渐进</h2>
          <p className="text-muted-foreground mb-12">从底层原理到实践应用，每个阶段都建立在上一阶段的基础上。</p>
          <div className="space-y-6">
            {stages.map((stage, i) => (
              <Link key={stage.id} href={`/stage/${stage.id}`}>
                <a className={`block rounded-2xl border p-6 ${stage.bg} ${stage.border} card-hover group`}>
                  <div className="flex items-start gap-5">
                    <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${stage.color} flex items-center justify-center shrink-0`}>
                      {stage.icon}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-3 mb-1">
                        <span className="text-xs font-semibold text-muted-foreground">{stage.num}</span>
                        <h3 className="font-black text-foreground text-lg">{stage.title}</h3>
                        <span className="text-sm text-muted-foreground">{stage.subtitle}</span>
                      </div>
                      <p className="text-sm text-muted-foreground mb-4">{stage.desc}</p>
                      <div className="flex flex-wrap gap-2">
                        {stage.chapters.map((ch) => (
                          <span key={ch} className="px-2.5 py-1 bg-white/60 rounded-lg text-xs text-foreground/70 font-medium">
                            {ch}
                          </span>
                        ))}
                      </div>
                    </div>
                    <ChevronRight className="w-5 h-5 text-muted-foreground group-hover:text-primary transition-colors shrink-0 mt-1" />
                  </div>
                </a>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="px-6 py-20 bg-primary">
        <div className="max-w-2xl mx-auto text-center">
          <h2 className="text-3xl font-black text-white mb-4">准备好了吗？</h2>
          <p className="text-white/80 mb-8">每个阶段末尾都有小测验，帮你检验理解程度。学完之后，你就能看穿任何 AI 产品背后的技术逻辑。</p>
          <Link href="/stage/1">
            <a className="inline-flex items-center gap-2 px-8 py-4 bg-white text-primary rounded-xl font-bold text-base hover:bg-white/90 transition-colors">
              开始第一阶段
              <ArrowRight className="w-4 h-4" />
            </a>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="px-6 py-8 border-t border-border text-center text-xs text-muted-foreground">
        AI 学习助手 · 专为高中生设计
      </footer>
    </div>
  );
}
