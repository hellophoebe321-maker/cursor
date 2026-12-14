import { LearnLayout } from "@/components/LearnLayout";
import { ConceptCard, SectionTitle, VisualDiagram } from "@/components/ConceptCard";
import { Quiz } from "@/components/Quiz";

function ContextWindowDiagram() {
  return (
    <VisualDiagram caption="上下文窗口就像 AI 的工作桌面，决定它能同时看多少内容">
      <div className="flex flex-col items-center gap-4">
        <div className="w-full max-w-sm border-2 border-dashed border-primary rounded-2xl p-4 relative">
          <div className="absolute -top-3 left-4 bg-background px-2 text-xs font-semibold text-primary">上下文窗口（工作桌面）</div>
          <div className="space-y-2">
            <div className="bg-[oklch(0.96_0.04_230)] rounded-lg px-3 py-2 text-xs text-foreground">System Prompt：你是一个学习助手...</div>
            <div className="bg-muted rounded-lg px-3 py-2 text-xs text-muted-foreground">用户：什么是 Token？</div>
            <div className="bg-muted rounded-lg px-3 py-2 text-xs text-muted-foreground">AI：Token 是 AI 处理文字的最小单元...</div>
            <div className="bg-[oklch(0.97_0.03_350)] rounded-lg px-3 py-2 text-xs text-foreground">用户：那向量是什么？（当前问题）</div>
          </div>
        </div>
        <div className="flex gap-6 text-center">
          {[
            { model: "早期 GPT", size: "4K", width: "w-8" },
            { model: "GPT-4", size: "128K", width: "w-16" },
            { model: "Gemini 1.5", size: "1M", width: "w-24" },
          ].map((m) => (
            <div key={m.model} className="flex flex-col items-center gap-1">
              <div className={`${m.width} h-10 bg-gradient-to-t from-primary/60 to-primary/20 rounded-t-lg`} />
              <div className="text-xs font-semibold text-foreground">{m.size}</div>
              <div className="text-xs text-muted-foreground">{m.model}</div>
            </div>
          ))}
        </div>
        <p className="text-xs text-muted-foreground">不同模型的上下文窗口大小差异巨大</p>
      </div>
    </VisualDiagram>
  );
}

function PromptDiagram() {
  return (
    <VisualDiagram caption="提示词工程：通过设计输入，精准控制 AI 的输出方向">
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-2">
          <div className="text-xs font-semibold text-muted-foreground text-center mb-3">❌ 模糊提示词</div>
          <div className="bg-muted rounded-xl p-3 text-xs text-foreground">帮我写个需求文档</div>
          <div className="text-center text-muted-foreground text-lg">↓</div>
          <div className="bg-[oklch(0.97_0.03_350)] border border-[oklch(0.88_0.06_350)] rounded-xl p-3 text-xs text-foreground">
            输出：笼统、格式随意、缺乏专业深度
          </div>
        </div>
        <div className="space-y-2">
          <div className="text-xs font-semibold text-primary text-center mb-3">✅ 精准提示词</div>
          <div className="bg-[oklch(0.96_0.04_230)] rounded-xl p-3 text-xs text-foreground space-y-1">
            <div><strong>角色：</strong>资深产品经理</div>
            <div><strong>格式：</strong>PRD 格式</div>
            <div><strong>内容：</strong>用户登录功能</div>
            <div><strong>结构：</strong>背景+用户故事+验收标准</div>
          </div>
          <div className="text-center text-primary text-lg">↓</div>
          <div className="bg-[oklch(0.96_0.04_170)] border border-[oklch(0.82_0.07_170)] rounded-xl p-3 text-xs text-foreground">
            输出：专业、结构清晰、符合预期
          </div>
        </div>
      </div>
    </VisualDiagram>
  );
}

function RAGDiagram() {
  return (
    <VisualDiagram caption="RAG：先检索相关资料，再让 AI 基于资料回答——开卷考试">
      <div className="flex flex-col items-center gap-3">
        <div className="bg-[oklch(0.97_0.03_350)] rounded-xl px-4 py-2 text-sm font-medium text-foreground">
          用户提问：我们公司 Q2 销售额是多少？
        </div>
        <div className="text-muted-foreground">↓</div>
        <div className="flex gap-4 items-center">
          <div className="bg-[oklch(0.96_0.04_230)] rounded-xl px-3 py-2 text-xs text-center">
            <div className="font-semibold mb-1">向量数据库</div>
            <div className="text-muted-foreground">公司内部文档</div>
          </div>
          <div className="text-muted-foreground">→ 语义检索 →</div>
          <div className="bg-[oklch(0.96_0.04_170)] rounded-xl px-3 py-2 text-xs text-center">
            <div className="font-semibold mb-1">相关片段</div>
            <div className="text-muted-foreground">Q2报告第3页</div>
          </div>
        </div>
        <div className="text-muted-foreground">↓ 注入上下文 ↓</div>
        <div className="bg-primary/10 border border-primary/30 rounded-xl px-4 py-3 text-xs max-w-xs text-center">
          <div className="font-semibold text-primary mb-1">LLM</div>
          <div className="text-foreground">基于检索到的资料，准确回答问题</div>
        </div>
      </div>
    </VisualDiagram>
  );
}

function AgentDiagram() {
  const steps = [
    { icon: "🤔", label: "思考", desc: "分析目标，决定下一步" },
    { icon: "🔧", label: "调用工具", desc: "浏览器/搜索/代码..." },
    { icon: "👀", label: "看结果", desc: "读取工具返回的信息" },
    { icon: "🔄", label: "再思考", desc: "根据结果调整计划" },
  ];
  return (
    <VisualDiagram caption="ReAct 循环：Agent 通过不断的思考-行动-观察循环完成复杂任务">
      <div className="flex flex-col items-center gap-4">
        <div className="flex items-center gap-2 flex-wrap justify-center">
          {steps.map((step, i) => (
            <div key={i} className="flex items-center gap-2">
              <div className="flex flex-col items-center gap-1">
                <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-violet-400 to-purple-300 flex items-center justify-center text-xl">
                  {step.icon}
                </div>
                <div className="text-xs font-semibold text-foreground">{step.label}</div>
                <div className="text-xs text-muted-foreground max-w-[70px] text-center">{step.desc}</div>
              </div>
              {i < steps.length - 1 && <div className="text-muted-foreground text-lg mb-6">→</div>}
            </div>
          ))}
        </div>
        <div className="text-xs text-muted-foreground">↑ 循环直到任务完成 ↑</div>
        <div className="flex gap-6 text-center text-xs">
          <div className="bg-muted rounded-xl px-3 py-2">
            <div className="font-semibold text-foreground mb-1">普通 LLM</div>
            <div className="text-muted-foreground">只能输出文字</div>
          </div>
          <div className="text-muted-foreground self-center">vs</div>
          <div className="bg-[oklch(0.97_0.03_280)] border border-[oklch(0.85_0.06_280)] rounded-xl px-3 py-2">
            <div className="font-semibold text-foreground mb-1">Agent</div>
            <div className="text-muted-foreground">LLM + 工具调用</div>
          </div>
        </div>
      </div>
    </VisualDiagram>
  );
}

export default function Stage2() {
  return (
    <LearnLayout stageId={2}>
      {/* Chapter 2-1 */}
      <section id="2-1" className="mb-20">
        <SectionTitle
          number="2.1"
          title="上下文窗口"
          subtitle="AI 的工作桌面——决定它能同时看多少内容。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          AI 没有"记忆"。它每次做的只是：拿到当前输入的所有 Token，预测下一个。
          一旦对话窗口关闭，那些 Token 就消失了。
          <strong>上下文窗口</strong>就是 AI 的工作桌面，决定它能同时"看到"多少内容。
        </p>
        <ContextWindowDiagram />
        <ConceptCard type="analogy" title="考场带小抄类比">
          上下文窗口就像考场规定你只能带一张 A4 纸进去。纸越大，能带的信息越多；
          但纸太大也有问题——你可能找不到关键信息（AI 的"中间迷失"现象）。
        </ConceptCard>
        <ConceptCard type="warning" title="Lost in the Middle 现象">
          上下文窗口越大，AI 反而容易忽略中间的内容，对开头和结尾更敏感。
          所以重要信息要放在开头或结尾，不要埋在中间。
        </ConceptCard>
      </section>

      {/* Chapter 2-2 */}
      <section id="2-2" className="mb-20">
        <SectionTitle
          number="2.2"
          title="提示词工程"
          subtitle="通过设计输入，精准控制 AI 的输出方向。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          提示词工程的本质：<strong>通过改变你给 AI 的输入，来改善 AI 的输出。</strong>
          它不是一次性的，而是一个"试→看结果→改→再试"的迭代过程。
        </p>
        <PromptDiagram />
        <ConceptCard type="concept" title="一个好的提示词包含什么？">
          <ul className="space-y-1.5">
            <li>• <strong>角色设定</strong>：你是一位资深高中数学老师</li>
            <li>• <strong>输出格式</strong>：按知识点分类，每类附公式和例题</li>
            <li>• <strong>风格要求</strong>：简洁清晰，高中生易懂</li>
            <li>• <strong>输入说明</strong>：以下是我的手写笔记内容：[内容]</li>
          </ul>
        </ConceptCard>
        <ConceptCard type="tip" title="System Prompt：产品层面的提示词">
          你每次打开一个 AI 产品，产品方已经悄悄往上下文里塞了一段指令，
          告诉 AI 它的角色、规则和限制。这就是 System Prompt——用户看不到，
          但每次对话都自动生效。这是产品经理的核心工作之一。
        </ConceptCard>
      </section>

      {/* Chapter 2-3 */}
      <section id="2-3" className="mb-20">
        <SectionTitle
          number="2.3"
          title="RAG 检索增强生成"
          subtitle="让 AI 开卷考试，而不是靠记忆作答。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          AI 的训练数据有截止日期，也不知道你的私人文件。
          <strong>RAG（Retrieval-Augmented Generation）</strong>的解法：
          在 AI 回答之前，先去外部数据库检索相关资料，把资料塞进上下文，让 AI 基于资料回答。
        </p>
        <RAGDiagram />
        <ConceptCard type="analogy" title="开卷考试类比">
          普通 LLM 是闭卷考试——只能靠训练时记住的知识。
          RAG 是开卷考试——考试时可以翻资料，答案更准确，也不会因为"记不住"而编造答案。
        </ConceptCard>
        <ConceptCard type="concept" title="RAG vs 微调：如何选择？">
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left py-2 font-semibold">对比维度</th>
                  <th className="text-left py-2 font-semibold">RAG</th>
                  <th className="text-left py-2 font-semibold">微调</th>
                </tr>
              </thead>
              <tbody className="space-y-1">
                <tr className="border-b border-border/50">
                  <td className="py-2 text-muted-foreground">知识存在哪</td>
                  <td className="py-2">外部数据库</td>
                  <td className="py-2">模型参数里</td>
                </tr>
                <tr className="border-b border-border/50">
                  <td className="py-2 text-muted-foreground">更新成本</td>
                  <td className="py-2">低，改数据库</td>
                  <td className="py-2">高，重新训练</td>
                </tr>
                <tr>
                  <td className="py-2 text-muted-foreground">适合场景</td>
                  <td className="py-2">实时/私有数据</td>
                  <td className="py-2">固定专业能力</td>
                </tr>
              </tbody>
            </table>
          </div>
        </ConceptCard>
      </section>

      {/* Chapter 2-4 */}
      <section id="2-4" className="mb-20">
        <SectionTitle
          number="2.4"
          title="Agent 智能体"
          subtitle="LLM + 工具调用能力 = 能做事的 AI。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          普通 LLM 只能输出文字。<strong>Agent</strong> 不仅能回答问题，还能使用工具、规划任务、自主执行。
          你给它一个目标，它自己拆解步骤，逐个完成。
        </p>
        <AgentDiagram />
        <ConceptCard type="analogy" title="大脑 + 手脚类比">
          普通 LLM 是一个只有大脑的人——能思考、能说话，但做不了任何事。
          Agent 是有了手脚的大脑——能打开浏览器、搜索信息、写代码、发邮件……
          你说"帮我订明天去北京的机票"，它会自己完成整个流程。
        </ConceptCard>
        <ConceptCard type="tip" title="你现在用的 Manus 就是 Agent">
          Manus 能帮你搜索信息、写代码、制作文档——这些都是工具调用。
          每次它回复你之前，背后都在跑 ReAct 循环：思考→调用工具→看结果→再思考。
        </ConceptCard>
      </section>

      <Quiz stageId={2} chapterId="2-all" chapterTitle="解构系统（上下文窗口、提示词工程、RAG、Agent）" />
    </LearnLayout>
  );
}
