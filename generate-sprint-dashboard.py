#!/usr/bin/env python3
"""Generate Sprint Dashboard HTML from task data.

Reads weekly-tasks.json and daily-log.json, calculates the current day,
and generates a beautiful single-page HTML dashboard for the 90-Day Growth Sprint.

Features:
- Separate video sections for Lakshya and Ridhi
- Task status buttons (Done / Didn't Do / Edit)
- Stars / rewards system with animations
- Missed tasks backlog
- Phase progression tracking
- Video URL support
"""

import json
from datetime import date, datetime
from pathlib import Path
from html import escape

BASE = Path(__file__).parent.parent  # /Teach Me/
AUTOMATIONS = BASE / "automations"
DASHBOARD = BASE / "dashboard"
LOCAL_IP = "192.168.1.75"

# Ridhi's video schedule — keyed by day ranges
RIDHI_VIDEOS = [
    # Week 1-2: Health + basics
    {
        "days": range(1, 15),
        "title": "10 Minute Morning Yoga For Beginners",
        "mentor": "Yoga With Adriene",
        "platform": "YouTube",
        "url": "https://www.youtube.com/results?search_query=10+minute+morning+yoga+beginners",
        "max_minutes": 10,
    },
    # Week 3: Business basics
    {
        "days": range(15, 22),
        "title": "How to Start a Gift Hamper Business From Home",
        "mentor": "Home Business",
        "platform": "YouTube",
        "url": "https://www.youtube.com/results?search_query=start+gift+hamper+business+from+home",
        "max_minutes": 15,
    },
    # Week 4: Mother's Day + Instagram
    {
        "days": range(22, 29),
        "title": "Instagram Reels for Small Business - Complete Guide",
        "mentor": "Instagram Marketing",
        "platform": "YouTube",
        "url": "https://www.youtube.com/results?search_query=instagram+reels+small+business+tutorial+2024",
        "max_minutes": 15,
    },
    # Week 5: Systems
    {
        "days": range(29, 36),
        "title": "How to Price Your Handmade Products",
        "mentor": "Small Business",
        "platform": "YouTube",
        "url": "https://www.youtube.com/results?search_query=how+to+price+handmade+products+small+business",
        "max_minutes": 15,
    },
    # Week 6: Content
    {
        "days": range(36, 43),
        "title": "Film Aesthetic Product Videos on Your Phone",
        "mentor": "Content Creation",
        "platform": "YouTube",
        "url": "https://www.youtube.com/results?search_query=aesthetic+product+video+phone+tutorial",
        "max_minutes": 10,
    },
]


def get_ridhi_video(day_num):
    """Return Ridhi's video for the given day number, or None."""
    for entry in RIDHI_VIDEOS:
        if day_num in entry["days"]:
            return {
                "title": entry["title"],
                "mentor": entry["mentor"],
                "platform": entry["platform"],
                "url": entry["url"],
                "max_minutes": entry["max_minutes"],
            }
    # Cycle: if beyond all defined ranges, loop back
    cycle_day = ((day_num - 1) % 42) + 1
    for entry in RIDHI_VIDEOS:
        if cycle_day in entry["days"]:
            return {
                "title": entry["title"],
                "mentor": entry["mentor"],
                "platform": entry["platform"],
                "url": entry["url"],
                "max_minutes": entry["max_minutes"],
            }
    return None


def load_data():
    with open(AUTOMATIONS / "weekly-tasks.json") as f:
        tasks = json.load(f)
    log_path = AUTOMATIONS / "daily-log.json"
    log = json.load(open(log_path)) if log_path.exists() else {"sends": []}
    return tasks, log


def get_current_day(tasks):
    start = date.fromisoformat(tasks["program"]["start_date"])
    today = date.today()
    day_num = (today - start).days + 1
    cycle_after = tasks["program"].get("cycle_after", 42)
    if day_num > cycle_after:
        day_num = ((day_num - 22) % (cycle_after - 21)) + 22
    return max(day_num, 1)


def find_day(day_num, tasks):
    for week in tasks["weeks"]:
        for day in week["days"]:
            if day["day"] == day_num:
                return day, week
    return None, None


def get_completed_days(log):
    """Extract set of completed day numbers from the log."""
    completed = set()
    for send in log.get("sends", []):
        if send.get("status") == "sent":
            completed.add(send.get("day"))
    return completed


def build_video_url(video):
    """Build a video URL — use direct url if available, otherwise search."""
    if video.get("url"):
        return video["url"]
    search_q = video["title"].replace(" ", "+")
    return f"https://www.youtube.com/results?search_query={search_q}"


def generate_html(tasks, log, day_num, day_data, week_data):
    week_num = week_data["week"]
    theme = escape(week_data["theme"])
    total_days = tasks["program"]["total_days"]
    pct = round((day_num / total_days) * 100, 1)
    completed_days = get_completed_days(log)
    now = datetime.now().strftime("%B %d, %Y at %I:%M %p")

    # Task data
    lakshya_tasks = day_data.get("lakshya_tasks", [])
    ridhi_tasks = day_data.get("ridhi_tasks", [])
    video = day_data.get("video")
    ridhi_video = day_data.get("ridhi_video") or get_ridhi_video(day_num)
    quote = day_data.get("quote", {})
    skills = day_data.get("skills", [])

    # Build Lakshya's video section
    if video:
        video_url = build_video_url(video)
        lakshya_video_html = f'''
        <div class="card video-card">
            <div class="card-label">LAKSHYA'S VIDEO</div>
            <div class="video-title">{escape(video["title"])}</div>
            <div class="video-meta">
                <span class="mentor-badge">{escape(video["mentor"])}</span>
                <span class="platform-badge">{escape(video["platform"])}</span>
                <span class="minutes-badge">{video["max_minutes"]} min</span>
            </div>
            <a href="{video_url}" target="_blank" class="watch-btn">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
                Watch on YouTube
            </a>
        </div>'''
    else:
        lakshya_video_html = '''
        <div class="card video-card no-video">
            <div class="card-label">LAKSHYA'S VIDEO</div>
            <div class="no-video-text">NO VIDEO — Pure Action Day</div>
            <div class="no-video-sub">Skip the screen. Do the work.</div>
        </div>'''

    # Build Ridhi's video section
    if ridhi_video:
        ridhi_video_url = build_video_url(ridhi_video)
        ridhi_video_html = f'''
        <div class="card video-card ridhi-video-card">
            <div class="card-label">RIDHI'S VIDEO</div>
            <div class="video-title">{escape(ridhi_video["title"])}</div>
            <div class="video-meta">
                <span class="mentor-badge">{escape(ridhi_video["mentor"])}</span>
                <span class="platform-badge">{escape(ridhi_video["platform"])}</span>
                <span class="minutes-badge">{ridhi_video["max_minutes"]} min</span>
            </div>
            <a href="{ridhi_video_url}" target="_blank" class="watch-btn ridhi-watch-btn">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
                Watch on YouTube
            </a>
        </div>'''
    else:
        ridhi_video_html = '''
        <div class="card video-card no-video ridhi-no-video">
            <div class="card-label">RIDHI'S VIDEO</div>
            <div class="no-video-text">NO VIDEO — Rest Day</div>
            <div class="no-video-sub">Take it easy today.</div>
        </div>'''

    # Build quote section
    quote_html = ""
    if quote:
        quote_html = f'''
        <div class="card quote-card">
            <div class="card-label">QUOTE OF THE DAY</div>
            <div class="quote-text">"{escape(quote.get("text", ""))}"</div>
            <div class="quote-author">— {escape(quote.get("author", ""))}</div>
        </div>'''

    # Build skills section
    skills_html_items = ""
    for s in skills:
        skills_html_items += f'''
            <div class="skill-cmd" onclick="copySkill(this)" title="Tap to copy">
                <code>/{escape(s)}</code>
                <span class="copy-hint">tap to copy</span>
            </div>'''

    skills_section = ""
    if skills:
        skills_section = f'''
        <div class="card">
            <div class="card-label">SKILLS TO RUN</div>
            <p class="skills-instruction">Paste these into Claude Code</p>
            <div class="skills-list">{skills_html_items}</div>
        </div>'''

    # Build week progress section
    weeks = tasks["weeks"]
    week_progress_items = ""
    for w in weeks:
        w_num = w["week"]
        w_theme_short = escape(w["theme"])
        days_in_week = w["days"]
        total_w = len(days_in_week)
        done_count = sum(1 for d in days_in_week if d["day"] in completed_days)
        bar_filled = round((done_count / total_w) * 7) if total_w > 0 else 0
        bar_empty = 7 - bar_filled
        bar_str = "█" * bar_filled + "░" * bar_empty

        if w_num == week_num:
            state_class = "week-current"
        elif done_count == total_w and total_w > 0:
            state_class = "week-done"
        elif done_count > 0:
            state_class = "week-partial"
        else:
            state_class = "week-future"

        week_progress_items += f'''
            <div class="week-cell {state_class}">
                <div class="week-label">W{w_num}</div>
                <div class="week-theme">{w_theme_short}</div>
                <div class="week-bar">{bar_str}</div>
                <div class="week-count">{done_count}/{total_w}</div>
            </div>'''

    # Build task items with action buttons
    def task_items_html(tasks_list, person, day):
        items = ""
        for i, t in enumerate(tasks_list):
            key = f"sprint-{person}-day{day}-task{i}"
            items += f'''
                <div class="task-item" data-key="{key}" data-person="{person}" data-index="{i}">
                    <span class="task-text" id="text-{key}">{escape(t)}</span>
                    <div class="task-actions">
                        <button class="task-btn done-btn" onclick="markDone(this, '{key}')" title="Done">&#10003;</button>
                        <button class="task-btn skip-btn" onclick="markSkipped(this, '{key}')" title="Didn't do it">&#10007;</button>
                        <button class="task-btn edit-btn" onclick="editTask(this, '{key}')" title="Edit task">&#9998;</button>
                    </div>
                </div>'''
        return items

    lakshya_task_items = task_items_html(lakshya_tasks, "lakshya", day_num)
    ridhi_task_items = task_items_html(ridhi_tasks, "ridhi", day_num)

    lakshya_task_count = len(lakshya_tasks)
    ridhi_task_count = len(ridhi_tasks)

    # Embed all weeks data for JS
    weeks_json = json.dumps([{
        "week": w["week"],
        "theme": w["theme"],
        "days": [d["day"] for d in w["days"]]
    } for w in weeks])

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
<meta http-equiv="refresh" content="300">
<title>90-Day Growth Sprint — Day {day_num}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
:root {{
  --navy: #1a1a2e;
  --navy-light: #16213e;
  --teal: #0ea5e9;
  --teal-dark: #0284c7;
  --teal-light: #38bdf8;
  --white: #ffffff;
  --gray-50: #f8fafc;
  --gray-100: #f1f5f9;
  --gray-200: #e2e8f0;
  --gray-300: #cbd5e1;
  --gray-400: #94a3b8;
  --gray-500: #64748b;
  --gray-600: #475569;
  --gray-700: #334155;
  --green: #22c55e;
  --green-bg: #f0fdf4;
  --orange: #f97316;
  --orange-bg: #fff7ed;
  --red: #ef4444;
  --font: 'Inter', -apple-system, sans-serif;
  --shadow: 0 1px 3px rgba(0,0,0,0.1);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.1);
  --radius: 12px;
  --radius-sm: 8px;
}}

* {{ margin: 0; padding: 0; box-sizing: border-box; }}

body {{
  font-family: var(--font);
  background: var(--gray-50);
  color: var(--navy);
  -webkit-font-smoothing: antialiased;
  min-height: 100vh;
}}

/* HEADER */
.header {{
  background: linear-gradient(135deg, var(--navy) 0%, var(--navy-light) 50%, #0f172a 100%);
  color: var(--white);
  padding: 2rem 1.5rem 1.5rem;
  position: relative;
  overflow: hidden;
}}
.header::before {{
  content: '';
  position: absolute;
  top: -50%;
  right: -20%;
  width: 300px;
  height: 300px;
  background: radial-gradient(circle, rgba(14,165,233,0.15) 0%, transparent 70%);
  border-radius: 50%;
}}
.header-title {{
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--teal-light);
  margin-bottom: 0.5rem;
}}
.header-day {{
  font-size: 2rem;
  font-weight: 900;
  line-height: 1.1;
  margin-bottom: 0.25rem;
}}
.header-week {{
  font-size: 0.95rem;
  color: var(--gray-300);
  margin-bottom: 0.25rem;
}}
.header-theme {{
  font-size: 1rem;
  font-weight: 600;
  color: var(--teal-light);
  margin-bottom: 0.75rem;
}}

/* STARS DISPLAY */
.stars-row {{
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
}}
.star-counter {{
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--white);
  background: rgba(255,255,255,0.1);
  padding: 0.35rem 0.75rem;
  border-radius: 100px;
}}
.star-counter .star-icon {{
  font-size: 1rem;
}}
.star-counter.bonus {{
  background: rgba(234,179,8,0.2);
  color: #fbbf24;
}}

.progress-wrap {{
  background: rgba(255,255,255,0.1);
  border-radius: 100px;
  height: 10px;
  overflow: hidden;
  position: relative;
}}
.progress-fill {{
  height: 100%;
  border-radius: 100px;
  background: linear-gradient(90deg, var(--teal-dark), var(--teal), var(--teal-light));
  transition: width 1s ease;
  position: relative;
}}
.progress-fill::after {{
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.3) 50%, transparent 100%);
  animation: shimmer 2s infinite;
}}
@keyframes shimmer {{
  0% {{ transform: translateX(-100%); }}
  100% {{ transform: translateX(100%); }}
}}
.progress-label {{
  font-size: 0.75rem;
  color: var(--gray-400);
  margin-top: 0.4rem;
  text-align: right;
}}

/* PHASE PROGRESSION BANNER */
.phase-banner {{
  background: linear-gradient(135deg, #065f46 0%, #047857 100%);
  color: var(--white);
  padding: 0.75rem 1rem;
  border-radius: var(--radius-sm);
  margin-top: 0.75rem;
  display: none;
  align-items: center;
  gap: 0.75rem;
  animation: fadeIn 0.4s ease;
}}
.phase-banner.visible {{
  display: flex;
}}
.phase-banner-icon {{
  font-size: 1.5rem;
}}
.phase-banner-text {{
  flex: 1;
}}
.phase-banner-title {{
  font-size: 0.85rem;
  font-weight: 800;
}}
.phase-banner-sub {{
  font-size: 0.75rem;
  color: #a7f3d0;
}}
.phase-advance-btn {{
  background: rgba(255,255,255,0.2);
  color: var(--white);
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 100px;
  font-size: 0.75rem;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.2s;
  white-space: nowrap;
}}
.phase-advance-btn:hover {{
  background: rgba(255,255,255,0.35);
}}

/* CONTAINER */
.container {{
  max-width: 600px;
  margin: 0 auto;
  padding: 1rem;
}}

/* CARDS */
.card {{
  background: var(--white);
  border-radius: var(--radius);
  padding: 1.25rem;
  margin-bottom: 1rem;
  box-shadow: var(--shadow);
  border: 2px solid transparent;
  transition: border-color 0.4s ease, box-shadow 0.3s ease;
}}
.card:hover {{
  box-shadow: var(--shadow-lg);
}}
.card-label {{
  font-size: 0.65rem;
  font-weight: 800;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: var(--teal);
  margin-bottom: 0.75rem;
}}

/* TASKS */
.tasks-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}}
@media (max-width: 768px) {{
  .tasks-grid {{
    grid-template-columns: 1fr;
  }}
}}
.task-column {{
  background: var(--gray-50);
  border-radius: var(--radius-sm);
  padding: 1rem;
}}
.task-column-title {{
  font-size: 0.7rem;
  font-weight: 800;
  letter-spacing: 2px;
  color: var(--navy);
  margin-bottom: 0.75rem;
  padding-bottom: 0.5rem;
  border-bottom: 2px solid var(--gray-200);
}}

/* NEW TASK ITEMS WITH ACTION BUTTONS */
.task-item {{
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.5rem 0;
  position: relative;
  border-bottom: 1px solid var(--gray-100);
}}
.task-item:last-child {{
  border-bottom: none;
}}
.task-text {{
  font-size: 0.875rem;
  line-height: 1.4;
  color: var(--gray-700);
  transition: color 0.2s;
  flex: 1;
  min-width: 0;
}}
.task-item.state-done .task-text {{
  text-decoration: line-through;
  color: var(--gray-400);
}}
.task-item.state-skipped .task-text {{
  text-decoration: line-through;
  color: var(--red);
  opacity: 0.6;
}}

/* TASK ACTION BUTTONS */
.task-actions {{
  display: flex;
  gap: 4px;
  margin-left: auto;
  flex-shrink: 0;
}}
.task-btn {{
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}}
.done-btn {{ background: #f0fdf4; color: #22c55e; }}
.done-btn:hover, .done-btn.active {{ background: #22c55e; color: white; }}
.skip-btn {{ background: #fef2f2; color: #ef4444; }}
.skip-btn:hover, .skip-btn.active {{ background: #ef4444; color: white; }}
.edit-btn {{ background: #f1f5f9; color: #64748b; }}
.edit-btn:hover {{ background: #0ea5e9; color: white; }}

/* TASK INLINE EDIT */
.task-edit-input {{
  font-family: var(--font);
  font-size: 0.875rem;
  color: var(--gray-700);
  border: 2px solid var(--teal);
  border-radius: 6px;
  padding: 0.3rem 0.5rem;
  width: 100%;
  outline: none;
  background: var(--white);
}}

.card.all-done {{
  border-color: var(--green) !important;
  box-shadow: 0 0 0 1px var(--green), 0 4px 12px rgba(34,197,94,0.15) !important;
}}

/* VIDEO */
.video-card {{
  background: linear-gradient(135deg, var(--navy) 0%, var(--navy-light) 100%);
  color: var(--white);
}}
.video-card .card-label {{
  color: var(--teal-light);
}}
.video-title {{
  font-size: 1.35rem;
  font-weight: 800;
  line-height: 1.3;
  margin-bottom: 0.75rem;
}}
.video-meta {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 1rem;
}}
.mentor-badge, .platform-badge, .minutes-badge {{
  font-size: 0.75rem;
  font-weight: 600;
  padding: 0.25rem 0.65rem;
  border-radius: 100px;
  background: rgba(255,255,255,0.1);
}}
.minutes-badge {{
  background: rgba(14,165,233,0.25);
  color: var(--teal-light);
}}
.watch-btn {{
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  background: var(--teal);
  color: var(--white);
  font-size: 0.9rem;
  font-weight: 700;
  padding: 0.7rem 1.5rem;
  border-radius: 100px;
  text-decoration: none;
  transition: background 0.2s, transform 0.1s;
}}
.watch-btn:active {{
  transform: scale(0.97);
  background: var(--teal-dark);
}}

/* RIDHI VIDEO CARD — slight purple tint */
.ridhi-video-card {{
  background: linear-gradient(135deg, #2e1065 0%, #4c1d95 100%);
}}
.ridhi-video-card .card-label {{
  color: #c4b5fd;
}}
.ridhi-watch-btn {{
  background: #7c3aed;
}}
.ridhi-watch-btn:active {{
  background: #6d28d9;
}}
.ridhi-no-video {{
  background: linear-gradient(135deg, #4c1d95 0%, #6d28d9 100%);
}}
.ridhi-no-video .card-label {{
  color: #c4b5fd;
}}
.ridhi-no-video .no-video-text {{
  color: #a78bfa;
}}
.ridhi-no-video .no-video-sub {{
  color: #c4b5fd;
}}

.no-video {{
  background: linear-gradient(135deg, #7c2d12 0%, #9a3412 100%);
}}
.no-video .card-label {{
  color: #fdba74;
}}
.no-video-text {{
  font-size: 1.3rem;
  font-weight: 900;
  color: var(--orange);
  margin-bottom: 0.25rem;
}}
.no-video-sub {{
  font-size: 0.9rem;
  color: #fdba74;
}}

/* QUOTE */
.quote-card {{
  border-left: 4px solid var(--teal);
  background: linear-gradient(135deg, #f0f9ff 0%, var(--white) 100%);
}}
.quote-text {{
  font-size: 1.05rem;
  font-style: italic;
  line-height: 1.6;
  color: var(--gray-700);
  margin-bottom: 0.5rem;
}}
.quote-author {{
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--teal-dark);
}}

/* SKILLS */
.skills-instruction {{
  font-size: 0.8rem;
  color: var(--gray-500);
  margin-bottom: 0.75rem;
}}
.skills-list {{
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}}
.skill-cmd {{
  background: var(--navy);
  color: var(--teal-light);
  padding: 0.75rem 1rem;
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  justify-content: space-between;
  align-items: center;
  transition: background 0.2s, transform 0.1s;
}}
.skill-cmd:active {{
  transform: scale(0.98);
  background: var(--navy-light);
}}
.skill-cmd code {{
  font-size: 0.8rem;
  font-family: 'SF Mono', 'Fira Code', monospace;
  word-break: break-all;
}}
.copy-hint {{
  font-size: 0.65rem;
  color: var(--gray-400);
  white-space: nowrap;
  margin-left: 0.5rem;
}}
.skill-cmd.copied {{
  background: #065f46 !important;
}}
.skill-cmd.copied .copy-hint {{
  color: var(--green);
}}

/* WEEK PROGRESS */
.week-grid {{
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.5rem;
}}
@media (max-width: 768px) {{
  .week-grid {{
    grid-template-columns: repeat(2, 1fr);
  }}
}}
.week-cell {{
  background: var(--gray-100);
  border-radius: var(--radius-sm);
  padding: 0.75rem;
  text-align: center;
  border: 2px solid transparent;
  transition: border-color 0.3s;
}}
.week-cell.week-current {{
  border-color: var(--teal);
  background: #f0f9ff;
}}
.week-cell.week-done {{
  border-color: var(--green);
  background: var(--green-bg);
}}
.week-cell.week-partial {{
  border-color: var(--gray-300);
}}
.week-cell.week-future {{
  opacity: 0.5;
}}
.week-label {{
  font-size: 0.75rem;
  font-weight: 800;
  color: var(--navy);
}}
.week-theme {{
  font-size: 0.6rem;
  color: var(--gray-500);
  margin: 0.2rem 0;
  line-height: 1.3;
  min-height: 2em;
}}
.week-bar {{
  font-family: monospace;
  font-size: 0.7rem;
  letter-spacing: 1px;
  color: var(--teal);
  margin: 0.3rem 0 0.1rem;
}}
.week-done .week-bar {{
  color: var(--green);
}}
.week-count {{
  font-size: 0.7rem;
  font-weight: 700;
  color: var(--gray-500);
}}

/* MISSED TASKS */
.missed-card {{
  border: 2px solid #fecaca;
  background: #fef2f2;
}}
.missed-card .card-label {{
  color: var(--red);
}}
.missed-list-empty {{
  font-size: 0.85rem;
  color: var(--gray-400);
  text-align: center;
  padding: 1rem 0;
}}
.missed-item {{
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.5rem 0.75rem;
  background: var(--white);
  border-radius: var(--radius-sm);
  margin-bottom: 0.5rem;
  font-size: 0.8rem;
  color: var(--gray-700);
  border: 1px solid #fecaca;
}}
.missed-item .missed-day {{
  font-size: 0.65rem;
  font-weight: 700;
  color: var(--red);
  background: #fef2f2;
  padding: 0.15rem 0.5rem;
  border-radius: 100px;
  white-space: nowrap;
}}
.missed-item .missed-person {{
  font-size: 0.65rem;
  font-weight: 700;
  color: var(--gray-500);
  background: var(--gray-100);
  padding: 0.15rem 0.5rem;
  border-radius: 100px;
  white-space: nowrap;
}}
.missed-item .missed-text {{
  flex: 1;
}}
.missed-item .missed-recover-btn {{
  font-size: 0.7rem;
  font-weight: 700;
  color: var(--green);
  background: var(--green-bg);
  border: none;
  padding: 0.25rem 0.6rem;
  border-radius: 100px;
  cursor: pointer;
  transition: all 0.2s;
}}
.missed-item .missed-recover-btn:hover {{
  background: var(--green);
  color: var(--white);
}}
.missed-hint {{
  font-size: 0.75rem;
  color: var(--gray-400);
  text-align: center;
  margin-top: 0.5rem;
}}

/* NOTES */
.notes-textarea {{
  width: 100%;
  min-height: 100px;
  border: 2px solid var(--gray-200);
  border-radius: var(--radius-sm);
  padding: 0.75rem;
  font-family: var(--font);
  font-size: 0.875rem;
  color: var(--gray-700);
  resize: vertical;
  transition: border-color 0.2s;
  outline: none;
}}
.notes-textarea:focus {{
  border-color: var(--teal);
}}
.notes-textarea::placeholder {{
  color: var(--gray-400);
}}
.prev-notes {{
  margin-top: 0.75rem;
  padding: 0.75rem;
  background: var(--gray-100);
  border-radius: var(--radius-sm);
  font-size: 0.8rem;
  color: var(--gray-500);
  line-height: 1.5;
}}
.prev-notes-label {{
  font-size: 0.65rem;
  font-weight: 700;
  letter-spacing: 1px;
  text-transform: uppercase;
  color: var(--gray-400);
  margin-bottom: 0.35rem;
}}

/* EXIT CRITERIA */
.exit-list {{
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}}
.exit-item {{
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.6rem 0.75rem;
  background: var(--gray-50);
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background 0.2s;
}}
.exit-item:hover {{
  background: var(--gray-100);
}}
.exit-item input[type="checkbox"] {{
  display: none;
}}
.exit-check {{
  width: 24px;
  height: 24px;
  min-width: 24px;
  border: 2px solid var(--gray-300);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.25s ease;
}}
.exit-check::after {{
  content: '';
  width: 6px;
  height: 10px;
  border: solid white;
  border-width: 0 2.5px 2.5px 0;
  transform: rotate(45deg) scale(0);
  transition: transform 0.2s ease;
}}
.exit-item input:checked + .exit-check {{
  background: var(--green);
  border-color: var(--green);
  box-shadow: 0 2px 8px rgba(34,197,94,0.3);
}}
.exit-item input:checked + .exit-check::after {{
  transform: rotate(45deg) scale(1);
}}
.exit-text {{
  font-size: 0.875rem;
  color: var(--gray-700);
  flex: 1;
}}
.exit-badge {{
  font-size: 0.65rem;
  font-weight: 700;
  padding: 0.2rem 0.5rem;
  border-radius: 100px;
  background: var(--green);
  color: white;
  display: none;
}}
.exit-item input:checked ~ .exit-badge {{
  display: inline-block;
}}

/* FOOTER */
.footer {{
  text-align: center;
  padding: 1.5rem 1rem 2.5rem;
  color: var(--gray-400);
  font-size: 0.75rem;
  line-height: 1.8;
}}
.footer a {{
  color: var(--teal);
  text-decoration: none;
}}

/* STAR ANIMATION */
@keyframes starPop {{
  0% {{ transform: scale(0); opacity: 0; }}
  50% {{ transform: scale(1.4); opacity: 1; }}
  100% {{ transform: scale(1); opacity: 1; }}
}}
@keyframes starFloat {{
  0% {{ transform: translateY(0) scale(1); opacity: 1; }}
  100% {{ transform: translateY(-80px) scale(1.5); opacity: 0; }}
}}
.star-animation-overlay {{
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.star-animation-overlay .star-big {{
  font-size: 5rem;
  animation: starPop 0.6s ease forwards;
}}
.star-animation-overlay .star-label {{
  font-size: 1.2rem;
  font-weight: 900;
  color: var(--navy);
  margin-top: 0.5rem;
  animation: starPop 0.6s ease 0.2s forwards;
  opacity: 0;
}}
.star-animation-container {{
  text-align: center;
}}
.star-floater {{
  position: fixed;
  font-size: 2rem;
  animation: starFloat 1.2s ease forwards;
  pointer-events: none;
  z-index: 9998;
}}

/* Animations */
@keyframes fadeIn {{
  from {{ opacity: 0; transform: translateY(8px); }}
  to {{ opacity: 1; transform: translateY(0); }}
}}
.card {{
  animation: fadeIn 0.4s ease both;
}}
.card:nth-child(2) {{ animation-delay: 0.05s; }}
.card:nth-child(3) {{ animation-delay: 0.1s; }}
.card:nth-child(4) {{ animation-delay: 0.15s; }}
.card:nth-child(5) {{ animation-delay: 0.2s; }}
.card:nth-child(6) {{ animation-delay: 0.25s; }}
.card:nth-child(7) {{ animation-delay: 0.3s; }}
.card:nth-child(8) {{ animation-delay: 0.35s; }}
.card:nth-child(9) {{ animation-delay: 0.4s; }}
.card:nth-child(10) {{ animation-delay: 0.45s; }}
</style>
</head>
<body>

<!-- HEADER -->
<div class="header">
  <div class="container" style="padding:0;">
    <div class="header-title">90-Day Growth Sprint</div>
    <div class="header-day">Day {day_num} of {total_days}</div>
    <div class="header-week">Week {week_num}</div>
    <div class="header-theme">{theme}</div>

    <!-- STARS ROW -->
    <div class="stars-row">
      <div class="star-counter" id="lakshya-stars">
        <span class="star-icon">&#11088;</span>
        <span id="lakshya-star-count">0</span> Lakshya
      </div>
      <div class="star-counter" id="ridhi-stars">
        <span class="star-icon">&#11088;</span>
        <span id="ridhi-star-count">0</span> Ridhi
      </div>
      <div class="star-counter bonus" id="bonus-stars" style="display:none;">
        <span class="star-icon">&#127775;</span>
        <span id="bonus-star-count">0</span> Bonus
      </div>
    </div>

    <div class="progress-wrap">
      <div class="progress-fill" style="width:{pct}%"></div>
    </div>
    <div class="progress-label">{pct}% complete</div>

    <!-- PHASE PROGRESSION BANNER -->
    <div class="phase-banner" id="phase-banner">
      <div class="phase-banner-icon">&#128640;</div>
      <div class="phase-banner-text">
        <div class="phase-banner-title" id="phase-banner-title">Ready to advance!</div>
        <div class="phase-banner-sub" id="phase-banner-sub">7 straight days of 3/3 tasks completed</div>
      </div>
      <button class="phase-advance-btn" onclick="advancePhase()">Next Week &rarr;</button>
    </div>
  </div>
</div>

<div class="container">

  <!-- TODAY'S TASKS -->
  <div class="card" id="tasks-card">
    <div class="card-label">TODAY'S TASKS</div>
    <div class="tasks-grid">
      <div class="task-column" id="lakshya-tasks-col">
        <div class="task-column-title">LAKSHYA</div>
        {lakshya_task_items}
      </div>
      <div class="task-column" id="ridhi-tasks-col">
        <div class="task-column-title">RIDHI</div>
        {ridhi_task_items}
      </div>
    </div>
  </div>

  <!-- LAKSHYA'S VIDEO -->
  {lakshya_video_html}

  <!-- RIDHI'S VIDEO -->
  {ridhi_video_html}

  <!-- QUOTE OF THE DAY -->
  {quote_html}

  <!-- SKILLS TO RUN -->
  {skills_section}

  <!-- WEEK PROGRESS -->
  <div class="card">
    <div class="card-label">WEEK PROGRESS</div>
    <div class="week-grid">
      {week_progress_items}
    </div>
  </div>

  <!-- NOTES -->
  <div class="card">
    <div class="card-label">NOTES</div>
    <textarea
      class="notes-textarea"
      id="notes-area"
      placeholder="What did you learn today? What will you do differently?"
      oninput="saveNotes()"
    ></textarea>
    <div class="prev-notes" id="prev-notes" style="display:none;">
      <div class="prev-notes-label">Yesterday's Notes (Day {max(day_num - 1, 1)})</div>
      <div id="prev-notes-text"></div>
    </div>
  </div>

  <!-- EXIT CRITERIA -->
  <div class="card">
    <div class="card-label">EXIT CRITERIA</div>
    <div class="exit-list">
      <label class="exit-item" data-key="exit-7days">
        <input type="checkbox" onchange="saveCheck(this, 'exit-7days')" />
        <span class="exit-check"></span>
        <span class="exit-text">7 consecutive days of 3/3 tasks</span>
        <span class="exit-badge">DONE</span>
      </label>
      <label class="exit-item" data-key="exit-client">
        <input type="checkbox" onchange="saveCheck(this, 'exit-client')" />
        <span class="exit-check"></span>
        <span class="exit-text">First paying client closed</span>
        <span class="exit-badge">DONE</span>
      </label>
      <label class="exit-item" data-key="exit-vlogs">
        <input type="checkbox" onchange="saveCheck(this, 'exit-vlogs')" />
        <span class="exit-check"></span>
        <span class="exit-text">7 consecutive daily vlogs</span>
        <span class="exit-badge">DONE</span>
      </label>
      <label class="exit-item" data-key="exit-revenue">
        <input type="checkbox" onchange="saveCheck(this, 'exit-revenue')" />
        <span class="exit-check"></span>
        <span class="exit-text">$5K/month revenue</span>
        <span class="exit-badge">DONE</span>
      </label>
    </div>
  </div>

  <!-- MISSED TASKS BACKLOG -->
  <div class="card missed-card" id="missed-card" style="display:none;">
    <div class="card-label" style="color: var(--red);">MISSED TASKS</div>
    <div id="missed-list"></div>
    <p class="missed-hint">These carry forward. Do them when you can.</p>
  </div>

</div>

<!-- FOOTER -->
<div class="footer">
  Last updated: {now}<br>
  Powered by Claude Code + Narad Bot<br>
  <a href="#">Ask Claude to regenerate</a>
</div>

<script>
const DAY = {day_num};
const WEEKS = {weeks_json};
const LAKSHYA_TASK_COUNT = {lakshya_task_count};
const RIDHI_TASK_COUNT = {ridhi_task_count};

// ============================================================
// RESTORE STATE ON LOAD
// ============================================================
function restoreAll() {{
  // Restore exit criteria checkboxes
  document.querySelectorAll('.exit-item[data-key]').forEach(label => {{
    const key = label.dataset.key;
    const cb = label.querySelector('input[type="checkbox"]');
    if (cb && localStorage.getItem(key) === 'true') {{
      cb.checked = true;
    }}
  }});

  // Restore task states (done/skipped)
  document.querySelectorAll('.task-item[data-key]').forEach(item => {{
    const key = item.dataset.key;
    const state = localStorage.getItem(key);
    if (state === 'done') {{
      item.classList.add('state-done');
      item.querySelector('.done-btn').classList.add('active');
    }} else if (state === 'skipped') {{
      item.classList.add('state-skipped');
      item.querySelector('.skip-btn').classList.add('active');
    }}

    // Restore edits
    const editKey = 'sprint-edit-day' + DAY + '-' + item.dataset.person + '-task' + item.dataset.index;
    const editedText = localStorage.getItem(editKey);
    if (editedText) {{
      const textEl = item.querySelector('.task-text');
      textEl.textContent = editedText;
    }}
  }});

  checkAllDone();

  // Restore notes
  const notes = localStorage.getItem('sprint-notes-day' + DAY);
  if (notes) document.getElementById('notes-area').value = notes;

  // Show previous day notes
  const prevDay = Math.max(DAY - 1, 1);
  const prevNotes = localStorage.getItem('sprint-notes-day' + prevDay);
  if (prevNotes && prevDay !== DAY) {{
    document.getElementById('prev-notes').style.display = 'block';
    document.getElementById('prev-notes-text').textContent = prevNotes;
  }}

  // Restore stars display
  updateStarCounters();

  // Load missed tasks
  loadMissedTasks();

  // Check phase progression
  checkPhaseProgression();
}}

// ============================================================
// TASK ACTIONS: DONE / SKIPPED / EDIT
// ============================================================
function markDone(btn, key) {{
  const item = btn.closest('.task-item');
  const current = localStorage.getItem(key);

  if (current === 'done') {{
    // Toggle off
    localStorage.removeItem(key);
    item.classList.remove('state-done');
    btn.classList.remove('active');
  }} else {{
    // Remove skipped if was skipped
    if (current === 'skipped') {{
      item.classList.remove('state-skipped');
      item.querySelector('.skip-btn').classList.remove('active');
      removeMissedTask(key);
    }}
    localStorage.setItem(key, 'done');
    item.classList.add('state-done');
    item.classList.remove('state-skipped');
    btn.classList.add('active');
    item.querySelector('.skip-btn').classList.remove('active');
  }}
  checkAllDone();
  checkStars();
}}

function markSkipped(btn, key) {{
  const item = btn.closest('.task-item');
  const current = localStorage.getItem(key);

  if (current === 'skipped') {{
    // Toggle off
    localStorage.removeItem(key);
    item.classList.remove('state-skipped');
    btn.classList.remove('active');
    removeMissedTask(key);
  }} else {{
    // Remove done if was done
    if (current === 'done') {{
      item.classList.remove('state-done');
      item.querySelector('.done-btn').classList.remove('active');
    }}
    localStorage.setItem(key, 'skipped');
    item.classList.add('state-skipped');
    item.classList.remove('state-done');
    btn.classList.add('active');
    item.querySelector('.done-btn').classList.remove('active');

    // Add to missed tasks
    const textEl = item.querySelector('.task-text');
    const person = item.dataset.person;
    addMissedTask(key, textEl.textContent, person, DAY);
  }}
  checkAllDone();
  checkStars();
}}

function editTask(btn, key) {{
  const item = btn.closest('.task-item');
  const textEl = item.querySelector('.task-text');
  const currentText = textEl.textContent;

  // Replace text with input
  const input = document.createElement('input');
  input.type = 'text';
  input.className = 'task-edit-input';
  input.value = currentText;
  textEl.style.display = 'none';
  textEl.parentNode.insertBefore(input, textEl.nextSibling);
  input.focus();
  input.select();

  function saveEdit() {{
    const newText = input.value.trim() || currentText;
    textEl.textContent = newText;
    textEl.style.display = '';
    input.remove();

    // Save edit to localStorage
    const editKey = 'sprint-edit-day' + DAY + '-' + item.dataset.person + '-task' + item.dataset.index;
    if (newText !== currentText) {{
      localStorage.setItem(editKey, newText);
    }}
  }}

  input.addEventListener('blur', saveEdit);
  input.addEventListener('keydown', function(e) {{
    if (e.key === 'Enter') {{
      e.preventDefault();
      input.blur();
    }}
    if (e.key === 'Escape') {{
      input.value = currentText;
      input.blur();
    }}
  }});
}}

// ============================================================
// EXIT CRITERIA CHECKBOX (kept from original)
// ============================================================
function saveCheck(cb, key) {{
  localStorage.setItem(key, cb.checked);
}}

// ============================================================
// CHECK ALL DONE — border highlight on tasks card
// ============================================================
function checkAllDone() {{
  const card = document.getElementById('tasks-card');
  const items = card.querySelectorAll('.task-item[data-key]');
  const allDone = items.length > 0 && Array.from(items).every(
    item => localStorage.getItem(item.dataset.key) === 'done'
  );
  card.classList.toggle('all-done', allDone);
}}

// ============================================================
// STARS SYSTEM
// ============================================================
function getTaskStates(person, count) {{
  const states = [];
  for (let i = 0; i < count; i++) {{
    const key = 'sprint-' + person + '-day' + DAY + '-task' + i;
    states.push(localStorage.getItem(key));
  }}
  return states;
}}

function checkStars() {{
  const lakshyaStates = getTaskStates('lakshya', LAKSHYA_TASK_COUNT);
  const ridhiStates = getTaskStates('ridhi', RIDHI_TASK_COUNT);

  const lakshyaDone = LAKSHYA_TASK_COUNT > 0 && lakshyaStates.every(s => s === 'done');
  const ridhiDone = RIDHI_TASK_COUNT > 0 && ridhiStates.every(s => s === 'done');

  // Lakshya star
  const lakshyaStarKey = 'sprint-star-lakshya-day' + DAY;
  if (lakshyaDone && !localStorage.getItem(lakshyaStarKey)) {{
    localStorage.setItem(lakshyaStarKey, 'true');
    let total = parseInt(localStorage.getItem('sprint-stars-lakshya') || '0') + 1;
    localStorage.setItem('sprint-stars-lakshya', total);
    showStarAnimation('Lakshya');
    trackConsecutiveDay('lakshya');
  }}

  // Ridhi star
  const ridhiStarKey = 'sprint-star-ridhi-day' + DAY;
  if (ridhiDone && !localStorage.getItem(ridhiStarKey)) {{
    localStorage.setItem(ridhiStarKey, 'true');
    let total = parseInt(localStorage.getItem('sprint-stars-ridhi') || '0') + 1;
    localStorage.setItem('sprint-stars-ridhi', total);
    showStarAnimation('Ridhi');
    trackConsecutiveDay('ridhi');
  }}

  // Bonus star if BOTH done same day
  const bonusKey = 'sprint-star-bonus-day' + DAY;
  if (lakshyaDone && ridhiDone && !localStorage.getItem(bonusKey)) {{
    localStorage.setItem(bonusKey, 'true');
    let total = parseInt(localStorage.getItem('sprint-stars-bonus') || '0') + 1;
    localStorage.setItem('sprint-stars-bonus', total);
    setTimeout(() => showStarAnimation('Team Bonus'), 800);
  }}

  updateStarCounters();
  checkPhaseProgression();
}}

function updateStarCounters() {{
  const lakshya = parseInt(localStorage.getItem('sprint-stars-lakshya') || '0');
  const ridhi = parseInt(localStorage.getItem('sprint-stars-ridhi') || '0');
  const bonus = parseInt(localStorage.getItem('sprint-stars-bonus') || '0');

  document.getElementById('lakshya-star-count').textContent = lakshya;
  document.getElementById('ridhi-star-count').textContent = ridhi;
  document.getElementById('bonus-star-count').textContent = bonus;

  const bonusEl = document.getElementById('bonus-stars');
  bonusEl.style.display = bonus > 0 ? 'flex' : 'none';
}}

function showStarAnimation(label) {{
  const overlay = document.createElement('div');
  overlay.className = 'star-animation-overlay';
  overlay.innerHTML = '<div class="star-animation-container">' +
    '<div class="star-big">&#11088;</div>' +
    '<div class="star-label">' + label + ' earned a star!</div>' +
    '</div>';
  document.body.appendChild(overlay);

  // Floating stars
  for (let i = 0; i < 5; i++) {{
    setTimeout(() => {{
      const floater = document.createElement('div');
      floater.className = 'star-floater';
      floater.textContent = '\\u2B50';
      floater.style.left = (20 + Math.random() * 60) + '%';
      floater.style.top = (40 + Math.random() * 30) + '%';
      document.body.appendChild(floater);
      setTimeout(() => floater.remove(), 1200);
    }}, i * 150);
  }}

  setTimeout(() => overlay.remove(), 2000);
}}

// ============================================================
// CONSECUTIVE DAYS TRACKING (for phase progression)
// ============================================================
function trackConsecutiveDay(person) {{
  const streakKey = 'sprint-streak-' + person;
  const lastDayKey = 'sprint-streak-lastday-' + person;
  const lastDay = parseInt(localStorage.getItem(lastDayKey) || '0');
  let streak = parseInt(localStorage.getItem(streakKey) || '0');

  if (DAY === lastDay + 1) {{
    streak += 1;
  }} else if (DAY !== lastDay) {{
    streak = 1;
  }}

  localStorage.setItem(streakKey, streak);
  localStorage.setItem(lastDayKey, DAY);
}}

// ============================================================
// PHASE PROGRESSION
// ============================================================
function checkPhaseProgression() {{
  const lakshyaStreak = parseInt(localStorage.getItem('sprint-streak-lakshya') || '0');
  const ridhiStreak = parseInt(localStorage.getItem('sprint-streak-ridhi') || '0');
  const banner = document.getElementById('phase-banner');

  const bestStreak = Math.max(lakshyaStreak, ridhiStreak);

  if (bestStreak >= 7) {{
    banner.classList.add('visible');
    const title = document.getElementById('phase-banner-title');
    const sub = document.getElementById('phase-banner-sub');

    if (lakshyaStreak >= 7 && ridhiStreak >= 7) {{
      title.textContent = 'BOTH ready to advance!';
      sub.textContent = lakshyaStreak + ' + ' + ridhiStreak + ' day streaks';
    }} else if (lakshyaStreak >= 7) {{
      title.textContent = 'Lakshya ready to advance!';
      sub.textContent = lakshyaStreak + ' consecutive days completed';
    }} else {{
      title.textContent = 'Ridhi ready to advance!';
      sub.textContent = ridhiStreak + ' consecutive days completed';
    }}
  }} else {{
    banner.classList.remove('visible');
  }}
}}

function advancePhase() {{
  const advancedKey = 'sprint-phase-advanced';
  let advanced = parseInt(localStorage.getItem(advancedKey) || '0');
  advanced += 7;
  localStorage.setItem(advancedKey, advanced);
  // Reset streaks
  localStorage.setItem('sprint-streak-lakshya', '0');
  localStorage.setItem('sprint-streak-ridhi', '0');
  document.getElementById('phase-banner').classList.remove('visible');
  alert('Phase advanced! The next regeneration will show updated content.');
}}

// ============================================================
// MISSED TASKS BACKLOG
// ============================================================
function getMissedTasks() {{
  const raw = localStorage.getItem('sprint-missed-tasks');
  return raw ? JSON.parse(raw) : [];
}}

function saveMissedTasks(tasks) {{
  localStorage.setItem('sprint-missed-tasks', JSON.stringify(tasks));
}}

function addMissedTask(key, text, person, day) {{
  const tasks = getMissedTasks();
  // Don't duplicate
  if (tasks.find(t => t.key === key)) return;
  tasks.push({{ key: key, text: text, person: person, day: day }});
  saveMissedTasks(tasks);
  loadMissedTasks();
}}

function removeMissedTask(key) {{
  let tasks = getMissedTasks();
  tasks = tasks.filter(t => t.key !== key);
  saveMissedTasks(tasks);
  loadMissedTasks();
}}

function recoverMissedTask(key) {{
  // Mark the task as done and remove from missed
  localStorage.setItem(key, 'done');
  removeMissedTask(key);

  // Update UI if it's today's task
  const item = document.querySelector('.task-item[data-key="' + key + '"]');
  if (item) {{
    item.classList.remove('state-skipped');
    item.classList.add('state-done');
    item.querySelector('.done-btn').classList.add('active');
    item.querySelector('.skip-btn').classList.remove('active');
  }}
  checkAllDone();
  checkStars();
}}

function loadMissedTasks() {{
  const tasks = getMissedTasks();
  const container = document.getElementById('missed-list');
  const card = document.getElementById('missed-card');

  if (tasks.length === 0) {{
    card.style.display = 'none';
    return;
  }}

  card.style.display = 'block';
  container.innerHTML = '';

  tasks.forEach(t => {{
    // Skip tasks that have been completed since
    if (localStorage.getItem(t.key) === 'done') {{
      return;
    }}
    const div = document.createElement('div');
    div.className = 'missed-item';
    div.innerHTML = '<span class="missed-day">Day ' + t.day + '</span>' +
      '<span class="missed-person">' + t.person + '</span>' +
      '<span class="missed-text">' + t.text + '</span>' +
      '<button class="missed-recover-btn" onclick="recoverMissedTask(\\\'' + t.key + '\\\')">Done</button>';
    container.appendChild(div);
  }});

  // If all were filtered out (completed), hide the card
  if (container.children.length === 0) {{
    card.style.display = 'none';
  }}
}}

// ============================================================
// NOTES
// ============================================================
function saveNotes() {{
  const val = document.getElementById('notes-area').value;
  localStorage.setItem('sprint-notes-day' + DAY, val);
}}

// ============================================================
// COPY SKILL
// ============================================================
function copySkill(el) {{
  const text = el.querySelector('code').textContent;
  navigator.clipboard.writeText(text).then(() => {{
    el.classList.add('copied');
    el.querySelector('.copy-hint').textContent = 'copied!';
    setTimeout(() => {{
      el.classList.remove('copied');
      el.querySelector('.copy-hint').textContent = 'tap to copy';
    }}, 1500);
  }}).catch(() => {{
    const ta = document.createElement('textarea');
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
    el.classList.add('copied');
    el.querySelector('.copy-hint').textContent = 'copied!';
    setTimeout(() => {{
      el.classList.remove('copied');
      el.querySelector('.copy-hint').textContent = 'tap to copy';
    }}, 1500);
  }});
}}

// ============================================================
// INIT
// ============================================================
restoreAll();
</script>
</body>
</html>'''
    return html


def main():
    tasks, log = load_data()
    day_num = get_current_day(tasks)
    day_data, week_data = find_day(day_num, tasks)
    if not day_data:
        day_data, week_data = find_day(1, tasks)
        day_num = 1
    html = generate_html(tasks, log, day_num, day_data, week_data)
    out = DASHBOARD / "sprint-dashboard.html"
    out.write_text(html)
    print(f"Dashboard generated: {out} (Day {day_num})")

    # Auto-push to GitHub for Vercel deployment
    try:
        import subprocess
        dashboard_dir = str(DASHBOARD)
        subprocess.run(["git", "-C", dashboard_dir, "add", "sprint-dashboard.html"], check=True)
        subprocess.run(["git", "-C", dashboard_dir, "commit", "-m", f"Dashboard update: Day {day_num}"], check=True)
        subprocess.run(["git", "-C", dashboard_dir, "push"], check=True)
        print(f"Dashboard pushed to GitHub (Vercel will auto-deploy)")
    except subprocess.CalledProcessError as e:
        print(f"Warning: Failed to push to GitHub: {e}")


if __name__ == "__main__":
    main()
