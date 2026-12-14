import { LearnLayout } from "@/components/LearnLayout";
import { ConceptCard, SectionTitle, VisualDiagram } from "@/components/ConceptCard";
import { Quiz } from "@/components/Quiz";

function DecomposeDiagram() {
  return (
    <VisualDiagram caption="需求拆解：从模糊需求到可执行的 AI 任务">
      <div className="flex flex-col items-center gap-4">
        <div className="bg-[oklch(0.97_0.03_350)] border border-[oklch(0.88_0.06_350)] rounded-xl px-4 py-3 text-sm font-semibold text-foreground">
          模糊需求：帮我整理手写笔记
        </div>
        <div className="text-muted-foreground">↓ 需求拆解 ↓</div>
        <div className="grid grid-cols-2 gap-3 w-full max-w-sm">
          {[
            { title: "子任务1", desc: "笔记结构化", tech: "多模态 + LLM", color: "bg-[oklch(0.96_0.04_230)]" },
            { title: "子任务2", desc: "错题知识归纳", tech: "LLM + RAG", color: "bg-[oklch(0.96_0.04_170)]" },
            { title: "子任务3", desc: "生成复习题", tech: "LLM", color: "bg-[oklch(0.97_0.03_280)]" },
            { title: "子任务4", desc: "定时发送提醒", tech: "Agent", color: "bg-[oklch(0.97_0.03_350)]" },
          ].map((item) => (
            <div key={item.title} className={`${item.color} rounded-xl p-3`}>
              <div className="text-xs font-semibold text-muted-foreground mb-1">{item.title}</div>
              <div className="text-sm font-bold text-foreground mb-1">{item.desc}</div>
              <div className="text-xs text-muted-foreground">{item.tech}</div>
            </div>
          ))}
        </div>
      </div>
    </VisualDiagram>
  );
}

function TechMapDiagram() {
  const items = [
    { need: "理解和生成文字", tech: "LLM", example: "写作、问答、总结" },
    { need: "看图、听声音", tech: "多模态模型", example: "识别笔记图片" },
    { need: "访问实时/私有数据", tech: "RAG", example: "公司内部知识库" },
    { need: "执行动作、使用工具", tech: "Agent", example: "发邮件、搜索、写代码" },
    { need: "控制输出格式和风格", tech: "提示词工程", example: "System Prompt 设计" },
  ];
  return (
    <VisualDiagram caption="需求 → 技术映射：遇到什么需求，选什么技术">
      <div className="space-y-2">
        {items.map((item) => (
          <div key={item.tech} className="flex items-center gap-3 p-3 bg-muted rounded-xl">
            <div className="flex-1 text-sm text-muted-foreground">{item.need}</div>
            <div className="text-muted-foreground">→</div>
            <div className="px-2.5 py-1 bg-primary/10 text-primary rounded-lg text-xs font-semibold shrink-0">{item.tech}</div>
            <div className="text-xs text-muted-foreground hidden sm:block w-32 text-right">{item.example}</div>
          </div>
        ))}
      </div>
    </VisualDiagram>
  );
}

export default function Stage3() {
  return (
    <LearnLayout stageId={3}>
      {/* Chapter 3-1 */}
      <section id="3-1" className="mb-20">
        <SectionTitle
          number="3.1"
          title="需求拆解方法论"
          subtitle="把模糊的想法，变成 AI 能执行的具体任务。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          用好 AI 的关键不是技术，而是<strong>需求拆解</strong>——把一个大而模糊的需求，
          拆解成若干个小而具体的、AI 能执行的任务。这是产品经理最核心的能力之一。
        </p>
        <DecomposeDiagram />
        <ConceptCard type="concept" title="需求拆解的四步法">
          <ol className="space-y-2">
            <li><strong>1. 找痛点</strong>：这件事最麻烦的是哪个环节？</li>
            <li><strong>2. 拆子任务</strong>：把痛点分解成独立的、可执行的小任务</li>
            <li><strong>3. 映射技术</strong>：每个子任务对应什么 AI 技术？</li>
            <li><strong>4. 识别风险</strong>：哪里可能出问题？（比如幻觉风险）</li>
          </ol>
        </ConceptCard>
        <ConceptCard type="analogy" title="产品经理的工作方式">
          你不需要会写代码，但你需要能把"我想要一个 AI 帮我管理学习计划"
          拆解成：记录任务（LLM）+ 提醒功能（Agent 定时触发）+ 进度总结（LLM）。
          这就是用 AI 解决问题的思维方式。
        </ConceptCard>
      </section>

      {/* Chapter 3-2 */}
      <section id="3-2" className="mb-20">
        <SectionTitle
          number="3.2"
          title="AI 技术映射"
          subtitle="遇到什么需求，选什么技术——一张决策地图。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          学完前两个阶段，你已经掌握了所有主要的 AI 技术。
          现在来建立一张<strong>需求→技术的映射表</strong>，让你在面对任何 AI 需求时都能快速判断该用什么。
        </p>
        <TechMapDiagram />
        <ConceptCard type="tip" title="关键判断：什么时候需要 Agent？">
          只要涉及"执行动作"——发邮件、搜索网页、写文件、定时触发——就需要 Agent。
          纯粹的"生成内容"（写文章、回答问题、总结文本）用 LLM 就够了。
        </ConceptCard>
        <ConceptCard type="warning" title="幻觉风险识别">
          当 AI 需要提供准确的事实信息（数据、引用、历史事件）时，幻觉风险最高。
          解决方案：用 RAG 对照权威来源，而不是让 LLM 靠"记忆"回答。
        </ConceptCard>
      </section>

      {/* Chapter 3-3 */}
      <section id="3-3" className="mb-20">
        <SectionTitle
          number="3.3"
          title="提示词设计实战"
          subtitle="动手写一个真实可用的 System Prompt。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          理论学完了，来实战。我们用"AI 学习助手"这个产品场景，
          设计一个完整的 System Prompt。
        </p>
        <ConceptCard type="concept" title="一个好的 System Prompt 的四要素">
          <ol className="space-y-2">
            <li><strong>1. 角色设定</strong>：告诉 AI 它是谁、有什么专业背景</li>
            <li><strong>2. 输入说明</strong>：告诉 AI 它会收到什么格式的输入</li>
            <li><strong>3. 输出结构</strong>：明确列出输出的格式和内容要求</li>
            <li><strong>4. 风格约束</strong>：语气、详细程度、目标受众</li>
          </ol>
        </ConceptCard>
        <div className="bg-card border border-border rounded-2xl p-6 my-6">
          <div className="text-sm font-semibold text-foreground mb-4">实战示例：AI 学习助手 System Prompt</div>
          <div className="bg-muted rounded-xl p-4 font-mono text-xs leading-relaxed text-foreground space-y-2">
            <p>你是一位资深高中数学老师。用户会上传一张手写数学笔记的图片，请识别图片中的所有内容（包括手写文字、公式和图表），然后按以下结构整理输出：</p>
            <p>1. 具体知识点（分类列出）</p>
            <p>2. 每个知识点下附上：核心概念 + 关键公式</p>
            <p>3. 重点标注易错点</p>
            <p>4. 知识辨析（区分容易混淆的概念）</p>
            <p>最后附上 3-5 道测试题（含答案）。</p>
            <p>输出风格：详细且清晰，高中生易懂，使用 Markdown 格式。</p>
          </div>
        </div>
        <ConceptCard type="tip" title="提示词迭代的方法">
          写完第一版后，用真实输入测试，看输出哪里不符合预期，
          针对性地加一条要求。反复迭代，直到输出稳定达到预期。
          这个过程就是提示词工程。
        </ConceptCard>
      </section>

      <Quiz stageId={3} chapterId="3-all" chapterTitle="实践应用（需求拆解、AI 技术映射、提示词设计）" />
    </LearnLayout>
  );
}
