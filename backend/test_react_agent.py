"""
Test script for ReactAgent Question Generation
Run this after setting up OPENROUTER_API_KEY and GOOGLE_API_KEY in .env
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.services.questions.react_agent_question_service import ReactAgentQuestionService


def test_react_agent_basic():
    """Test basic ReactAgent question generation without RAG"""

    # Setup database session
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:1805/testbank")
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()

    try:
        # Create service
        service = ReactAgentQuestionService(db)

        print("=" * 80)
        print("Testing ReactAgent - Basic Generation (No RAG)")
        print("=" * 80)

        # Test parameters - you need to replace these with actual IDs from your database
        test_topic_id = "your-topic-uuid-here"  # Replace with actual topic ID

        # Generate 1 question
        questions = service.generate_questions_with_agent(
            topic_id=test_topic_id,
            bloom_level="understand",
            q_type="single_choice",
            num_questions=1,
            context="Câu hỏi về khái niệm cơ bản",
            use_document=False
        )

        print(f"\n✓ Generated {len(questions)} question(s)")

        for i, q in enumerate(questions, 1):
            print(f"\n{'='*60}")
            print(f"Question {i}:")
            print(f"{'='*60}")
            print(f"Content: {q['content']}")
            print(f"Answers:")
            for j, ans in enumerate(q['answers'], 1):
                mark = "✓" if ans['is_correct'] else "✗"
                print(f"  {j}. [{mark}] {ans['content']}")

        return True

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


def test_react_agent_with_rag():
    """Test ReactAgent with uploaded document RAG"""

    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:1805/testbank")
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()

    try:
        service = ReactAgentQuestionService(db)

        print("\n" + "=" * 80)
        print("Testing ReactAgent - With Regular RAG (Uploaded Document)")
        print("=" * 80)

        # Sample document content
        document_content = """
        Python là một ngôn ngữ lập trình bậc cao, thông dịch và hướng đối tượng.
        Python được tạo ra bởi Guido van Rossum và ra mắt lần đầu vào năm 1991.

        Ưu điểm của Python:
        1. Cú pháp đơn giản, dễ học và dễ đọc
        2. Thư viện phong phú với nhiều module có sẵn
        3. Hỗ trợ đa nền tảng (Windows, Linux, macOS)
        4. Cộng đồng người dùng lớn và tài liệu phong phú

        Python được sử dụng rộng rãi trong:
        - Phát triển web (Django, Flask)
        - Khoa học dữ liệu và Machine Learning
        - Tự động hóa và scripting
        - Phát triển ứng dụng desktop
        """

        test_topic_id = "your-topic-uuid-here"  # Replace with actual topic ID

        questions = service.generate_questions_with_agent(
            topic_id=test_topic_id,
            bloom_level="apply",
            q_type="single_choice",
            num_questions=1,
            context="Tạo câu hỏi về ứng dụng thực tế của Python",
            use_document=True,
            document_mode="upload",
            document_content=document_content
        )

        print(f"\n✓ Generated {len(questions)} question(s) using RAG")

        for i, q in enumerate(questions, 1):
            print(f"\n{'='*60}")
            print(f"Question {i}:")
            print(f"{'='*60}")
            print(f"Content: {q['content']}")
            print(f"Answers:")
            for j, ans in enumerate(q['answers'], 1):
                mark = "✓" if ans['is_correct'] else "✗"
                print(f"  {j}. [{mark}] {ans['content']}")

        return True

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


def test_react_agent_with_graph_rag():
    """Test ReactAgent with GraphRAG"""

    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:1805/testbank")
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()

    try:
        service = ReactAgentQuestionService(db)

        print("\n" + "=" * 80)
        print("Testing ReactAgent - With GraphRAG (Reference Library)")
        print("=" * 80)

        test_topic_id = "your-topic-uuid-here"  # Replace with actual topic ID
        test_library_id = "your-library-uuid-here"  # Replace with actual library ID

        questions = service.generate_questions_with_agent(
            topic_id=test_topic_id,
            bloom_level="analyze",
            q_type="single_choice",
            num_questions=1,
            context="Câu hỏi phân tích dựa trên tài liệu tham khảo",
            use_document=True,
            document_mode="reference_library",
            library_id=test_library_id
        )

        print(f"\n✓ Generated {len(questions)} question(s) using GraphRAG")

        for i, q in enumerate(questions, 1):
            print(f"\n{'='*60}")
            print(f"Question {i}:")
            print(f"{'='*60}")
            print(f"Content: {q['content']}")
            print(f"Answers:")
            for j, ans in enumerate(q['answers'], 1):
                mark = "✓" if ans['is_correct'] else "✗"
                print(f"  {j}. [{mark}] {ans['content']}")

        return True

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        db.close()


def check_environment():
    """Check if required environment variables are set"""
    print("Checking environment variables...")

    required_vars = {
        "OPENROUTER_API_KEY": "OpenRouter API key (for both ChatGPT and Gemini)",
        "DATABASE_URL": "PostgreSQL connection string"
    }

    optional_vars = {
        "NEO4J_URI": "Neo4j connection (for GraphRAG)",
        "NEO4J_USER": "Neo4j username",
        "NEO4J_PASSWORD": "Neo4j password"
    }

    missing = []
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value:
            # Mask API keys
            if "KEY" in var:
                masked = value[:10] + "..." + value[-4:] if len(value) > 14 else "***"
                print(f"  ✓ {var}: {masked}")
            else:
                print(f"  ✓ {var}: {value}")
        else:
            print(f"  ✗ {var}: NOT SET ({description})")
            missing.append(var)

    # Check optional variables
    print("\nOptional variables (for GraphRAG):")
    for var, description in optional_vars.items():
        value = os.getenv(var)
        if value:
            if "PASSWORD" in var:
                print(f"  ✓ {var}: ***")
            else:
                print(f"  ✓ {var}: {value}")
        else:
            print(f"  ⚠ {var}: NOT SET ({description})")

    if missing:
        print(f"\n✗ Missing required environment variables: {', '.join(missing)}")
        print("Please set them in backend/.env file")
        return False

    print("\n✓ All required environment variables are set")
    return True


if __name__ == "__main__":
    print("=" * 80)
    print("ReactAgent Question Generation - Test Suite")
    print("=" * 80)

    # Load environment variables
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / ".env"
    load_dotenv(env_path)

    # Check environment
    if not check_environment():
        print("\n✗ Environment check failed. Exiting.")
        sys.exit(1)

    print("\n" + "=" * 80)
    print("Starting tests...")
    print("=" * 80)

    # Run tests
    tests = [
        ("Basic Generation", test_react_agent_basic),
        ("With Regular RAG", test_react_agent_with_rag),
        # ("With GraphRAG", test_react_agent_with_graph_rag),  # Uncomment to test GraphRAG
    ]

    results = []
    for name, test_func in tests:
        print(f"\n\nRunning: {name}")
        print("-" * 80)
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            results.append((name, False))

    # Summary
    print("\n" + "=" * 80)
    print("Test Results Summary")
    print("=" * 80)

    for name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {name}")

    total = len(results)
    passed = sum(1 for _, success in results if success)
    print(f"\nTotal: {passed}/{total} tests passed")

    sys.exit(0 if passed == total else 1)
