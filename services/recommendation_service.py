"""Generates a real, data-driven 'what to study next' recommendation.

No fake numbers: it reads directly from the TopicPerformance table which is
updated every time a student answers a quiz question or submits a coding
challenge (see xp_service.record_topic_result).
"""
from models.progress import TopicPerformance


def get_topic_breakdown(user_id):
    rows = TopicPerformance.query.filter_by(user_id=user_id).all()
    return sorted(
        [{"topic": r.topic, "percent": r.percent, "total_points": r.total_points} for r in rows],
        key=lambda x: x["percent"],
    )


def recommend_next_topic(user_id):
    breakdown = [b for b in get_topic_breakdown(user_id) if b["total_points"] > 0]
    if not breakdown:
        return {
            "topic": "variables",
            "percent": 0,
            "message": "Start your quest! Complete a few lessons so we can analyze your strengths.",
        }

    weakest = breakdown[0]
    if weakest["percent"] >= 85:
        return {
            "topic": weakest["topic"],
            "percent": weakest["percent"],
            "message": "You're doing great across every topic you've tried. Keep pushing into new worlds!",
        }

    return {
        "topic": weakest["topic"],
        "percent": weakest["percent"],
        "message": f"Practice {weakest['topic'].title()} before moving on — "
                   f"you're currently at {weakest['percent']}% mastery there.",
    }
