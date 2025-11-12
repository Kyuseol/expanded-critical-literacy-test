@echo off
REM 루트 디렉토리 정리 스크립트

echo 🚀 루트 디렉토리 정리 시작...

REM 데이터베이스 관련 스크립트 이동
echo 📁 데이터베이스 스크립트 이동 중...
move /Y add_sample_data.py scripts\database\ 2>nul
move /Y check_db_questions.py scripts\database\ 2>nul
move /Y db_add_test.py scripts\database\ 2>nul
move /Y db_check.py scripts\database\ 2>nul
move /Y db_check_question.py scripts\database\ 2>nul
move /Y fix_db_questions.py scripts\database\ 2>nul
move /Y sqlite_admin.py scripts\database\ 2>nul

REM 마이그레이션 스크립트 이동
echo 📁 마이그레이션 스크립트 이동 중...
move /Y migrate_backup_data.py scripts\migration\ 2>nul
move /Y migrate_postgres_to_sqlite.py scripts\migration\ 2>nul
move /Y migrate_postgres_to_sqlite_docker.py scripts\migration\ 2>nul
move /Y restore_original_data.py scripts\migration\ 2>nul
move /Y restore_question_12_2.py scripts\migration\ 2>nul

REM 관리자 스크립트 이동
echo 📁 관리자 스크립트 이동 중...
move /Y create_admin.py scripts\admin\ 2>nul
move /Y login_admin.py scripts\admin\ 2>nul
move /Y fix_admin_user.py scripts\admin\ 2>nul
move /Y update_all_questions.py scripts\admin\ 2>nul
move /Y check_admin_db.py scripts\admin\ 2>nul

REM 분석/디버그 스크립트 이동
echo 📁 디버그 스크립트 이동 중...
move /Y analyze_11_3_duplicate.py scripts\debug\ 2>nul
move /Y analyze_html_duplicates.py scripts\debug\ 2>nul
move /Y check_all_duplicates.py scripts\debug\ 2>nul
move /Y check_answers.py scripts\debug\ 2>nul
move /Y check_api.py scripts\debug\ 2>nul
move /Y check_question_6.py scripts\debug\ 2>nul
move /Y check_question_structure.py scripts\debug\ 2>nul
move /Y check_sub_questions.py scripts\debug\ 2>nul
move /Y debug_admin_issue.py scripts\debug\ 2>nul
move /Y debug_api.py scripts\debug\ 2>nul
move /Y comprehensive_duplicate_check.py scripts\debug\ 2>nul
move /Y detailed_duplicate_check.py scripts\debug\ 2>nul

REM fix 스크립트 이동
echo 📁 Fix 스크립트 이동 중...
move /Y fix_10_4_duplicate.py scripts\fix\ 2>nul
move /Y fix_direct.py scripts\fix\ 2>nul
move /Y fix_duplicate_content.py scripts\fix\ 2>nul
move /Y fix_html_content_final.py scripts\fix\ 2>nul
move /Y fix_html_duplicates.py scripts\fix\ 2>nul
move /Y fix_json_format.py scripts\fix\ 2>nul
move /Y fix_jsontype.py scripts\fix\ 2>nul
move /Y fix_models.py scripts\fix\ 2>nul
move /Y fix_question.py scripts\fix\ 2>nul
move /Y fix_simple.py scripts\fix\ 2>nul
move /Y force_fix.py scripts\fix\ 2>nul

REM 테스트 스크립트 이동
echo 📁 테스트 스크립트 이동 중...
move /Y test_api_fixes.py scripts\test\ 2>nul
move /Y test_complete_flow.py scripts\test\ 2>nul
move /Y test_create_question.py scripts\test\ 2>nul
move /Y test_individual_questions.py scripts\test\ 2>nul
move /Y test_orm.py scripts\test\ 2>nul
move /Y test_postgres_connection.py scripts\test\ 2>nul
move /Y api_test.py scripts\test\ 2>nul
move /Y assessment_api_test.py scripts\test\ 2>nul
move /Y assessment_test.py scripts\test\ 2>nul
move /Y final_verification.py scripts\test\ 2>nul
move /Y simple_api_test.py scripts\test\ 2>nul

REM 히스토리 문서 이동
echo 📁 히스토리 문서 이동 중...
move /Y admin_questions_fix_summary.md docs\history\ 2>nul
move /Y final_fix_summary.md docs\history\ 2>nul
move /Y json_parse_fix_summary.md docs\history\ 2>nul
move /Y network_resilience_patch_notes.md docs\history\ 2>nul
move /Y patch_note_20250501.md docs\history\ 2>nul
move /Y sentence_highlight_patch_notes.md docs\history\ 2>nul
move /Y test_summary_report.md docs\history\ 2>nul
move /Y project_status_0429.md docs\history\ 2>nul
move /Y project_status_0430.md docs\history\ 2>nul
move /Y fetch_0517.md docs\history\ 2>nul

REM PRD 문서 이동
echo 📁 PRD 문서 이동 중...
move /Y literacy_PRD_250429.md docs\prd\ 2>nul
move /Y PRD.txt docs\prd\ 2>nul
move /Y PRD_0613 docs\prd\ 2>nul

REM HTML 테스트 파일 이동
echo 📁 HTML 테스트 파일 이동 중...
move /Y admin_test.html archive\html-tests\ 2>nul
move /Y clear_token.html archive\html-tests\ 2>nul
move /Y cors_test.html archive\html-tests\ 2>nul
move /Y questions_test.html archive\html-tests\ 2>nul
move /Y test-cors.html archive\html-tests\ 2>nul
move /Y test-login.html archive\html-tests\ 2>nul

REM API 응답 파일 이동
echo 📁 API 응답 파일 이동 중...
move /Y api_individual_response.json archive\api-responses\ 2>nul
move /Y api_response.json archive\api-responses\ 2>nul
move /Y test_results.json archive\api-responses\ 2>nul

REM 워크스페이스 파일 이동
echo 📁 워크스페이스 파일 이동 중...
move /Y *.code-workspace archive\workspace-files\ 2>nul

REM 기타 파일 이동
echo 📁 기타 파일 이동 중...
move /Y fetch_0501 archive\old-folders\ 2>nul
move /Y fetch_050110 archive\old-folders\ 2>nul
move /Y init.sql archive\old-folders\ 2>nul
move /Y package.json archive\old-folders\ 2>nul

REM src 폴더 이동 (중복 폴더)
if exist src\ (
  echo 📁 중복 src 폴더 이동 중...
  move /Y src archive\old-folders\ 2>nul
)

echo ✅ 루트 디렉토리 정리 완료!
echo.
echo 📊 정리 결과:
echo   - scripts/ : 개발/테스트 스크립트 정리됨
echo   - docs/ : 문서 파일 정리됨
echo   - archive/ : 오래된 파일 보관됨
echo.
pause

