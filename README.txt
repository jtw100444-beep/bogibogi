독터뷰 QR 참여 플랫폼

1. Python 3 설치 후 이 폴더에서 터미널을 엽니다.
macOS/Linux: ADMIN_PASSWORD='나만의충분히긴비밀번호' python3 server.py
Windows PowerShell: $env:ADMIN_PASSWORD='나만의충분히긴비밀번호'; python server.py
2. 관리자: http://localhost:8000/?mode=admin
3. 참여자: http://localhost:8000/?mode=survey
4. 외부 참여: Python 서버를 지원하는 웹 호스팅에 폴더를 배포하고 시작 명령을 python server.py 로 설정합니다. ADMIN_PASSWORD(8자 이상, 길고 고유하게), SESSION_SECRET(무작위 긴 문자열), SECURE_COOKIE=1, DB_PATH(영구 디스크 내 파일 경로)를 환경변수로 설정하고 HTTPS 주소를 발급받습니다. 호스팅 업체가 제공하는 PORT를 사용합니다. 정적 HTML 전용 호스팅은 불가합니다.
5. 공개 주소 뒤에 /?mode=admin 을 붙여 관리자 로그인 후 QR 스튜디오에서 공개 참여 주소를 확인하고 QR 포스터 저장. 다른 스마트폰(모바일 데이터)으로 테스트 제출 후 관리자 응답이 추가되는지 확인합니다.
6. 응답은 SQLite 파일에 저장됩니다. 운영 시 영구 디스크 및 정기 백업이 필요합니다. 개인정보 수집 안내(운영자, 보관기간, 문의처, 동의 등)를 확정하고 화면에 반영한 후 공개하세요. 공개 행사 전 스팸 차단 및 접속 제한도 호스팅에서 설정하세요.

기존 디자인 및 6단계 질문 유지. 외부 CDN 접근 필요. 공개 서버에 배포하지 않은 상태이며, 로컬 주소로는 외부 스마트폰 접속이 되지 않습니다. 관리자 화면 5초 간격 갱신. 기존 로컬/Firebase 응답은 자동 이전되지 않습니다.
