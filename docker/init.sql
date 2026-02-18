-- prompt-optimizer 초기 DB 설정
-- docker-compose 최초 실행 시 자동 실행됨

SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 기본 문자셋 확인
ALTER DATABASE prompt_optimizer CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
