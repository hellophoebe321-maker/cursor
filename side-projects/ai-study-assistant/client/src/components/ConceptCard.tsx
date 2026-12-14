import { ReactNode } from "react";
import { Lightbulb, BookOpen, AlertTriangle, Zap } from "lucide-react";

interface ConceptCardProps {
  type?: "analogy" | "concept" | "warning" | "tip";
  title: string;
  children: ReactNode;
  icon?: ReactNode;
}

const typeConfig = {
  analogy: {
    bg: "bg-[oklch(0.96_0.04_230)]",
    border: "border-[oklch(0.82_0.08_230)]",
    iconBg: "bg-[oklch(0.82_0.08_230)]",
    icon: <Lightbulb className="w-4 h-4 text-white" />,
    label: "通俗类比",
    labelColor: "text-[oklch(0.45_0.1_230)]",
  },
  concept: {
    bg: "bg-[oklch(0.97_0.02_240)]",
    border: "border-[oklch(0.85_0.05_240)]",
    iconBg: "bg-primary",
    icon: <BookOpen className="w-4 h-4 text-white" />,
    label: "核心概念",
    labelColor: "text-primary",
  },
  warning: {
    bg: "bg-[oklch(0.97_0.04_350)]",
    border: "border-[oklch(0.88_0.06_350)]",
    iconBg: "bg-[oklch(0.7_0.1_350)]",
    icon: <AlertTriangle className="w-4 h-4 text-white" />,
    label: "注意",
    labelColor: "text-[oklch(0.5_0.1_350)]",
  },
  tip: {
    bg: "bg-[oklch(0.96_0.04_170)]",
    border: "border-[oklch(0.82_0.07_170)]",
    iconBg: "bg-[oklch(0.6_0.1_170)]",
    icon: <Zap className="w-4 h-4 text-white" />,
    label: "小贴士",
    labelColor: "text-[oklch(0.4_0.1_170)]",
  },
};

export function ConceptCard({ type = "concept", title, children, icon }: ConceptCardProps) {
  const config = typeConfig[type];
  return (
    <div className={`rounded-2xl border p-5 my-6 ${config.bg} ${config.border}`}>
      <div className="flex items-start gap-3">
        <div className={`w-8 h-8 rounded-lg ${config.iconBg} flex items-center justify-center shrink-0 mt-0.5`}>
          {icon || config.icon}
        </div>
        <div className="flex-1 min-w-0">
          <div className={`text-xs font-semibold uppercase tracking-wider mb-1 ${config.labelColor}`}>
            {config.label}
          </div>
          <div className="font-semibold text-foreground mb-2">{title}</div>
          <div className="text-sm text-foreground/80 leading-relaxed">{children}</div>
        </div>
      </div>
    </div>
  );
}

interface SectionTitleProps {
  number?: string;
  title: string;
  subtitle?: string;
}

export function SectionTitle({ number, title, subtitle }: SectionTitleProps) {
  return (
    <div className="mb-8">
      {number && (
        <div className="text-xs font-semibold text-muted-foreground uppercase tracking-widest mb-2">
          {number}
        </div>
      )}
      <h2 className="text-3xl font-black text-foreground leading-tight">{title}</h2>
      {subtitle && <p className="text-muted-foreground mt-2 text-base">{subtitle}</p>}
    </div>
  );
}

interface VisualDiagramProps {
  children: ReactNode;
  caption?: string;
}

export function VisualDiagram({ children, caption }: VisualDiagramProps) {
  return (
    <div className="my-8">
      <div className="bg-card border border-border rounded-2xl p-6 overflow-x-auto">
        {children}
      </div>
      {caption && (
        <p className="text-center text-xs text-muted-foreground mt-2">{caption}</p>
      )}
    </div>
  );
}
