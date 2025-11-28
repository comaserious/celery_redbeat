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
    print(f"🔥 [user: {username}] cron-task executed — schedule: {schedule_desc}")
    # 실제 필요한 로직 여기에...
    return {"user": username, "schedule": schedule_desc}