import { COOKIE_NAME } from "@shared/const";
import { getSessionCookieOptions } from "./_core/cookies";
import { systemRouter } from "./_core/systemRouter";
import { publicProcedure, router } from "./_core/trpc";
import { invokeLLM } from "./_core/llm";
import { z } from "zod";

const QuizQuestion = z.object({
  question: z.string(),
  options: z.array(z.string()),
  answer: z.number(),
  explanation: z.string(),
});

export const appRouter = router({
  system: systemRouter,
  auth: router({
    me: publicProcedure.query(opts => opts.ctx.user),
    logout: publicProcedure.mutation(({ ctx }) => {
      const cookieOptions = getSessionCookieOptions(ctx.req);
      ctx.res.clearCookie(COOKIE_NAME, { ...cookieOptions, maxAge: -1 });
      return { success: true } as const;
    }),
  }),

  quiz: router({
    generate: publicProcedure
      .input(z.object({
        stageId: z.number(),
        chapterId: z.string(),
        chapterTitle: z.string(),
      }))
      .mutation(async ({ input }) => {
        const { chapterTitle, stageId } = input;
        const stageNames: Record<number, string> = {
          1: "理解本质（Token、预测、幻觉、训练微调）",
          2: "解构系统（上下文窗口、提示词工程、RAG、Agent）",
          3: "实践应用（需求拆解、技术映射、提示词设计）",
          4: "扩展应用（多模态、向量、AI产品设计）",
        };

        const prompt = `你是一位高中AI课程教师，请为章节"${chapterTitle}"（属于第${stageId}阶段：${stageNames[stageId]}）出3道单选题，帮助高中生检验理解。

要求：
1. 题目难度适中，考查核心概念理解
2. 每题4个选项（A/B/C/D），只有1个正确答案
3. 解析简洁清晰，用高中生能理解的语言

请严格按照以下JSON格式输出，不要有任何其他文字：
{
  "questions": [
    {
      "question": "题目内容",
      "options": ["选项A内容", "选项B内容", "选项C内容", "选项D内容"],
      "answer": 0,
      "explanation": "解析内容（answer是正确选项的索引，0=A，1=B，2=C，3=D）"
    }
  ]
}`;

        const response = await invokeLLM({
          messages: [
            { role: "system", content: "你是一位专业的高中AI课程教师，擅长出题和解析。" },
            { role: "user", content: prompt },
          ],
          response_format: {
            type: "json_schema",
            json_schema: {
              name: "quiz_questions",
              strict: true,
              schema: {
                type: "object",
                properties: {
                  questions: {
                    type: "array",
                    items: {
                      type: "object",
                      properties: {
                        question: { type: "string" },
                        options: { type: "array", items: { type: "string" } },
                        answer: { type: "integer" },
                        explanation: { type: "string" },
                      },
                      required: ["question", "options", "answer", "explanation"],
                      additionalProperties: false,
                    },
                  },
                },
                required: ["questions"],
                additionalProperties: false,
              },
            },
          },
        });

        const content = response.choices[0]?.message?.content as string | undefined;
        if (!content) throw new Error("No response from LLM");

        const parsed = JSON.parse(content);
        const validated = z.object({ questions: z.array(QuizQuestion) }).parse(parsed);
        return validated;
      }),
  }),
});

export type AppRouter = typeof appRouter;
