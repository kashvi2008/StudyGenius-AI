from datetime import date, datetime, timedelta, time
import re

from django.db import transaction
from django.shortcuts import render
from django.utils import timezone

from .models import Subject, StudySession


START_HOUR = 8
END_HOUR = 22

LUNCH_START = 13
LUNCH_END = 14

DINNER_START = 20
DINNER_END = 21

MAX_SESSION_MINUTES = 120


def _extract_subject_entries(post):
    entries_by_index = {}

    for key in post.keys():
        match = re.match(
            r"subjects\[(\d+)\]\[(name|date|hours|difficulty)\]",
            key
        )

        if not match:
            continue

        index = int(match.group(1))
        field = match.group(2)

        entries_by_index.setdefault(index, {})[field] = post.get(key)

    entries = []

    for index in sorted(entries_by_index):
        item = entries_by_index[index]

        name = str(
            item.get("name", "")
        ).strip()

        exam_date = str(
            item.get("date", "")
        ).strip()

        hours = str(
            item.get("hours", "")
        ).strip()

        difficulty = str(
            item.get("difficulty", "Medium")
        ).strip() or "Medium"

        if name and exam_date and hours:
            entries.append({
                "name": name,
                "exam_date": exam_date,
                "hours": hours,
                "difficulty": difficulty,
            })

    return entries


def _available_blocks():
    return [
        (START_HOUR * 60, LUNCH_START * 60),
        (LUNCH_END * 60, DINNER_START * 60),
        (DINNER_END * 60, END_HOUR * 60),
    ]

def _build_day_schedule(subjects_for_day):

    sessions = []
    blocks = _available_blocks()

    block_index = 0
    current_minute = blocks[0][0]

    for subject in subjects_for_day:

        remaining = subject["hours"] * 60

        while remaining > 0:

            while (
                block_index < len(blocks)
                and current_minute >= blocks[block_index][1]
            ):
                block_index += 1

                if block_index < len(blocks):
                    current_minute = blocks[block_index][0]

            if block_index >= len(blocks):
                return None

            block_end = blocks[block_index][1]
            available = block_end - current_minute

            duration = min(
                remaining,
                available,
                120
            )

            start = current_minute
            end = current_minute + duration

            sessions.append({
                "subject": subject["name"],
                "subject_obj": subject["subject_obj"],
                "difficulty": subject["difficulty"],
                "start_minutes": start,
                "end_minutes": end,
                "duration_minutes": duration,
                "start": f"{start // 60:02d}:{start % 60:02d}",
                "end": f"{end // 60:02d}:{end % 60:02d}",
                "top": start - 480,
                "height": duration,
            })

            remaining -= duration
            current_minute = end

    return sessions

def _build_weeks(timetable):
    if not timetable:
        return []

    first_date = min(
        item["date"]
        for item in timetable
    )

    last_date = max(
        item["date"]
        for item in timetable
    )

    first_monday = (
        first_date
        - timedelta(days=first_date.weekday())
    )

    weeks = []

    current_monday = first_monday

    while current_monday <= last_date:

        days = []

        for offset in range(7):

            current_date = (
                current_monday
                + timedelta(days=offset)
            )

            day_sessions = [
                session
                for session in timetable
                if session["date"] == current_date
            ]

            days.append({
                "date": current_date,
                "sessions": day_sessions,
                "is_today": (
                    current_date == date.today()
                ),
            })

        weeks.append({
            "start": days[0]["date"],
            "end": days[-1]["date"],
            "days": days,
        })

        current_monday += timedelta(days=7)

    return weeks


def planner(request):

    timetable = []
    error = ""

    if request.method == "POST":

        subject_entries = _extract_subject_entries(
            request.POST
        )

        if not subject_entries:
            error = (
                "Please enter at least one complete subject."
            )

        else:

            today = timezone.localdate()

            valid_subjects = []
            validation_errors = []

            for entry in subject_entries:

                try:
                    exam_date = datetime.strptime(
                        entry["exam_date"],
                        "%Y-%m-%d"
                    ).date()

                except ValueError:
                    validation_errors.append(
                        f"Invalid exam date for "
                        f"{entry['name']}."
                    )
                    continue

                try:
                    hours = int(
                        entry["hours"]
                    )

                except (
                    ValueError,
                    TypeError
                ):
                    validation_errors.append(
                        f"Invalid study hours for "
                        f"{entry['name']}."
                    )
                    continue

                if hours < 1 or hours > 12:
                    validation_errors.append(
                        f"Study hours for "
                        f"{entry['name']} "
                        f"must be between 1 and 12."
                    )
                    continue

                if exam_date < today:
                    validation_errors.append(
                        f"Exam date for "
                        f"{entry['name']} "
                        f"has already passed."
                    )
                    continue

                valid_subjects.append({
                    "name": entry["name"],
                    "exam_date": exam_date,
                    "hours": hours,
                    "difficulty": entry["difficulty"],
                })

            if validation_errors:

                error = " ".join(
                    validation_errors
                )

            elif valid_subjects:

                subjects_by_date = {}

                try:

                    with transaction.atomic():

                        StudySession.objects.all().delete()
                        Subject.objects.all().delete()

                        for subject in valid_subjects:

                            subject_obj = Subject.objects.create(
                                name=subject["name"],
                                exam_date=subject["exam_date"],
                                hours_per_day=subject["hours"],
                                difficulty=subject["difficulty"],
                            )

                            current_date = today

                            while (
                                current_date
                                <= subject["exam_date"]
                            ):

                                subjects_by_date.setdefault(
                                    current_date,
                                    []
                                ).append({
                                    "name": subject["name"],
                                    "hours": subject["hours"],
                                    "difficulty": subject["difficulty"],
                                    "subject_obj": subject_obj,
                                })

                                current_date += timedelta(
                                    days=1
                                )

                        generated_schedule = []

                        for current_date in sorted(
                            subjects_by_date
                        ):

                            day_subjects = (
                                subjects_by_date[
                                    current_date
                                ]
                            )

                            day_sessions = (
                                _build_day_schedule(
                                    day_subjects
                                )
                            )

                            if day_sessions is None:

                                raise ValueError(
                                    f"Too many study hours "
                                    f"scheduled for "
                                    f"{current_date.strftime('%d %b %Y')}. "
                                    f"Reduce the hours per day."
                                )

                            generated_schedule.extend(
                                (
                                    current_date,
                                    session
                                )
                                for session in day_sessions
                            )

                        for (
                            current_date,
                            session_data
                        ) in generated_schedule:

                            start_minutes = (
                                session_data[
                                    "start_minutes"
                                ]
                            )

                            end_minutes = (
                                session_data[
                                    "end_minutes"
                                ]
                            )

                            start_time = time(
                                start_minutes // 60,
                                start_minutes % 60
                            )

                            end_time = time(
                                end_minutes // 60,
                                end_minutes % 60
                            )

                            duration_minutes = (
                                session_data[
                                    "duration_minutes"
                                ]
                            )

                            StudySession.objects.create(
                                subject=session_data[
                                    "subject_obj"
                                ],
                                study_date=current_date,
                                hours=max(
                                    1,
                                    round(
                                        duration_minutes / 60
                                    )
                                ),
                                start_time=start_time,
                                end_time=end_time,
                            )

                            timetable.append({
                                "date": current_date,
                                "subject": session_data["subject"],
                                "difficulty": session_data["difficulty"],
                                "start": session_data["start"],
                                "end": session_data["end"],
                                "start_minutes": start_minutes,
                                "end_minutes": end_minutes,
                                "duration_minutes": duration_minutes,
                                "top": session_data["top"],
                                "height": session_data["height"],
                            })

                except ValueError as exc:

                    timetable = []
                    error = str(exc)

                except Exception as exc:

                    timetable = []
                    error = (
                        "Something went wrong while "
                        f"generating the planner: {exc}"
                    )

                timetable.sort(
                    key=lambda item: (
                        item["date"],
                        item["start_minutes"]
                    )
                )

    weeks = _build_weeks(
        timetable
    )

    total_hours = sum(
        item["duration_minutes"] / 60
        for item in timetable
    )

    total_subjects = len(
        set(
            item["subject"]
            for item in timetable
        )
    )

    total_days = len(
        set(
            item["date"]
            for item in timetable
        )
    )

    context = {
        "timetable": timetable,
        "weeks": weeks,
        "error": error,
        "total_subjects": total_subjects,
        "subject_count": total_subjects,
        "session_count": len(timetable),
        "total_hours": round(total_hours, 1),
        "total_days": total_days,
    }

    return render(
        request,
        "planner.html",
        context
    )