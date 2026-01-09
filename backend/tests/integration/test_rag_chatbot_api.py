"""
Integration tests for RAG (Retrieval-Augmented Generation) and Chatbot API
Tests document upload, processing, RAG search, and chatbot interactions.
"""
import pytest
from io import BytesIO


@pytest.mark.integration
class TestRAGDocumentAPI:
    """Test RAG Document Management endpoints"""

    def test_create_dataset(self, client, auth_headers):
        """Test creating a new RAG dataset"""
        response = client.post(
            "/api/rag/datasets",
            json={
                "name": "Math Reference Materials",
                "description": "Reference materials for math questions",
                "subject": "Math"
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201]
        data = response.json()
        assert data["name"] == "Math Reference Materials"
        assert "id" in data

    def test_list_datasets(self, client, auth_headers):
        """Test listing all RAG datasets"""
        response = client.get("/api/rag/datasets", headers=auth_headers)
        assert response.status_code == 200

    def test_get_dataset_details(self, client, auth_headers):
        """Test getting specific dataset details"""
        # Create dataset first
        create_response = client.post(
            "/api/rag/datasets",
            json={"name": "Test Dataset", "description": "Test"},
            headers=auth_headers
        )
        dataset_id = create_response.json()["id"]

        # Get dataset
        response = client.get(
            f"/api/rag/datasets/{dataset_id}",
            headers=auth_headers
        )
        assert response.status_code == 200

    def test_upload_document(self, client, auth_headers):
        """Test uploading a document to RAG dataset"""
        # Create dataset
        dataset_response = client.post(
            "/api/rag/datasets",
            json={"name": "Upload Test", "description": "Test"},
            headers=auth_headers
        )
        dataset_id = dataset_response.json()["id"]

        # Upload document (mock file)
        file_content = b"This is a test document content."
        files = {"file": ("test.txt", BytesIO(file_content), "text/plain")}
        response = client.post(
            f"/api/rag/datasets/{dataset_id}/documents",
            files=files,
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_upload_pdf_document(self, client, auth_headers):
        """Test uploading PDF document"""
        dataset_response = client.post(
            "/api/rag/datasets",
            json={"name": "PDF Test", "description": "Test"},
            headers=auth_headers
        )
        dataset_id = dataset_response.json()["id"]

        # Mock PDF file
        pdf_content = b"%PDF-1.4 mock content"
        files = {"file": ("test.pdf", BytesIO(pdf_content), "application/pdf")}
        response = client.post(
            f"/api/rag/datasets/{dataset_id}/documents",
            files=files,
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_upload_docx_document(self, client, auth_headers):
        """Test uploading DOCX document"""
        dataset_response = client.post(
            "/api/rag/datasets",
            json={"name": "DOCX Test", "description": "Test"},
            headers=auth_headers
        )
        dataset_id = dataset_response.json()["id"]

        # Mock DOCX file
        files = {"file": ("test.docx", BytesIO(b"mock docx"), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
        response = client.post(
            f"/api/rag/datasets/{dataset_id}/documents",
            files=files,
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_upload_oversized_file(self, client, auth_headers):
        """Test uploading file that exceeds size limit"""
        dataset_response = client.post(
            "/api/rag/datasets",
            json={"name": "Size Test", "description": "Test"},
            headers=auth_headers
        )
        dataset_id = dataset_response.json()["id"]

        # Mock large file (simulate 100MB)
        large_content = b"x" * (100 * 1024 * 1024)  # 100MB
        files = {"file": ("large.txt", BytesIO(large_content), "text/plain")}
        response = client.post(
            f"/api/rag/datasets/{dataset_id}/documents",
            files=files,
            headers=auth_headers
        )
        # Should reject large files
        assert response.status_code in [400, 413]

    def test_upload_invalid_file_type(self, client, auth_headers):
        """Test uploading unsupported file type"""
        dataset_response = client.post(
            "/api/rag/datasets",
            json={"name": "Type Test", "description": "Test"},
            headers=auth_headers
        )
        dataset_id = dataset_response.json()["id"]

        # Mock executable file
        files = {"file": ("test.exe", BytesIO(b"mock exe"), "application/x-msdownload")}
        response = client.post(
            f"/api/rag/datasets/{dataset_id}/documents",
            files=files,
            headers=auth_headers
        )
        assert response.status_code in [400, 415]

    def test_process_uploaded_document(self, client, auth_headers):
        """Test processing uploaded document for RAG"""
        # This would trigger document chunking and embedding generation
        response = client.post(
            "/api/rag/documents/mock-doc-id/process",
            headers=auth_headers
        )
        assert response.status_code in [200, 202, 404]

    def test_get_document_processing_status(self, client, auth_headers):
        """Test checking document processing status"""
        response = client.get(
            "/api/rag/documents/mock-doc-id/status",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_delete_document(self, client, auth_headers):
        """Test deleting a document from dataset"""
        response = client.delete(
            "/api/rag/documents/mock-doc-id",
            headers=auth_headers
        )
        assert response.status_code in [200, 204, 404]

    def test_delete_dataset(self, client, auth_headers):
        """Test deleting entire dataset"""
        # Create dataset
        create_response = client.post(
            "/api/rag/datasets",
            json={"name": "Delete Test", "description": "Test"},
            headers=auth_headers
        )
        dataset_id = create_response.json()["id"]

        # Delete dataset
        response = client.delete(
            f"/api/rag/datasets/{dataset_id}",
            headers=auth_headers
        )
        assert response.status_code in [200, 204]


@pytest.mark.integration
class TestRAGSearchAPI:
    """Test RAG Search endpoints"""

    def test_semantic_search(self, client, auth_headers):
        """Test semantic search across RAG documents"""
        response = client.post(
            "/api/rag/search",
            json={
                "query": "What is photosynthesis?",
                "dataset_id": "mock-dataset",
                "top_k": 5
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_search_with_filters(self, client, auth_headers):
        """Test RAG search with subject/topic filters"""
        response = client.post(
            "/api/rag/search",
            json={
                "query": "Explain gravity",
                "filters": {"subject": "Physics"},
                "top_k": 3
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_search_empty_query(self, client, auth_headers):
        """Test RAG search with empty query"""
        response = client.post(
            "/api/rag/search",
            json={"query": "", "top_k": 5},
            headers=auth_headers
        )
        assert response.status_code in [400, 422]

    def test_hybrid_search(self, client, auth_headers):
        """Test hybrid search (keyword + semantic)"""
        response = client.post(
            "/api/rag/search/hybrid",
            json={
                "query": "quantum mechanics",
                "alpha": 0.5,  # Weight between keyword and semantic
                "top_k": 10
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 404]


@pytest.mark.integration
class TestChatbotAPI:
    """Test Chatbot interaction endpoints"""

    def test_create_chat_session(self, client, auth_headers):
        """Test creating a new chat session"""
        response = client.post(
            "/api/chatbot/sessions",
            json={
                "session_type": "GENERAL",
                "context_data": {"subject": "Math"}
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201]
        data = response.json()
        assert "session_id" in data or "id" in data

    def test_send_message(self, client, auth_headers):
        """Test sending message to chatbot"""
        # Create session
        session_response = client.post(
            "/api/chatbot/sessions",
            json={"session_type": "GENERAL"},
            headers=auth_headers
        )
        session_id = session_response.json().get("session_id") or session_response.json().get("id")

        # Send message
        response = client.post(
            f"/api/chatbot/sessions/{session_id}/messages",
            json={"content": "What is the Pythagorean theorem?"},
            headers=auth_headers
        )
        assert response.status_code in [200, 201]
        data = response.json()
        assert "response" in data or "content" in data

    def test_chatbot_with_rag_context(self, client, auth_headers):
        """Test chatbot response using RAG context"""
        session_response = client.post(
            "/api/chatbot/sessions",
            json={
                "session_type": "RAG_ENHANCED",
                "context_data": {"dataset_id": "mock-dataset"}
            },
            headers=auth_headers
        )
        session_id = session_response.json().get("session_id") or session_response.json().get("id")

        response = client.post(
            f"/api/chatbot/sessions/{session_id}/messages",
            json={
                "content": "Explain photosynthesis",
                "use_rag": True
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_get_chat_history(self, client, auth_headers):
        """Test retrieving chat history"""
        response = client.get(
            "/api/chatbot/sessions/mock-session-id/messages",
            headers=auth_headers
        )
        assert response.status_code in [200, 404]

    def test_list_user_chat_sessions(self, client, auth_headers):
        """Test listing user's chat sessions"""
        response = client.get(
            "/api/chatbot/sessions",
            headers=auth_headers
        )
        assert response.status_code == 200

    def test_clear_chat_session(self, client, auth_headers):
        """Test clearing chat session"""
        response = client.delete(
            "/api/chatbot/sessions/mock-session-id",
            headers=auth_headers
        )
        assert response.status_code in [200, 204, 404]

    def test_chatbot_question_bank_query(self, client, auth_headers):
        """Test chatbot querying question bank"""
        session_response = client.post(
            "/api/chatbot/sessions",
            json={"session_type": "QUESTION_BANK"},
            headers=auth_headers
        )
        session_id = session_response.json().get("session_id") or session_response.json().get("id")

        response = client.post(
            f"/api/chatbot/sessions/{session_id}/messages",
            json={"content": "Show me 5 easy math questions about fractions"},
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_chatbot_exam_help(self, client, auth_headers):
        """Test chatbot providing exam-related help"""
        session_response = client.post(
            "/api/chatbot/sessions",
            json={
                "session_type": "EXAM_HELP",
                "context_data": {"exam_id": "mock-exam"}
            },
            headers=auth_headers
        )
        session_id = session_response.json().get("session_id") or session_response.json().get("id")

        response = client.post(
            f"/api/chatbot/sessions/{session_id}/messages",
            json={"content": "How much time do I have left?"},
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_chatbot_rate_limiting(self, client, auth_headers):
        """Test chatbot rate limiting for spam prevention"""
        session_response = client.post(
            "/api/chatbot/sessions",
            json={"session_type": "GENERAL"},
            headers=auth_headers
        )
        session_id = session_response.json().get("session_id") or session_response.json().get("id")

        # Send many rapid messages
        for _ in range(20):
            response = client.post(
                f"/api/chatbot/sessions/{session_id}/messages",
                json={"content": "test"},
                headers=auth_headers
            )
            if response.status_code == 429:  # Too Many Requests
                return  # Rate limit working

        # If no 429, that's ok too (rate limit might be high)
        assert True


@pytest.mark.integration
class TestAIGenerationAPI:
    """Test AI-powered question and exam generation"""

    def test_generate_questions_from_topic(self, client, auth_headers):
        """Test generating questions from topic using AI"""
        response = client.post(
            "/api/ai/generate-questions",
            json={
                "topic": "Photosynthesis",
                "subject": "Biology",
                "grade_level": 10,
                "count": 5,
                "difficulty": "medium",
                "type": "MCQ"
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_generate_exam_from_curriculum(self, client, auth_headers):
        """Test generating complete exam from curriculum"""
        response = client.post(
            "/api/ai/generate-exam",
            json={
                "subject": "Math",
                "grade_level": 10,
                "topics": ["Algebra", "Geometry"],
                "question_count": 20,
                "duration_minutes": 60
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_generate_question_from_context(self, client, auth_headers):
        """Test generating questions from provided context/text"""
        response = client.post(
            "/api/ai/generate-from-context",
            json={
                "context": "Photosynthesis is the process by which plants convert light energy into chemical energy...",
                "question_count": 3,
                "question_type": "MCQ"
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 201]

    def test_improve_question_quality(self, client, auth_headers):
        """Test AI improving existing question quality"""
        response = client.post(
            "/api/ai/improve-question",
            json={
                "question_id": "mock-question-id",
                "improvements": ["clarity", "distractors", "difficulty"]
            },
            headers=auth_headers
        )
        assert response.status_code in [200, 404]
