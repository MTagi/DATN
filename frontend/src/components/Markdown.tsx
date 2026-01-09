import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

type MarkdownProps = {
  content: string;
  className?: string;
  size?: "sm" | "xs";
};

export function Markdown({ content, className, size = "sm" }: MarkdownProps) {
  const textClass = size === "xs" ? "text-xs leading-relaxed" : "text-sm leading-relaxed";
  const headingClass = size === "xs" ? "text-sm font-semibold" : "text-base font-semibold";
  const inlineCodeClass =
    size === "xs"
      ? "rounded bg-muted px-1 py-0.5 text-[0.7rem] font-mono"
      : "rounded bg-muted px-1 py-0.5 text-[0.8em] font-mono";

  return (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      className={["space-y-2", className].filter(Boolean).join(" ")}
      components={{
        p: ({ children }) => (
          <p className={`${textClass} break-words whitespace-pre-wrap`}>{children}</p>
        ),
        ul: ({ children }) => (
          <ul className={`list-disc pl-5 ${textClass} space-y-1`}>{children}</ul>
        ),
        ol: ({ children }) => (
          <ol className={`list-decimal pl-5 ${textClass} space-y-1`}>{children}</ol>
        ),
        li: ({ children }) => <li className={`${textClass} break-words`}>{children}</li>,
        strong: ({ children }) => <strong className="font-semibold">{children}</strong>,
        em: ({ children }) => <em className="italic">{children}</em>,
        a: ({ href, children }) => (
          <a
            href={href}
            target="_blank"
            rel="noreferrer"
            className="text-primary underline underline-offset-4"
          >
            {children}
          </a>
        ),
        code: ({ inline, children }) =>
          inline ? (
            <code className={inlineCodeClass}>{children}</code>
          ) : (
            <code className="text-xs text-slate-100">{children}</code>
          ),
        pre: ({ children }) => (
          <pre className="max-w-full overflow-x-auto rounded-lg bg-slate-950/90 p-3 text-xs text-slate-100">
            {children}
          </pre>
        ),
        blockquote: ({ children }) => (
          <blockquote className="border-l-2 border-primary/40 pl-3 italic text-muted-foreground">
            {children}
          </blockquote>
        ),
        h1: ({ children }) => <h1 className={`${headingClass} mt-2`}>{children}</h1>,
        h2: ({ children }) => <h2 className={`${headingClass} mt-2`}>{children}</h2>,
        h3: ({ children }) => <h3 className={`${headingClass} mt-2`}>{children}</h3>,
        table: ({ children }) => (
          <div className="overflow-x-auto">
            <table className="w-full text-xs border-collapse">{children}</table>
          </div>
        ),
        th: ({ children }) => (
          <th className="border border-border px-2 py-1 text-left font-semibold">
            {children}
          </th>
        ),
        td: ({ children }) => (
          <td className="border border-border px-2 py-1 align-top">{children}</td>
        ),
      }}
    >
      {content}
    </ReactMarkdown>
  );
}
