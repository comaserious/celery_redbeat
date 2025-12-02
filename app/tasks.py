from app.celery_app import celery_app

@celery_app.task
def test_beat_task():
    print("🔥 주기적 작업 실행됨!")
    return "done"

from .celery_app import celery_app

@celery_app.task(bind=True)
def user_periodic_task(self, username: str, interval_seconds: int):
    print(f"🔥 [user: {username}] periodic task executed — interval: {interval_seconds} seconds")
    # 실제 로직 넣기
    return {"user": username, "interval": interval_seconds}

@celery_app.task(bind=True)
def user_cron_task(self, username: str, schedule_desc: str):
    # schedule_desc: 예: "daily 09:00", "mon 14:30", etc. 사용자 입력 설명 문자열
    
    # ===== 로그 (print) =====
    # print()는 콘솔에 출력 → docker logs celery_worker로 확인
    # 실시간으로 실행 상태를 확인하는 용도
    print(f"🔥 [user: {username}] cron-task executed — schedule: {schedule_desc}")
    
    # 실제 필요한 로직 여기에...
    # 예: 데이터베이스 작업, API 호출, 파일 처리 등
    
    # ===== return 값 (태스크 결과) =====
    # return은 Redis 백엔드에 저장되는 태스크 실행 결과 데이터
    # 로그가 아니라 "태스크가 반환한 데이터"를 저장하는 것
    # 
    # 용도:
    # 1. 태스크 ID로 나중에 결과 조회: result.get() 또는 result.result
    # 2. 태스크 체이닝: 이 결과를 다음 태스크의 입력으로 사용
    # 3. 모니터링 도구(Flower 등)에서 실행 결과 확인
    # 4. 비동기 작업의 결과를 나중에 가져오기
    #
    # RedBeat 스케줄러의 경우:
    # - 자동 실행되므로 직접 조회는 드물지만
    # - 결과는 Redis에 저장되므로 필요시 조회 가능
    # - 로그 확인용이 아니라 "태스크 실행 결과 데이터" 저장용
    return {"user": username, "schedule": schedule_desc, "status": "completed"}