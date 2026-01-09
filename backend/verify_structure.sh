#!/bin/bash

echo "==================================================="
echo "BACKEND STRUCTURE VERIFICATION"
echo "==================================================="
echo ""

echo "📊 FILE STATISTICS"
echo "---------------------------------------------------"
echo "Total Python files: $(find app -name "*.py" -type f | wc -l)"
echo "Total directories: $(find app -type d | wc -l)"
echo "Total __pycache__: $(find app -type d -name "__pycache__" 2>/dev/null | wc -l)"
echo "Total .pyc files: $(find app -name "*.pyc" -type f 2>/dev/null | wc -l)"
echo ""

echo "🗂️  MODULE STRUCTURE"
echo "---------------------------------------------------"
modules=("questions" "exams" "classrooms" "auth" "quiz_games" "references" "ai" "analytics" "admin" "shared")
for module in "${modules[@]}"; do
    echo -n "Module: $module - "
    domain_files=$(find app/domain/$module -name "*.py" -type f 2>/dev/null | grep -v __pycache__ | wc -l)
    app_files=$(find app/application/$module -name "*.py" -type f 2>/dev/null | grep -v __pycache__ | wc -l)
    adapter_files=$(find app/adapters -path "*/$module/*" -name "*.py" -type f 2>/dev/null | grep -v __pycache__ | wc -l)
    total=$((domain_files + app_files + adapter_files))
    echo "$total files (Domain: $domain_files, App: $app_files, Adapters: $adapter_files)"
done
echo ""

echo "📁 OLD DIRECTORIES STATUS"
echo "---------------------------------------------------"
echo "app/domain/entities/: $(ls -A app/domain/entities/ 2>/dev/null | wc -l) items"
echo "app/domain/repositories/: $(ls -A app/domain/repositories/ 2>/dev/null | wc -l) items"
echo "app/domain/services/: $(ls -A app/domain/services/ 2>/dev/null | wc -l) items"
echo "app/application/use_cases/: $(ls -A app/application/use_cases/ 2>/dev/null | wc -l) items"
echo "app/adapters/api/routers/: $(ls -A app/adapters/api/routers/ 2>/dev/null | wc -l) items"
echo ""

echo "✅ VERIFICATION COMPLETE"
