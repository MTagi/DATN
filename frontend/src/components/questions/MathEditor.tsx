import React, { useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Textarea } from "@/components/ui/textarea";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { 
  Calculator,
  Edit,
  Code
} from "lucide-react";

declare global {
  interface Window {
    MathQuill?: any;
    MathJax?: any;
  }
}

interface MathEditorProps {
  onInsert: (latex: string) => void;
  trigger?: React.ReactNode;
}

export function MathEditor({ onInsert, trigger }: MathEditorProps) {
  const editorRef = useRef<HTMLDivElement>(null);
  const mathFieldRef = useRef<any>(null);
  const [isOpen, setIsOpen] = useState(false);
  const [latex, setLatex] = useState("");
  const [editMode, setEditMode] = useState<"mathquill" | "latex">("mathquill");

  useEffect(() => {
    if (!isOpen || editMode !== "mathquill") return;

    let checkInterval: NodeJS.Timeout | null = null;
    let initAttempts = 0;
    const maxAttempts = 50;

    const checkMathQuill = () => {
      initAttempts++;
      
      if (initAttempts > maxAttempts) {
        console.error("MathQuill failed to load after multiple attempts");
        if (checkInterval) clearInterval(checkInterval);
        return;
      }

      if (typeof window !== "undefined" && window.MathQuill && editorRef.current && !mathFieldRef.current) {
        try {
          const MQ = window.MathQuill.getInterface(2);
          if (MQ && MQ.MathField) {
            editorRef.current.innerHTML = "";
            
            mathFieldRef.current = MQ.MathField(editorRef.current, {
              spaceBehavesLikeTab: true,
              autoCommands: "pi theta sqrt sum prod alpha beta gamma delta",
              autoOperatorNames: "sin cos tan log ln",
              handlers: {
                edit: function () {
                  if (mathFieldRef.current) {
                    try {
                      const newLatex = mathFieldRef.current.latex();
                      setLatex(newLatex);
                    } catch (e) {
                      console.error("Error getting latex:", e);
                    }
                  }
                },
              },
            });
            
            setTimeout(() => {
              if (mathFieldRef.current) {
                mathFieldRef.current.focus();
              }
            }, 100);
            
            if (checkInterval) {
              clearInterval(checkInterval);
              checkInterval = null;
            }
          }
        } catch (error) {
          console.error("Error initializing MathQuill:", error);
        }
      }
    };

    const timer = setTimeout(() => {
      checkMathQuill();
      checkInterval = setInterval(checkMathQuill, 100);
    }, 200);

    return () => {
      clearTimeout(timer);
      if (checkInterval) clearInterval(checkInterval);
      if (mathFieldRef.current) {
        try {
          mathFieldRef.current = null;
        } catch (e) {}
      }
    };
  }, [isOpen, editMode]);

  // Sync LaTeX when switching modes
  useEffect(() => {
    if (editMode === "latex" && mathFieldRef.current) {
      try {
        const currentLatex = mathFieldRef.current.latex();
        if (currentLatex !== latex) {
          setLatex(currentLatex);
        }
      } catch (e) {}
    } else if (editMode === "mathquill" && mathFieldRef.current && latex) {
      try {
        mathFieldRef.current.latex(latex);
      } catch (e) {}
    }
  }, [editMode]);

  // Render MathJax when latex changes
  useEffect(() => {
    if (latex && isOpen && typeof window !== "undefined") {
      const renderMath = () => {
        if (window.MathJax && window.MathJax.typesetPromise) {
          const previewElement = document.getElementById("math-editor-preview");
          if (previewElement) {
            window.MathJax.typesetPromise([previewElement]).catch((err: any) => {
              console.error("MathJax rendering error:", err);
            });
          } else {
            window.MathJax.typesetPromise().catch((err: any) => {
              console.error("MathJax rendering error:", err);
            });
          }
        } else {
          // Retry if MathJax is not ready yet
          setTimeout(renderMath, 200);
        }
      };
      
      // Small delay to ensure DOM is updated
      setTimeout(renderMath, 100);
    }
  }, [latex, isOpen]);

  const insertFormula = (formula: string) => {
    if (editMode === "mathquill" && mathFieldRef.current) {
      mathFieldRef.current.write(formula);
      mathFieldRef.current.focus();
    } else if (editMode === "latex") {
      setLatex((prev) => prev + formula);
    }
  };

  const handleInsert = () => {
    if (latex) {
      onInsert(latex);
      setLatex("");
      if (mathFieldRef.current) {
        try {
          mathFieldRef.current.latex("");
        } catch (e) {}
      }
      setIsOpen(false);
    }
  };

  const handleClose = () => {
    setLatex("");
    if (mathFieldRef.current) {
      try {
        mathFieldRef.current.latex("");
      } catch (e) {}
    }
    setIsOpen(false);
    setEditMode("mathquill");
  };

  // Toolbar buttons - hiển thị ký hiệu thay vì text
  const toolbarButtons = [
    // Cơ bản
    { latex: "\\frac{}{}", symbol: "a/b", label: "Phân số" },
    { latex: "\\sqrt{}", symbol: "√", label: "Căn bậc hai" },
    { latex: "\\sqrt[]{}", symbol: "ⁿ√", label: "Căn bậc n" },
    { latex: "^{}", symbol: "x²", label: "Lũy thừa" },
    { latex: "_{}", symbol: "x₁", label: "Chỉ số dưới" },
    { latex: "=", symbol: "=", label: "Bằng" },
    { latex: ">", symbol: ">", label: "Lớn hơn" },
    { latex: "<", symbol: "<", label: "Nhỏ hơn" },
    { latex: "\\neq", symbol: "≠", label: "Khác" },
    { latex: "\\leq", symbol: "≤", label: "Nhỏ hơn hoặc bằng" },
    { latex: "\\geq", symbol: "≥", label: "Lớn hơn hoặc bằng" },
    { latex: "\\pm", symbol: "±", label: "Cộng trừ" },
    { latex: "\\times", symbol: "×", label: "Nhân" },
    { latex: "\\div", symbol: "÷", label: "Chia" },
    { latex: "\\cdot", symbol: "·", label: "Chấm nhân" },
    { latex: "\\lvert \\rvert", symbol: "|x|", label: "Giá trị tuyệt đối" },
    
    // Đại số
    { latex: "\\sum_{}^{}", symbol: "∑", label: "Tổng" },
    { latex: "\\prod_{}^{}", symbol: "∏", label: "Tích" },
    { latex: "\\lim_{x \\to }", symbol: "lim", label: "Giới hạn" },
    { latex: "\\log", symbol: "log", label: "Logarit" },
    { latex: "\\ln", symbol: "ln", label: "Ln" },
    { latex: "f()", symbol: "f(x)", label: "Hàm số" },
    { latex: "\\vec{}", symbol: "→a", label: "Vector" },
    { latex: "\\left(\\right)", symbol: "( )", label: "Ngoặc đơn" },
    { latex: "\\left[\\right]", symbol: "[ ]", label: "Ngoặc vuông" },
    { latex: "\\left\\{\\right\\}", symbol: "{ }", label: "Ngoặc nhọn" },
    
    // Giải tích
    { latex: "\\int_{}^{}", symbol: "∫", label: "Tích phân" },
    { latex: "\\int", symbol: "∫", label: "Tích phân không cận" },
    { latex: "\\frac{d}{dx}", symbol: "d/dx", label: "Đạo hàm" },
    { latex: "\\frac{\\partial}{\\partial x}", symbol: "∂/∂x", label: "Đạo hàm riêng" },
    { latex: "dx", symbol: "dx", label: "Vi phân" },
    { latex: "\\lim_{x \\to \\infty}", symbol: "lim∞", label: "Giới hạn vô cực" },
    
    // Hình học
    { latex: "\\angle", symbol: "∠", label: "Góc" },
    { latex: "\\parallel", symbol: "∥", label: "Song song" },
    { latex: "\\perp", symbol: "⊥", label: "Vuông góc" },
    { latex: "\\triangle", symbol: "△", label: "Tam giác" },
    { latex: "\\sim", symbol: "∼", label: "Đồng dạng" },
    { latex: "\\cong", symbol: "≅", label: "Bằng nhau" },
    
    // Xác suất - Thống kê
    { latex: "C_{}^{}", symbol: "C", label: "Tổ hợp" },
    { latex: "A_{}^{}", symbol: "A", label: "Chỉnh hợp" },
    { latex: "P()", symbol: "P", label: "Xác suất" },
    { latex: "E()", symbol: "E", label: "Kỳ vọng" },
    { latex: "Var()", symbol: "Var", label: "Phương sai" },
    
    // Ký hiệu đặc biệt
    { latex: "\\pi", symbol: "π", label: "Pi" },
    { latex: "\\infty", symbol: "∞", label: "Vô cực" },
    { latex: "\\alpha", symbol: "α", label: "Alpha" },
    { latex: "\\beta", symbol: "β", label: "Beta" },
    { latex: "\\gamma", symbol: "γ", label: "Gamma" },
    { latex: "\\theta", symbol: "θ", label: "Theta" },
    { latex: "\\Delta", symbol: "Δ", label: "Delta" },
    { latex: "\\Omega", symbol: "Ω", label: "Omega" },
    { latex: "\\in", symbol: "∈", label: "Thuộc" },
    { latex: "\\subset", symbol: "⊂", label: "Tập con" },
    { latex: "\\cup", symbol: "∪", label: "Hợp" },
    { latex: "\\cap", symbol: "∩", label: "Giao" },
    { latex: "\\emptyset", symbol: "∅", label: "Rỗng" },
  ];

  return (
    <>
      {trigger ? (
        <div onClick={() => setIsOpen(true)}>{trigger}</div>
      ) : (
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={() => setIsOpen(true)}
          className="h-8"
        >
          <Calculator className="h-4 w-4 mr-1" />
          Công thức
        </Button>
      )}

      <Dialog open={isOpen} onOpenChange={handleClose}>
        <DialogContent className="max-w-4xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Chèn công thức toán học</DialogTitle>
            <DialogDescription>
              Nhập công thức toán học trực quan bằng MathQuill hoặc chỉnh sửa LaTeX trực tiếp.
            </DialogDescription>
          </DialogHeader>

          <div className="space-y-4">
            {/* Mode toggle */}
            <div className="flex items-center justify-between">
              <Tabs value={editMode} onValueChange={(v) => setEditMode(v as "mathquill" | "latex")}>
                <TabsList>
                  <TabsTrigger value="mathquill">
                    <Edit className="h-4 w-4 mr-1" />
                    MathQuill
                  </TabsTrigger>
                  <TabsTrigger value="latex">
                    <Code className="h-4 w-4 mr-1" />
                    LaTeX
                  </TabsTrigger>
                </TabsList>
              </Tabs>
            </div>

            {/* Toolbar */}
            <div className="rounded-md border bg-muted/30 p-3">
              <div className="mb-2 text-xs font-semibold text-muted-foreground">Công thức thường dùng:</div>
              <div className="flex flex-wrap gap-1">
                {toolbarButtons.map((btn, idx) => (
                  <Button
                    key={idx}
                    type="button"
                    variant="ghost"
                    size="sm"
                    className="h-8 min-w-[2.5rem] text-sm font-mono"
                    onClick={() => insertFormula(btn.latex)}
                    title={btn.label}
                  >
                    {btn.symbol}
                  </Button>
                ))}
              </div>
            </div>

            {/* Editor */}
            <Tabs value={editMode} className="w-full">
              <TabsContent value="mathquill" className="mt-0">
                <div>
                  <div className="mb-2 text-sm font-medium">Nhập công thức (MathQuill):</div>
                  <div
                    ref={editorRef}
                    className="min-h-[120px] rounded-md border border-input bg-background px-4 py-3 text-base focus-within:ring-2 focus-within:ring-ring focus-within:ring-offset-2"
                    style={{ 
                      fontFamily: "Times New Roman, serif",
                      cursor: "text",
                    }}
                  />
                  {!latex && (
                    <div className="mt-2 text-xs text-muted-foreground">
                      💡 Gõ công thức trực tiếp hoặc bấm các nút công thức ở trên. Ví dụ: gõ "x^2" để tạo x²
                    </div>
                  )}
                </div>
              </TabsContent>
              
              <TabsContent value="latex" className="mt-0">
                <div>
                  <div className="mb-2 text-sm font-medium">Chỉnh sửa LaTeX:</div>
                  <Textarea
                    value={latex}
                    onChange={(e) => setLatex(e.target.value)}
                    placeholder="Nhập LaTeX code trực tiếp, ví dụ: \frac{a}{b} + \sqrt{x^2 + 1}"
                    className="font-mono text-sm min-h-[120px]"
                  />
                  <div className="mt-2 text-xs text-muted-foreground">
                    💡 Bạn có thể chỉnh sửa LaTeX code trực tiếp ở đây
                  </div>
                </div>
              </TabsContent>
            </Tabs>

            {/* Preview nhỏ trong dialog */}
            {latex && (
              <div className="rounded-md border bg-muted/30 p-3">
                <div className="mb-2 text-xs font-medium text-muted-foreground">Xem trước:</div>
                <div 
                  id="math-editor-preview"
                  className="text-lg min-h-[60px] flex items-center justify-center py-2"
                >
                  {`$$${latex}$$`}
                </div>
                <div className="mt-2 rounded bg-background p-2">
                  <div className="text-xs text-muted-foreground mb-1">LaTeX code:</div>
                  <code className="text-xs break-all">{latex}</code>
                </div>
              </div>
            )}

            {/* Actions */}
            <div className="flex justify-end gap-2">
              <Button type="button" variant="outline" onClick={handleClose}>
                Hủy
              </Button>
              <Button type="button" onClick={handleInsert} disabled={!latex}>
                Chèn vào nội dung
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
}
