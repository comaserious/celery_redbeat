from celery import Celery

celery_app = Celery(
    "worker",
    broker="redis://redis:6379/0",
    backend="redis://redis:6379/0",
    include=['app.tasks']
)




# celery beat + redbeat 설정
celery_app.conf.beat_scheduler = "redbeat.RedBeatScheduler"
celery_app.conf.redbeat_redis_url = "redis://redis:6379/3"

celery_app.conf.timezone = "Asia/Seoul"
celery_app.conf.enable_utc = False
