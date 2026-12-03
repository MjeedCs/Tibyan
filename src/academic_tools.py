"""Pure, offline calculators. No student data leaves the session."""
from datetime import date, datetime, timezone, timedelta
from math import isfinite

GRADE_POINTS={'A+':5.0,'A':4.75,'B+':4.5,'B':4.0,'C+':3.5,'C':3.0,'D+':2.5,'D':2.0,'F':1.0,'DN':1.0}

def term_gpa(courses, scale=5):
    if scale not in (4,5): raise ValueError('invalid scale')
    courses=list(courses)
    if not courses or any(not isfinite(c) or c<=0 or g not in GRADE_POINTS for c,g in courses): raise ValueError('invalid course')
    return sum(c*(GRADE_POINTS[g]-(5-scale)) for c,g in courses)/sum(c for c,g in courses)

def cumulative_gpa(old_hours, old_gpa, new_hours, new_gpa, scale=5):
    if scale not in (4,5) or not all(isfinite(x) for x in (old_hours,old_gpa,new_hours,new_gpa)) or old_hours<0 or new_hours<=0 or not 0<=old_gpa<=scale or not 0<=new_gpa<=scale: raise ValueError('invalid GPA input')
    return (old_hours*old_gpa+new_hours*new_gpa)/(old_hours+new_hours)

# Attendance thresholds confirmed by the project owner; not independently
# verified as a current university regulation. Both denial boundaries are inclusive.
from fractions import Fraction
from math import ceil

DEFAULT_TEACHING_WEEKS = 15

def _absence_status(total, unexcused, excused):
    return ('denial' if unexcused*4 >= total or (unexcused+excused)*2 >= total
            else 'warning' if unexcused*5 >= total else 'below_warning')

def absence(total, unexcused, excused=0):
    if not all(isfinite(x) for x in (total,unexcused,excused)) or total<=0 or min(unexcused,excused)<0 or unexcused+excused>total: raise ValueError('invalid contact hours')
    total,unexcused,excused=map(lambda x: Fraction(str(x)),(total,unexcused,excused))
    if unexcused+excused>total: raise ValueError('invalid contact hours')
    return float(100*unexcused/total),float(100*(total-unexcused-excused)/total),_absence_status(total,unexcused,excused)

def lecture_absence(groups):
    """Calculate from (planned meetings, hours per meeting, unexcused, excused).

    Remaining counts are hypothetical absences of one type in one slot only.
    Contact-hour weighting and exact fractions preserve inclusive thresholds.
    """
    total = unexcused = excused = Fraction(0)
    planned = missed = 0
    slots = []
    for count, duration, u, e in groups:
        if any(type(n) is not int or n < 0 for n in (count, u, e)) or u+e>count:
            raise ValueError('invalid lecture counts')
        try:
            hours=Fraction(str(duration))
        except (ValueError, ZeroDivisionError, OverflowError) as err:
            raise ValueError('invalid duration') from err
        if hours <= 0:
            raise ValueError('invalid duration')
        slots.append((count-u-e, hours))
        planned += count; missed += u+e
        total += count*hours; unexcused += u*hours; excused += e*hours
    if total <= 0:
        raise ValueError('no scheduled lectures')
    status=_absence_status(total,unexcused,excused)
    u_denied=unexcused*4>=total
    total_denied=(unexcused+excused)*2>=total
    budget_u=total/4-unexcused
    budget_total=total/2-unexcused-excused
    budget_warning=total/5-unexcused
    remaining=[]
    for available,duration in slots:
        def until(budget):
            n=max(0,ceil(budget/duration))
            return n if n<=available else None
        def safe(budget):
            return min(available,max(0,ceil(budget/duration)-1))
        remaining.append({'safe_unexcused':0 if status=='denial' else safe(min(budget_u,budget_total)),
                          'safe_excused':0 if status=='denial' else safe(budget_total),
                          'until_denial_unexcused':0 if status=='denial' else until(min(budget_u,budget_total)),
                          'until_denial_excused':0 if status=='denial' else until(budget_total),
                          'until_warning':until(budget_warning)})
    return {'planned':planned,'missed':missed,'total_hours':float(total),
            'remaining':remaining,'excused_pct':float(100*excused/total),
            'missed_hours':float(unexcused+excused),
            'unexcused_pct':float(100*unexcused/total),
            'absence_pct':float(100*(unexcused+excused)/total),
            'attendance_pct':float(100*(total-unexcused-excused)/total),
            'unexcused_denied':u_denied,'total_denied':total_denied,'status':status}

def scheduled_lecture_absence(weeks, slots):
    """From actual contact-hour schedule; only excluded, non-replaced meetings
    that do not count in the official denominator may be subtracted.

    slots: (weekly meetings, hours per meeting, excluded meetings, unexcused, excused).
    """
    if type(weeks) is not int or weeks <= 0:
        raise ValueError('invalid teaching weeks')
    groups=[]
    excluded=0
    for weekly, duration, removed, u, e in slots:
        if type(weekly) is not int or weekly <= 0 or type(removed) is not int or not 0 <= removed <= weeks*weekly:
            raise ValueError('invalid excluded lectures')
        groups.append((weeks*weekly-removed,duration,u,e))
        excluded += removed
    result=lecture_absence(groups)
    result['excluded']=excluded
    return result, groups


def saudi_today():
    return datetime.now(timezone(timedelta(hours=3))).date()

def indicative_stipend(today=None):
    today=today or saudi_today(); candidate=today.replace(day=27)
    if candidate<today:
        candidate=date(today.year+(today.month==12), today.month%12+1,27)
    return candidate,(candidate-today).days

# Full university-issued 1448 AH calendar, transcribed from supplied PDF pp. 1–2.
import json
from pathlib import Path
CALENDAR_EVENTS=json.loads((Path(__file__).resolve().parents[1]/'data'/'calendar_1448.json').read_text(encoding='utf-8'))
CALENDAR=[(e['ar'],e['en'],e['start'],e['end']) for e in CALENDAR_EVENTS]
def calendar_status(start,end,today=None):
    today=(today or saudi_today()).isoformat()
    return 'past' if today>end else ('upcoming' if today<start else 'active')
