#!/bin/bash

echo "=================================================="
echo "LLM & RAG MODULE VERIFICATION"
echo "=================================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
PASSED=0
FAILED=0

# Function to test import
test_import() {
    local import_cmd="$1"
    local description="$2"

    echo -n "Testing: $description... "

    if python -c "$import_cmd" 2>/dev/null; then
        echo -e "${GREEN}✓ PASSED${NC}"
        ((PASSED++))
    else
        echo -e "${RED}✗ FAILED${NC}"
        ((FAILED++))
        python -c "$import_cmd" 2>&1 | head -3
    fi
}

echo "📦 LLM MODULE TESTS"
echo "--------------------------------------------------"
test_import "from app.infrastructure.llm import LLMManager" "LLMManager import"
test_import "from app.infrastructure.llm import BaseLLM" "BaseLLM import"
test_import "from app.infrastructure.llm import GeminiProvider" "GeminiProvider import"
test_import "from app.infrastructure.llm import OpenAIProvider" "OpenAIProvider import"
test_import "from app.infrastructure.llm import OpenRouterProvider" "OpenRouterProvider import"
test_import "from app.infrastructure.llm.providers import GeminiProvider" "Providers submodule"
test_import "from app.infrastructure.llm import LLMConfig" "LLMConfig import"
test_import "from app.infrastructure.llm import LLMException" "LLMException import"

echo ""
echo "📊 RAG MODULE TESTS"
echo "--------------------------------------------------"
test_import "from app.infrastructure.rag.config import IngestConfig" "IngestConfig import"
test_import "from app.infrastructure.rag.config import QueryConfig" "QueryConfig import"
test_import "from app.infrastructure.rag.pipeline import ingest_corpus" "ingest_corpus import"
test_import "from app.infrastructure.rag.query import retrieve" "retrieve import"
test_import "from app.infrastructure.rag.graph import GraphWriter" "GraphWriter import"
test_import "from app.infrastructure.rag.chunker import chunk_text" "chunk_text import"
test_import "from app.infrastructure.rag.loaders import load_documents" "load_documents import"

echo ""
echo "🔗 INTEGRATION TESTS"
echo "--------------------------------------------------"
test_import "from app.domain.ai.services.rag_service import extract_text_from_file; print('OK')" "RAG service integration" || echo -e "${YELLOW}  (Expected: May fail due to missing pytesseract)${NC}"

echo ""
echo "📁 FILE STRUCTURE VERIFICATION"
echo "--------------------------------------------------"

check_file() {
    local file="$1"
    local description="$2"

    echo -n "Checking: $description... "

    if [ -f "$file" ]; then
        echo -e "${GREEN}✓ EXISTS${NC}"
        ((PASSED++))
    else
        echo -e "${RED}✗ MISSING${NC}"
        ((FAILED++))
    fi
}

check_file "app/infrastructure/llm/__init__.py" "LLM __init__.py"
check_file "app/infrastructure/llm/manager.py" "LLM manager.py"
check_file "app/infrastructure/llm/providers/gemini_provider.py" "Gemini provider"
check_file "app/infrastructure/rag/__init__.py" "RAG __init__.py"
check_file "app/infrastructure/rag/pipeline.py" "RAG pipeline.py"
check_file "app/infrastructure/llm/README.md" "LLM README"
check_file "app/infrastructure/rag/README.md" "RAG README"

echo ""
echo "📝 SYNTAX CHECK"
echo "--------------------------------------------------"

echo -n "Compiling LLM module... "
if python -m compileall -q app/infrastructure/llm 2>/dev/null; then
    echo -e "${GREEN}✓ PASSED${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗ FAILED${NC}"
    ((FAILED++))
fi

echo -n "Compiling RAG module... "
if python -m compileall -q app/infrastructure/rag 2>/dev/null; then
    echo -e "${GREEN}✓ PASSED${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗ FAILED${NC}"
    ((FAILED++))
fi

echo ""
echo "=================================================="
echo "SUMMARY"
echo "=================================================="
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}❌ Some tests failed. Please review the errors above.${NC}"
    exit 1
fi
