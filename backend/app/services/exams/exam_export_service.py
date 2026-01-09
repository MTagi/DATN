"""
Exam Export Service
Handles exporting exams to various formats (DOCX)
"""
from typing import Optional
from io import BytesIO
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

from app.models import Exam


class ExamExportService:
    """Service for exporting exams to different formats"""

    BLOOM_LEVEL_NAMES = {
        "remember": "Nhớ",
        "understand": "Hiểu",
        "apply": "Vận dụng",
        "analyze": "Phân tích",
        "evaluate": "Đánh giá",
        "create": "Sáng tạo"
    }

    def export_to_docx(self, exam: Exam, include_answers: bool = True) -> BytesIO:
        """
        Export exam to DOCX format

        Args:
            exam: Exam object with questions
            include_answers: Whether to include answer key

        Returns:
            BytesIO buffer containing the DOCX file
        """
        doc = Document()

        # Add header
        self._add_exam_header(doc, exam)

        # Add questions
        option_labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
        answer_key = []

        for idx, exam_question in enumerate(exam.exam_questions, 1):
            question = exam_question.question
            if not question:
                continue

            # Question content
            q_para = doc.add_paragraph()
            q_run = q_para.add_run(f"Câu {idx}. ")
            q_run.bold = True
            q_para.add_run(question.content)

            # Answer options
            answers = question.answers or []
            if answers:
                for opt_idx, option in enumerate(answers):
                    label = option_labels[opt_idx] if opt_idx < len(option_labels) else str(opt_idx + 1)
                    opt_para = doc.add_paragraph()
                    opt_para.add_run(f"    {label}. {option.content}")

                # Record correct answers
                correct = [
                    option_labels[opt_idx]
                    for opt_idx, opt in enumerate(answers)
                    if opt.is_correct and opt_idx < len(option_labels)
                ]
                answer_key.append((idx, ", ".join(correct) if correct else "N/A"))

            doc.add_paragraph()

        # Add answer key if requested
        if include_answers and answer_key:
            self._add_answer_key(doc, answer_key)

        # Save to buffer
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer

    def _add_exam_header(self, doc: Document, exam: Exam):
        """Add exam header to document"""
        # Title
        title = doc.add_heading("ĐỀ THI", 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Exam info
        info_para = doc.add_paragraph()
        info_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        info_para.add_run(exam.title).bold = True

        if exam.description:
            desc_para = doc.add_paragraph()
            desc_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            desc_para.add_run(exam.description).italic = True

        # Question count
        q_count = len(exam.exam_questions)
        total_points = sum(eq.points for eq in exam.exam_questions)

        info = doc.add_paragraph()
        info.add_run(f"Số câu hỏi: {q_count} | Tổng điểm: {total_points}")

        # Add line separator
        doc.add_paragraph()
        doc.add_paragraph("_" * 50)
        doc.add_paragraph()

    def _add_answer_key(self, doc: Document, answer_key: list):
        """Add answer key section to document"""
        doc.add_page_break()

        # Title
        title = doc.add_heading("ĐÁP ÁN", 1)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Create answer table
        num_cols = 4  # 2 pairs of (question number, answer)
        num_rows = (len(answer_key) + 1) // 2 + 1

        table = doc.add_table(rows=num_rows, cols=num_cols)
        table.style = 'Table Grid'

        # Header row
        header_cells = table.rows[0].cells
        header_cells[0].text = "Câu"
        header_cells[1].text = "Đáp án"
        header_cells[2].text = "Câu"
        header_cells[3].text = "Đáp án"

        # Bold headers
        for cell in header_cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.bold = True

        # Fill answers
        row_idx = 1
        for i in range(0, len(answer_key), 2):
            row = table.rows[row_idx].cells
            row[0].text = str(answer_key[i][0])
            row[1].text = answer_key[i][1]

            if i + 1 < len(answer_key):
                row[2].text = str(answer_key[i + 1][0])
                row[3].text = answer_key[i + 1][1]

            row_idx += 1

    def export_exam_paper(
        self,
        exam: Exam,
        student_name_field: bool = True,
        student_id_field: bool = True
    ) -> BytesIO:
        """
        Export exam as printable exam paper format

        Args:
            exam: Exam object
            student_name_field: Include field for student name
            student_id_field: Include field for student ID

        Returns:
            BytesIO buffer containing the DOCX file
        """
        doc = Document()

        # School/Institution header (placeholder)
        header = doc.add_paragraph()
        header.alignment = WD_ALIGN_PARAGRAPH.CENTER
        header.add_run("TRƯỜNG .......................").bold = True

        # Exam title
        title = doc.add_heading("ĐỀ KIỂM TRA", 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        subtitle = doc.add_paragraph()
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        subtitle.add_run(exam.title).bold = True

        # Exam info
        info = doc.add_paragraph()
        info.add_run(f"Thời gian: ........ phút")
        info.add_run("    |    ")
        info.add_run(f"Số câu: {len(exam.exam_questions)}")

        # Student info fields
        if student_name_field or student_id_field:
            doc.add_paragraph()
            if student_name_field:
                doc.add_paragraph("Họ và tên: ................................................")
            if student_id_field:
                doc.add_paragraph("Mã số: ........................")

        doc.add_paragraph()
        doc.add_paragraph("=" * 60)
        doc.add_paragraph()

        # Questions (without showing correct answers)
        option_labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']

        for idx, exam_question in enumerate(exam.exam_questions, 1):
            question = exam_question.question
            if not question:
                continue

            # Question
            q_para = doc.add_paragraph()
            q_run = q_para.add_run(f"Câu {idx}. ")
            q_run.bold = True
            q_para.add_run(question.content)

            # Answer options
            answers = question.answers or []
            if answers:
                for opt_idx, option in enumerate(answers):
                    label = option_labels[opt_idx] if opt_idx < len(option_labels) else str(opt_idx + 1)
                    doc.add_paragraph(f"    {label}. {option.content}")

            doc.add_paragraph()

        # Save to buffer
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer
