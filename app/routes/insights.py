from typing import Dict, Any, List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_db, get_current_user
from app.models.user import User
from app.crud import mood as crud_mood
from app.crud import journal as crud_journal

router = APIRouter(prefix="/insights", tags=["Insights"])

@router.get("/me")
def my_insights(
    days: int = Query(30, ge=7, le=180),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    end = datetime.utcnow()
    start = end - timedelta(days=days)

    moods = crud_mood.get_multi_by_user(db, current_user.id, start, end, 0, 10000)
    # Build date -> list of mood levels
    by_day = {}
    for m in moods:
        d = m.created_at.date()
        by_day.setdefault(d, []).append(m.mood_level)

    # daily avg
    daily = []
    day = start.date()
    while day <= end.date():
        vals = by_day.get(day, [])
        avg = sum(vals) / len(vals) if vals else None
        daily.append((day, avg))
        day += timedelta(days=1)

    # rolling avg (7-day)
    window = 7
    rolling = []
    buf: List[float] = []
    for i,(d,avg) in enumerate(daily):
        if avg is not None:
            buf.append(avg)
        if len(buf) > window:  # pop the earliest if more than window
            if daily[i-window-1][1] is not None:
                buf.pop(0)
        r = (sum(buf)/len(buf)) if buf else None
        rolling.append((d, r))

    # streaks: consecutive days with avg >= 4 (adjust threshold)
    TH = 4
    best = cur = 0
    for _, avg in daily:
        if avg is not None and avg >= TH:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0

    # journaling frequency correlation: % of days with at least one journal entry
    journals = crud_journal.get_multi_by_user(db, current_user.id, None, None, start, end, 0, 10000)
    j_days = {j.created_at.date() for j in journals}
    mood_days = [d for d,_ in daily]
    if mood_days:
        journaling_rate = sum(1 for d in mood_days if d in j_days) / len(mood_days)
    else:
        journaling_rate = 0.0

    return {
        "period_days": days,
        "daily_avg": [{"date": d.isoformat(), "avg": avg} for d,avg in daily],
        "rolling7_avg": [{"date": d.isoformat(), "avg": avg} for d,avg in rolling],
        "streak_best_days": best,
        "journaling_overlap_rate": journaling_rate,  # 0..1
    }
