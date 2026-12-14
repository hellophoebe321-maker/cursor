import { LearnLayout } from "@/components/LearnLayout";
import { ConceptCard, SectionTitle, VisualDiagram } from "@/components/ConceptCard";
import { Quiz } from "@/components/Quiz";

function VectorDiagram() {
  return (
    <VisualDiagram caption="向量：把任何东西翻译成数字，让 AI 能理解意思">
      <div className="flex flex-col items-center gap-6">
        <div className="grid grid-cols-3 gap-4 w-full max-w-sm text-center text-xs">
          {[
            { word: "苹果", vec: "[0.8, 0.7, ...]", color: "bg-[oklch(0.82_0.08_230)]" },
            { word: "梨", vec: "[0.8, 0.6, ...]", color: "bg-[oklch(0.82_0.08_230)]" },
            { word: "汽车", vec: "[0.1, 0.2, ...]", color: "bg-muted" },
          ].map((item) => (
            <div key={item.word} className="flex flex-col items-center gap-2">
              <div className={`w-12 h-12 rounded-xl ${item.color} flex items-center justify-center font-bold text-foreground`}>
                {item.word}
              </div>
              <div className="text-muted-foreground font-mono text-xs">{item.vec}</div>
            </div>
          ))}
        </div>
        <div className="text-xs text-muted-foreground text-center max-w-xs">
          苹果和梨的向量很接近（都是水果），汽车的向量差很远。
          AI 通过向量之间的距离来理解语义关系。
        </div>
        <div className="w-full max-w-xs">
          <div className="text-xs font-semibold text-foreground mb-3 text-center">Token vs 向量</div>
          <div className="flex gap-3">
            <div className="flex-1 bg-[oklch(0.96_0.04_230)] rounded-xl p-3 text-xs text-center">
              <div className="font-bold text-foreground mb-1">Token</div>
              <div className="text-muted-foreground">切分单位</div>
              <div className="text-muted-foreground">人能看懂</div>
              <div className="text-muted-foreground">训练前定义</div>
            </div>
            <div className="flex-1 bg-[oklch(0.97_0.03_280)] rounded-xl p-3 text-xs text-center">
              <div className="font-bold text-foreground mb-1">向量</div>
              <div className="text-muted-foreground">意义表示</div>
              <div className="text-muted-foreground">机器处理</div>
              <div className="text-muted-foreground">训练中学习</div>
            </div>
          </div>
        </div>
      </div>
    </VisualDiagram>
  );
}

function MultimodalDiagram() {
  return (
    <VisualDiagram caption="多模态：把图片、声音都翻译成向量，和文字放在同一个空间里处理">
      <div className="flex flex-col items-center gap-4">
        <div className="flex gap-4 items-center flex-wrap justify-center">
          {[
            { type: "文字", icon: "📝", process: "→ Token → 向量" },
            { type: "图片", icon: "🖼️", process: "→ 切块 → 向量" },
            { type: "声音", icon: "🎵", process: "→ 声谱图 → 向量" },
          ].map((item) => (
            <div key={item.type} className="flex flex-col items-center gap-2 text-center">
              <div className="text-3xl">{item.icon}</div>
              <div className="text-xs font-semibold text-foreground">{item.type}</div>
              <div className="text-xs text-muted-foreground">{item.process}</div>
            </div>
          ))}
        </div>
        <div className="text-muted-foreground">↓ 统一进入 ↓</div>
        <div className="bg-gradient-to-br from-rose-400 to-pink-300 rounded-2xl px-6 py-4 text-white text-center">
          <div className="font-bold text-base mb-1">多模态 LLM</div>
          <div className="text-white/80 text-xs">同时理解图片、文字、声音</div>
        </div>
      </div>
    </VisualDiagram>
  );
}

function UserJourneyDiagram() {
  const steps = [
    { num: "1", title: "打开产品", desc: "看到上传按钮和科目选项", type: "用户行为" },
    { num: "2", title: "上传笔记", desc: "拍照上传，选择科目", type: "用户行为" },
    { num: "3", title: "AI 处理", desc: "多模态识别 → LLM 整理", type: "系统处理" },
    { num: "4", title: "查看结果", desc: "结构化大纲 + 例题 + 易错点", type: "用户行为" },
    { num: "5", title: "深入操作", desc: "补充内容 / 生成测试题", type: "用户行为" },
  ];
  return (
    <VisualDiagram caption="用户旅程：站在用户视角，描述每一步的行为和体验">
      <div className="space-y-3">
        {steps.map((step, i) => (
          <div key={i} className="flex items-center gap-3">
            <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold shrink-0 ${
              step.type === "系统处理" ? "bg-muted text-muted-foreground" : "bg-gradient-to-br from-rose-400 to-pink-300 text-white"
            }`}>
              {step.num}
            </div>
            <div className="flex-1">
              <div className="flex items-center gap-2">
                <span className="text-sm font-semibold text-foreground">{step.title}</span>
                <span className={`text-xs px-2 py-0.5 rounded-full ${
                  step.type === "系统处理" ? "bg-muted text-muted-foreground" : "bg-[oklch(0.97_0.03_350)] text-[oklch(0.5_0.1_350)]"
                }`}>{step.type}</span>
              </div>
              <div className="text-xs text-muted-foreground">{step.desc}</div>
            </div>
          </div>
        ))}
      </div>
    </VisualDiagram>
  );
}

export default function Stage4() {
  return (
    <LearnLayout stageId={4}>
      {/* Chapter 4-1 */}
      <section id="4-1" className="mb-20">
        <SectionTitle
          number="4.1"
          title="多模态与向量"
          subtitle="AI 是怎么看图、听声音的？"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          AI 本来只认识 Token（文字的切分单元）。那它是怎么理解图片和声音的？
          答案是：把图片和声音也变成<strong>向量</strong>，和文字向量放在同一个空间里处理。
        </p>
        <VectorDiagram />
        <ConceptCard type="concept" title="向量是什么？">
          向量就是用一串数字来表示一个东西的"意思"。
          AI 通过训练，让意思相近的词拥有相近的向量数字。
          这样它就能理解"苹果"和"梨"是同类，而"汽车"是不同类。
        </ConceptCard>
        <ConceptCard type="analogy" title="地基 vs 房子类比">
          Token 是地基（训练前人为定义，固定不变）。
          向量是在地基上建起来的房子（训练过程中学习出来，有意义）。
          没有固定的地基，房子没法建。
        </ConceptCard>
        <MultimodalDiagram />
        <ConceptCard type="tip" title="多模态 vs OCR：如何选择？">
          OCR 只能识别文字，遇到手写体、数学公式、图表就束手无策。
          多模态模型能直接理解整张图片的内容，包括手写字、公式、图表。
          对于手写笔记整理这类场景，多模态模型是更好的选择。
        </ConceptCard>
      </section>

      {/* Chapter 4-2 */}
      <section id="4-2" className="mb-20">
        <SectionTitle
          number="4.2"
          title="AI 产品设计方法论"
          subtitle="从需求到产品，一套完整的思考框架。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          学完了所有技术，现在来看如何把它们组合成一个真实的 AI 产品。
          好的 AI 产品设计，需要在技术选型之外，还要考虑用户体验。
        </p>
        <ConceptCard type="concept" title="AI 产品设计的完整流程">
          <ol className="space-y-2">
            <li><strong>1. 发现痛点</strong>：用户最麻烦的是哪件事？</li>
            <li><strong>2. 需求拆解</strong>：把痛点拆成可执行的子任务</li>
            <li><strong>3. 技术选型</strong>：每个子任务用什么 AI 技术？</li>
            <li><strong>4. 用户旅程</strong>：用户每一步看到什么、做什么？</li>
            <li><strong>5. 关键决策</strong>：在体验分叉口，哪种设计更好？</li>
            <li><strong>6. System Prompt</strong>：设计并迭代核心提示词</li>
          </ol>
        </ConceptCard>
        <ConceptCard type="tip" title="场景匹配原则">
          同一个功能，在不同场景下最优解不同。
          比如"复习测试"的交互方式：初学者适合引导式对话（C），
          复习阶段适合先出题后给答案（B）——因为复习时用户已有基础，引导式反而是噪音。
          好的产品设计要匹配用户的当前状态。
        </ConceptCard>
      </section>

      {/* Chapter 4-3 */}
      <section id="4-3" className="mb-20">
        <SectionTitle
          number="4.3"
          title="用户旅程设计"
          subtitle="站在用户视角，设计每一步的体验。"
        />
        <p className="text-foreground/80 leading-relaxed mb-6">
          用户旅程描述的是：用户从打开产品到完成目标，每一步的行为和感受。
          它和功能描述的区别在于：<strong>功能描述站在系统视角，用户旅程站在用户视角。</strong>
        </p>
        <UserJourneyDiagram />
        <ConceptCard type="concept" title="功能描述 vs 用户旅程">
          <div className="space-y-2">
            <div className="flex gap-3">
              <span className="text-xs font-semibold text-muted-foreground bg-muted px-2 py-1 rounded shrink-0">功能描述</span>
              <span className="text-sm text-foreground">系统接收图片输入，调用多模态模型处理，返回结构化结果</span>
            </div>
            <div className="flex gap-3">
              <span className="text-xs font-semibold text-primary bg-primary/10 px-2 py-1 rounded shrink-0">用户旅程</span>
              <span className="text-sm text-foreground">用户点击上传按钮，拍一张笔记照片，等待 3 秒，看到一份整理好的大纲</span>
            </div>
          </div>
        </ConceptCard>
        <div className="bg-card border border-border rounded-2xl p-6 my-6">
          <div className="text-sm font-semibold text-foreground mb-4">🎉 恭喜你完成了全部四个阶段！</div>
          <p className="text-sm text-muted-foreground leading-relaxed mb-4">
            你现在掌握的认知地图：
          </p>
          <div className="space-y-2 text-sm">
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-gradient-to-br from-blue-400 to-sky-300 flex items-center justify-center text-white text-xs font-bold shrink-0">1</span>
              <span className="text-foreground"><strong>底层原理</strong>：Token、预测、幻觉、训练微调</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-gradient-to-br from-violet-400 to-purple-300 flex items-center justify-center text-white text-xs font-bold shrink-0">2</span>
              <span className="text-foreground"><strong>应用架构</strong>：上下文窗口、提示词工程、RAG、Agent</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-gradient-to-br from-emerald-400 to-teal-300 flex items-center justify-center text-white text-xs font-bold shrink-0">3</span>
              <span className="text-foreground"><strong>产品思维</strong>：需求拆解、技术映射、提示词设计</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="w-5 h-5 rounded-full bg-gradient-to-br from-rose-400 to-pink-300 flex items-center justify-center text-white text-xs font-bold shrink-0">4</span>
              <span className="text-foreground"><strong>扩展视野</strong>：多模态、向量、AI 产品设计</span>
            </div>
          </div>
        </div>
      </section>

      <Quiz stageId={4} chapterId="4-all" chapterTitle="扩展应用（多模态、向量、AI 产品设计、用户旅程）" />
    </LearnLayout>
  );
}
