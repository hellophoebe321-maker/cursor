import { LearnLayout } from "@/components/LearnLayout";
import { ConceptCard, SectionTitle, VisualDiagram } from "@/components/ConceptCard";
import { Quiz } from "@/components/Quiz";

// Token SVG Diagram
function TokenDiagram() {
  return (
    <VisualDiagram caption="一句话被切分成多个 Token，每个 Token 是 AI 处理的最小单元">
      <div className="flex flex-col items-center gap-6">
        <div className="text-sm text-muted-foreground font-medium">输入文字</div>
        <div className="text-xl font-bold text-foreground px-4 py-2 bg-muted rounded-xl">
          床前明月光
        </div>
        <div className="flex items-center gap-2">
          <div className="w-px h-8 bg-border" />
          <span className="text-xs text-muted-foreground">切分为 Token</span>
          <div className="w-px h-8 bg-border" />
        </div>
        <div className="flex gap-3 flex-wrap justify-center">
          {["床", "前", "明", "月", "光"].map((token, i) => (
            <div key={i} className="flex flex-col items-center gap-1">
              <div className="w-12 h-12 rounded-xl bg-[oklch(0.82_0.08_230)] flex items-center justify-center text-white font-bold text-lg shadow-sm">
                {token}
              </div>
              <span className="text-xs text-muted-foreground">#{i + 1}</span>
            </div>
          ))}
        </div>
        <div className="text-xs text-muted-foreground text-center max-w-xs">
          每个 Token 都有一个编号，AI 通过数字来处理文字
        </div>
      </div>
    </VisualDiagram>
  );
}

// Prediction SVG Diagram
function PredictionDiagram() {
  return (
    <VisualDiagram caption="AI 根据前面所有 Token 的上下文，计算下一个 Token 的概率分布">
      <div className="flex flex-col items-center gap-6">
        <div className="flex gap-2 items-center flex-wrap justify-center">
          {["床", "前", "明", "月"].map((t, i) => (
            <div key={i} className="w-10 h-10 rounded-lg bg-[oklch(0.82_0.08_230)] flex items-center justify-center text-white font-bold">
              {t}
            </div>
          ))}
          <div className="text-muted-foreground mx-2">→</div>
          <div className="w-10 h-10 rounded-lg border-2 border-dashed border-primary flex items-center justify-center text-primary font-bold text-lg">
            ?
          </div>
        </div>
        <div className="w-full max-w-xs space-y-2">
          {[
            { token: "光", prob: 99, color: "bg-primary" },
            { token: "亮", prob: 0.5, color: "bg-[oklch(0.82_0.08_230)]" },
            { token: "饼", prob: 0.001, color: "bg-muted-foreground" },
          ].map((item) => (
            <div key={item.token} className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-muted flex items-center justify-center text-sm font-bold text-foreground shrink-0">
                {item.token}
              </div>
              <div className="flex-1 h-3 bg-muted rounded-full overflow-hidden">
                <div
                  className={`h-full ${item.color} rounded-full transition-all`}
                  style={{ width: `${Math.max(item.prob, 0.5)}%` }}
                />
              </div>
              <span className="text-xs text-muted-foreground w-12 text-right">{item.prob}%</span>
            </div>
          ))}
        </div>
        <p className="text-xs text-muted-foreground text-center">AI 选择概率最高的 Token 作为输出</p>
      </div>
    </VisualDiagram>
  );
}

// Training Diagram
function TrainingDiagram() {
  const steps = [
    { stage: "预训练", desc: "读海量文本，学语言规律", icon: "📚", color: "bg-[oklch(0.82_0.08_230)]" },
    { stage: "指令微调", desc: "学会回答问题而非续写", icon: "🎓", color: "bg-[oklch(0.7_0.1_280)]" },
    { stage: "对齐", desc: "学习人类价值观和边界", icon: "⚖️", color: "bg-[oklch(0.6_0.1_340)]" },
  ];
  return (
    <VisualDiagram caption="一个 AI 助手的诞生需要经历三个训练阶段">
      <div className="flex flex-col sm:flex-row items-center gap-4 justify-center">
        {steps.map((step, i) => (
          <div key={i} className="flex items-center gap-4">
            <div className="flex flex-col items-center gap-2">
              <div className={`w-16 h-16 rounded-2xl ${step.color} flex items-center justify-center text-2xl shadow-sm`}>
                {step.icon}
              </div>
              <div className="text-center">
                <div className="font-bold text-sm text-foreground">{step.stage}</div>
                <div className="text-xs text-muted-foreground max-w-[100px] text-center">{step.desc}</div>
              </div>
            </div>
            {i < steps.length - 1 && (
              <div className="text-muted-foreground text-xl hidden sm:block">→</div>
            )}
          </div>
        ))}
      </div>
    </VisualDiagram>
  );
}

export default function Stage1() {
  return (
    <LearnLayout stageId={1}>
      {/* Chapter 1-1: Token */}
      <section id="1-1" className="mb-20">
        <SectionTitle
          number="1.1"
          title="Token：AI 的语言积木"
          subtitle="AI 不认识汉字，也不认识英文单词——它只认识 Token。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          当你把一句话输入给 AI 时，它首先会把这句话切分成一个个小块，这些小块就叫做 <strong>Token</strong>。
          你可以把 Token 想象成乐高积木的最小单元——每块积木都有自己的编号，AI 的世界就是由无数个这样的积木组成的。
        </p>
        <ConceptCard type="analogy" title="乐高积木类比">
          就像乐高积木，每一块都是独立的、有编号的。AI 不认识"苹果"这个词，
          但它认识"苹"（编号1234）和"果"（编号5678）这两块积木。
          把积木拼在一起，就有了意思。
        </ConceptCard>
        <TokenDiagram />
        <ConceptCard type="concept" title="Token 的关键特性">
          <ul className="space-y-1.5">
            <li>• 中文通常每个字是一个 Token，英文一个单词通常是一个 Token</li>
            <li>• Token 不是"关键词"，而是更细粒度的切分单元</li>
            <li>• AI 处理的是 Token 的编号（数字），而不是文字本身</li>
          </ul>
        </ConceptCard>
      </section>

      {/* Chapter 1-2: Next-Token Prediction */}
      <section id="1-2" className="mb-20">
        <SectionTitle
          number="1.2"
          title="Next-Token Prediction"
          subtitle="AI 的核心能力，就是预测下一个最可能出现的 Token。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          AI 工作的核心机制，用一句话概括：<strong>根据前面所有的 Token，预测下一个最可能出现的 Token。</strong>
          它看起来像是在"理解"你，实际上是在做概率计算。
        </p>
        <PredictionDiagram />
        <ConceptCard type="analogy" title="填空游戏类比">
          这就像一个超级复杂的填空游戏。给你"床前明月___"，你会填"光"而不是"饼"，
          因为你读过太多诗词，知道这个语境下"光"的概率最高。AI 也是一样的道理。
        </ConceptCard>
        <ConceptCard type="tip" title="为什么它能解答复杂问题？">
          既然只是在做文字接龙，为什么 AI 能写代码、解数学题？
          因为训练数据里有大量的代码和数学解题过程。AI 学会了"在这种问题语境下，
          接下来最可能出现的是这样的解题步骤"——这就是所谓的"涌现能力"。
        </ConceptCard>
      </section>

      {/* Chapter 1-3: Hallucination */}
      <section id="1-3" className="mb-20">
        <SectionTitle
          number="1.3"
          title="幻觉问题"
          subtitle="AI 为什么会一本正经地胡说八道？"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          既然 AI 只是在做概率预测，这就带来了一个固有的缺陷：<strong>幻觉（Hallucination）</strong>。
          AI 会生成看起来合理、但实际上是错误或捏造的内容。
        </p>
        <ConceptCard type="warning" title="幻觉的本质">
          AI 没有"真假"的概念，只有"概率高低"的概念。当它遇到没见过的问题，
          它不会说"我不知道"，而是继续预测——把几个"概率上搭配合理"的词拼在一起，
          结果就是一个听起来很有道理、但完全是编造的答案。
        </ConceptCard>
        <div className="bg-card border border-border rounded-2xl p-6 my-6">
          <div className="text-sm font-semibold text-foreground mb-4">一个典型的幻觉例子</div>
          <div className="space-y-3">
            <div className="flex gap-3">
              <span className="text-xs font-semibold text-muted-foreground bg-muted px-2 py-1 rounded shrink-0">你问</span>
              <span className="text-sm text-foreground">请介绍一下爱因斯坦在1952年发表的论文《量子纠缠与时间旅行》</span>
            </div>
            <div className="flex gap-3">
              <span className="text-xs font-semibold text-primary bg-primary/10 px-2 py-1 rounded shrink-0">AI答</span>
              <span className="text-sm text-foreground">爱因斯坦在1952年发表的《量子纠缠与时间旅行》中，提出了……（这篇论文根本不存在！）</span>
            </div>
          </div>
        </div>
        <ConceptCard type="tip" title="如何避免被幻觉误导？">
          对于重要信息，一定要去原始来源核实。AI 的回答可以作为参考和起点，
          但不能作为事实的最终依据——尤其是涉及具体数据、引用、历史事件时。
        </ConceptCard>
      </section>

      {/* Chapter 1-4: Training */}
      <section id="1-4" className="mb-20">
        <SectionTitle
          number="1.4"
          title="训练与微调"
          subtitle="从'读书人'到'贴心助手'，AI 是怎么被训练出来的？"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          一个刚诞生的基础模型，虽然读过海量文本，但它不知道如何与人类交流。
          需要经过三个阶段的训练，才能变成我们熟悉的 AI 助手。
        </p>
        <TrainingDiagram />
        <ConceptCard type="concept" title="预训练：博览群书的学者">
          模型读取海量数据（网页、书籍、文章），学习人类语言的规律。
          这个阶段的模型就像一个饱读诗书的学者——给它"中国的首都是"，
          它会接着写"北京。美国的首都是华盛顿……"，只是在续写，不懂你在提问。
        </ConceptCard>
        <ConceptCard type="concept" title="指令微调：学会回答问题">
          用大量"问题-答案"对来训练模型，让它从"续写文本"变成"回答问题"。
          这是行为模式的根本改变——不是改变说话风格，而是改变交互方式。
        </ConceptCard>
        <ConceptCard type="concept" title="对齐（RLHF）：学习人类价值观">
          让人类对模型的回答打分，好的回答得高分，有害的回答得低分。
          模型通过这种反馈学会了"哪些话该说，哪些话不该说"。
          这就是为什么 AI 会礼貌地拒绝某些请求。
        </ConceptCard>
      </section>

      {/* Quiz */}
      <Quiz stageId={1} chapterId="1-all" chapterTitle="理解本质（Token、预测、幻觉、训练微调）" />
    </LearnLayout>
  );
}
