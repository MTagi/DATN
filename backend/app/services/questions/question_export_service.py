"""
Question Export Service
Handles exporting questions to various formats (DOCX, JSON, Excel)
"""
from typing import List, Dict, Any
from io import BytesIO
import json
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from openpyxl import Workbook

from app.models import Question


class QuestionExportService:
    """Service for exporting questions to different formats"""

    BLOOM_LEVEL_NAMES = {
        "remember": "Nhớ",
        "understand": "Hiểu",
        "apply": "Vận dụng",
        "analyze": "Phân tích",
        "evaluate": "Đánh giá",
        "create": "Sáng tạo"
    }

    QUESTION_TYPE_NAMES = {
        "single_choice": "Trắc nghiệm một đáp án",
        "multi_choice": "Trắc nghiệm nhiều đáp án",
        "true_false": "Đúng/Sai"
    }

    ANSWER_LETTERS = ["A", "B", "C", "D", "E", "F", "G", "H"]

    def export_to_docx(self, questions: List[Question]) -> BytesIO:
        """
        Export list of questions to DOCX format
        Returns a BytesIO buffer containing the DOCX file
        """
        doc = Document()

        # Add title
        title = doc.add_heading("NGÂN HÀNG CÂU HỎI", 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Add info
        doc.add_paragraph(f"Tổng số câu hỏi: {len(questions)}")
        doc.add_paragraph()

        # Add each question
        for idx, question in enumerate(questions, 1):
            self._add_question_to_doc(doc, question, idx)

        # Save to buffer
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer

    def export_to_json(self, questions: List[Question]) -> BytesIO:
        """
        Export list of questions to JSON format
        Returns a BytesIO buffer containing the JSON file
        """
        payload = [self._serialize_question(question) for question in questions]
        buffer = BytesIO()
        buffer.write(json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8"))
        buffer.seek(0)
        return buffer

    def export_to_excel(self, questions: List[Question]) -> BytesIO:
        """
        Export list of questions to Excel (.xlsx) format
        Returns a BytesIO buffer containing the Excel file
        """
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "questions"

        headers = [
            "content",
            "topic_id",
            "bloom_level",
            "type",
            "description",
            "answer_a",
            "answer_b",
            "answer_c",
            "answer_d",
            "answer_e",
            "answer_f",
            "answer_g",
            "answer_h",
            "correct_answers",
            "answers",
        ]
        sheet.append(headers)

        for question in questions:
            answers = question.answers or []
            answer_contents = [ans.content for ans in answers]
            answer_cells = answer_contents[: len(self.ANSWER_LETTERS)]
            while len(answer_cells) < len(self.ANSWER_LETTERS):
                answer_cells.append("")

            correct_letters = [
                self.ANSWER_LETTERS[idx]
                for idx, ans in enumerate(answers[: len(self.ANSWER_LETTERS)])
                if ans.is_correct
            ]
            answers_json = json.dumps(
                [self._serialize_answer(ans) for ans in answers],
                ensure_ascii=False,
            )

            sheet.append([
                question.content,
                question.topic_id,
                self._string_value(question.bloom_level),
                self._string_value(question.type),
                question.description or "",
                *answer_cells,
                ", ".join(correct_letters),
                answers_json,
            ])

        buffer = BytesIO()
        workbook.save(buffer)
        buffer.seek(0)
        return buffer

    def _add_question_to_doc(self, doc: Document, question: Question, number: int):
        """Add a single question to the document"""
        # Question header with bloom level
        bloom_name = self.BLOOM_LEVEL_NAMES.get(
            question.bloom_level.value if hasattr(question.bloom_level, 'value') else str(question.bloom_level),
            str(question.bloom_level)
        )
        question_type = self.QUESTION_TYPE_NAMES.get(
            question.type.value if hasattr(question.type, 'value') else str(question.type),
            str(question.type)
        )

        # Question number and type info
        header = doc.add_paragraph()
        header_run = header.add_run(f"Câu {number}")
        header_run.bold = True
        header_run.font.size = Pt(12)
        header.add_run(f" [{bloom_name} - {question_type}]")

        # Question content
        content_para = doc.add_paragraph()
        content_para.add_run(question.content)

        # Answer options
        option_labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
        answers = question.answers or []
        if answers:
            for idx, option in enumerate(answers):
                label = option_labels[idx] if idx < len(option_labels) else str(idx + 1)
                option_para = doc.add_paragraph()
                option_run = option_para.add_run(f"    {label}. {option.content}")
                if option.is_correct:
                    option_run.bold = True
                    option_run.font.color.rgb = None  # Could set to green if needed

        # Correct answer indicator
        correct_options = [
            option_labels[idx] for idx, opt in enumerate(answers)
            if opt.is_correct and idx < len(option_labels)
        ]
        if correct_options:
            answer_para = doc.add_paragraph()
            answer_run = answer_para.add_run(f"Đáp án: {', '.join(correct_options)}")
            answer_run.italic = True

        # Add spacing
        doc.add_paragraph()

    def _serialize_question(self, question: Question) -> Dict[str, Any]:
        return {
            "id": question.id,
            "content": question.content,
            "topic_id": question.topic_id,
            "bloom_level": self._string_value(question.bloom_level),
            "type": self._string_value(question.type),
            "description": question.description,
            "answers": [self._serialize_answer(ans) for ans in (question.answers or [])],
        }

    def _serialize_answer(self, answer) -> Dict[str, Any]:
        return {
            "content": answer.content,
            "is_correct": bool(answer.is_correct),
            "description": answer.description,
        }

    def _string_value(self, value: Any) -> str:
        if value is None:
            return ""
        if hasattr(value, "value"):
            return str(value.value)
        return str(value)

    def export_to_docx_with_answers_separated(
        self,
        questions: List[Question],
        include_answer_sheet: bool = True
    ) -> BytesIO:
        """
        Export questions with answers in separate section
        Useful for creating exam papers
        """
        doc = Document()

        # Add title
        title = doc.add_heading("NGÂN HÀNG CÂU HỎI", 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        doc.add_paragraph(f"Tổng số câu hỏi: {len(questions)}")
        doc.add_paragraph()

        option_labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
        answer_key = []

        # Add questions without marking correct answers
        for idx, question in enumerate(questions, 1):
            # Question number
            header = doc.add_paragraph()
            header_run = header.add_run(f"Câu {idx}. ")
            header_run.bold = True
            header.add_run(question.content)

            # Answer options (without highlighting correct)
            answers = question.answers or []
            if answers:
                for opt_idx, option in enumerate(answers):
                    label = option_labels[opt_idx] if opt_idx < len(option_labels) else str(opt_idx + 1)
                    doc.add_paragraph(f"    {label}. {option.content}")

                # Record correct answer
                correct = [
                    option_labels[opt_idx]
                    for opt_idx, opt in enumerate(answers)
                    if opt.is_correct and opt_idx < len(option_labels)
                ]
                answer_key.append((idx, ", ".join(correct) if correct else "N/A"))

            doc.add_paragraph()

        # Add answer key section
        if include_answer_sheet and answer_key:
            doc.add_page_break()
            answer_title = doc.add_heading("ĐÁP ÁN", 1)
            answer_title.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # Create answer table (5 columns)
            table = doc.add_table(rows=1, cols=5)
            table.style = 'Table Grid'

            # Header row
            header_cells = table.rows[0].cells
            for i, header_text in enumerate(["Câu", "Đáp án", "Câu", "Đáp án", ""]):
                header_cells[i].text = header_text

            # Fill answers
            for i in range(0, len(answer_key), 2):
                row = table.add_row().cells
                row[0].text = str(answer_key[i][0])
                row[1].text = answer_key[i][1]
                if i + 1 < len(answer_key):
                    row[2].text = str(answer_key[i + 1][0])
                    row[3].text = answer_key[i + 1][1]

        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer
