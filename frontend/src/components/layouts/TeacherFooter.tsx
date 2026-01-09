import { Github, Mail, Heart, FileQuestion } from "lucide-react";
import { Link } from "react-router-dom";

export function TeacherFooter() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="border-t bg-background">
      <div className="container mx-auto px-6 py-8">
        <div className="grid gap-8 md:grid-cols-4">
          {/* Brand */}
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-primary to-accent">
                <FileQuestion className="h-5 w-5 text-primary-foreground" />
              </div>
              <span className="text-lg font-bold">ExamAI</span>
            </div>
            <p className="text-sm text-muted-foreground">
              Hệ thống ngân hàng câu hỏi và tổ chức thi trực tuyến thông minh
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="font-semibold mb-3">Liên kết nhanh</h3>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li>
                <Link to="/question-bank" className="hover:text-foreground transition-colors">
                  Ngân hàng câu hỏi
                </Link>
              </li>
              <li>
                <Link to="/tests" className="hover:text-foreground transition-colors">
                  Quản lý đề thi
                </Link>
              </li>
              <li>
                <Link to="/classrooms" className="hover:text-foreground transition-colors">
                  Lớp học
                </Link>
              </li>
            </ul>
          </div>

          {/* Resources */}
          <div>
            <h3 className="font-semibold mb-3">Tài nguyên</h3>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li>
                <Link to="/docs" className="hover:text-foreground transition-colors">
                  Tài liệu hướng dẫn
                </Link>
              </li>
              <li>
                <Link to="/reference-datasets" className="hover:text-foreground transition-colors">
                  Ngân hàng tham khảo
                </Link>
              </li>
              <li>
                <Link to="/teacher-taxonomy" className="hover:text-foreground transition-colors">
                  Phân loại kiến thức
                </Link>
              </li>
              <li>
                <a
                  href="https://github.com/yourusername/testbank-ai"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-foreground transition-colors inline-flex items-center gap-1"
                >
                  <Github className="h-3 w-3" />
                  GitHub
                </a>
              </li>
            </ul>
          </div>

          {/* Support */}
          <div>
            <h3 className="font-semibold mb-3">Hỗ trợ</h3>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li>
                <a
                  href="mailto:support@testbank.ai"
                  className="hover:text-foreground transition-colors inline-flex items-center gap-1"
                >
                  <Mail className="h-3 w-3" />
                  support@testbank.ai
                </a>
              </li>
              <li>
                <Link to="/help" className="hover:text-foreground transition-colors">
                  Trung tâm trợ giúp
                </Link>
              </li>
              <li>
                <Link to="/privacy" className="hover:text-foreground transition-colors">
                  Chính sách bảo mật
                </Link>
              </li>
              <li>
                <Link to="/terms" className="hover:text-foreground transition-colors">
                  Điều khoản sử dụng
                </Link>
              </li>
            </ul>
          </div>
        </div>

        {/* Bottom bar */}
        <div className="mt-8 pt-8 border-t flex flex-col sm:flex-row justify-between items-center gap-4">
          <p className="text-sm text-muted-foreground">
            © {currentYear} ExamAI. All rights reserved.
          </p>
          <p className="text-sm text-muted-foreground inline-flex items-center gap-1">
            Made with <Heart className="h-3 w-3 text-red-500 fill-red-500" /> by Nguyễn Tiến Thắng
          </p>
        </div>
      </div>
    </footer>
  );
}
