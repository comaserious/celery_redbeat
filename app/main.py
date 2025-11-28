# from fastapi import FastAPI
# from redbeat import RedBeatSchedulerEntry
# from datetime import timedelta
# from .celery_app import celery_app



# @app.post("/schedule")
# async def schedule_job():
#     entry = RedBeatSchedulerEntry(
#         name="test_beat_job",
#         task="app.tasks.test_beat_task",
#         schedule=timedelta(seconds=10),   # 10초마다 실행
#         app=celery_app
#     )
#     entry.save()  # redis에 저장
#     return {"message": "스케줄 등록 완료"}

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from datetime import timedelta
from redbeat import RedBeatSchedulerEntry
from celery.schedules import crontab
from .celery_app import celery_app

app = FastAPI()

class ScheduleRequest(BaseModel):
    username: str
    interval_seconds: int

@app.post("/schedule")
async def add_schedule(req: ScheduleRequest):
    # 스케줄 이름(키)는 사용자이름 포함 + timestamp 등으로 유니크하게
    name = f"user_{req.username}_every_{req.interval_seconds}s"
    entry = RedBeatSchedulerEntry(
        name=name,
        task="app.tasks.user_periodic_task",
        schedule=timedelta(seconds=req.interval_seconds),
        args=[req.username, req.interval_seconds],
        app=celery_app
    )
    entry.save()
    return {"message": "스케줄 등록됨", "schedule_name": name}

@app.delete("/schedule")
async def delete_schedule(username: str, interval_seconds: int):
    name = f"user_{username}_every_{interval_seconds}s"
    key = entry_key = f"redbeat:{name}"
    try:
        entry = RedBeatSchedulerEntry.from_key(key, app=celery_app)
    except KeyError:
        return {"message": "삭제할 스케줄이 없음", "schedule_name": name}

    entry.delete()
    return {"message": "스케줄 삭제됨", "schedule_name": name}


class CronSchedule(BaseModel):
    username: str
    # 예: hour=9, minute=0  또는 day_of_week="monday"
    minute: Optional[str] = "0"
    hour: Optional[str] = "0"
    day_of_week: Optional[str] = "*"
    day_of_month: Optional[str] = "*"
    month_of_year: Optional[str] = "*"

def make_schedule_name(username: str, minute: str, hour: str,
                       day_of_week: str, day_of_month: str, month_of_year: str):
    # 이름 규칙: user_{username}_cron_{뭔가}
    return f"user_{username}_cron_{day_of_week}_{hour}h{minute}m"

@app.post("/schedule/cron")
async def add_cron_schedule(s: CronSchedule):
    name = make_schedule_name(s.username, s.minute, s.hour,
                              s.day_of_week, s.day_of_month, s.month_of_year)
    entry = RedBeatSchedulerEntry(
        name=name,
        task="app.tasks.user_cron_task",
        schedule=crontab(
            minute=s.minute,
            hour=s.hour,
            day_of_week=s.day_of_week,
            day_of_month=s.day_of_month,
            month_of_year=s.month_of_year
        ),
        args=[s.username, f"cron: {s.minute} {s.hour} {s.day_of_week} {s.day_of_month} {s.month_of_year}"],
        app=celery_app
    )
    entry.save()
    return {"message": "cron 스케줄 등록됨", "schedule_name": name}

@app.delete("/schedule/cron")
async def delete_cron_schedule(username: str, 
                               minute: str, hour: str,
                               day_of_week: str = "*",
                               day_of_month: str = "*", month_of_year: str = "*"):
    name = make_schedule_name(username, minute, hour, day_of_week, day_of_month, month_of_year)
    key = f"redbeat:{name}"
    try:
        entry = RedBeatSchedulerEntry.from_key(key, app=celery_app)
    except KeyError:
        raise HTTPException(status_code=404, detail="스케줄 없음")
    entry.delete()
    return {"message": "cron 스케줄 삭제됨", "schedule_name": name}

@app.get("/schedule/cron/list")
async def list_cron_schedules():
    # 단순히 Redis의 redbeat schedule 목록 raw 출력 (예제용)
    from redis import Redis
    r = Redis(host="redis", port=6379, db=3)  # RedBeat schedule DB
    keys = r.keys("redbeat:*")
    return {"schedules": [k.decode() for k in keys]}