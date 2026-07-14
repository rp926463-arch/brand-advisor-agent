import random
from datetime import datetime

import structlog
from apscheduler.schedulers.asyncio import AsyncIOScheduler  # type: ignore[import-untyped]
from apscheduler.triggers.cron import CronTrigger  # type: ignore[import-untyped]

from notification_service.metrics_collector import snapshot_metrics
from notification_service.telegram_client import send_telegram_message

logger = structlog.get_logger(__name__)

CONTENT_PILLARS = [
    "Data Engineering Deep Dives",
    "RAG & AI Engineering",
    "Tool Comparisons",
    "Career & Learning",
    "Building in Public",
]

ENGAGEMENT_TARGETS = [
    "data engineering creators (Zach Wilson, Seattle Data Guy, Joe Reis)",
    "AI/ML builders (practical, not hype)",
    "Indian tech community leaders (Sumit Mittal, Ankit Rathi)",
]


async def daily_post_reminder() -> None:
    pillar = CONTENT_PILLARS[datetime.now().weekday() % len(CONTENT_PILLARS)]
    msg = (
        f"*🎯 Time to Post on LinkedIn*\n\n"
        f"Today's content pillar: *{pillar}*\n\n"
        f"Quick options:\n"
        f"• Share a production insight from work\n"
        f"• Compress a recent article into a post\n"
        f"• Share a hot take on a trending topic\n\n"
        f"_Need ideas? Ask your Brand Advisor._"
    )
    await send_telegram_message(msg)


async def engagement_reminder() -> None:
    target = random.choice(ENGAGEMENT_TARGETS)  # noqa: S311
    msg = (
        f"*💬 Engagement Time*\n\n"
        f"Comment thoughtfully on 5 posts from:\n"
        f"_{target}_\n\n"
        f"Remember: add your own experience, not just 'great post!'"
    )
    await send_telegram_message(msg)


async def weekly_report() -> None:
    results = await snapshot_metrics()

    medium = results.get("medium", {})
    linkedin = results.get("linkedin", {})

    msg = (
        f"*📊 Weekly Brand Report*\n"
        f"_{datetime.now().strftime('%B %d, %Y')}_\n\n"
        f"*Medium*\n"
        f"• Followers: {medium.get('followers_count', 'N/A')}\n\n"
        f"*LinkedIn*\n"
        f"• Followers: {linkedin.get('followers', 'N/A')}\n"
        f"• Connections: {linkedin.get('connections', 'N/A')}\n\n"
        f"*Action Items*\n"
        f"• Review your top-performing content this week\n"
        f"• Plan next week's posts (aim for 2 LinkedIn posts)\n"
        f"• Draft one long-form article for Medium\n\n"
        f"_Open your Brand Advisor for detailed analysis._"
    )
    await send_telegram_message(msg)


async def daily_metrics_snapshot() -> None:
    await snapshot_metrics()
    logger.info("Daily metrics snapshot completed")


def create_scheduler() -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone="Asia/Kolkata")

    # Weekdays 7:30 AM IST — post reminder
    scheduler.add_job(
        daily_post_reminder,
        CronTrigger(day_of_week="mon-fri", hour=7, minute=30),
        id="daily_post_reminder",
    )

    # Weekdays 12:30 PM IST — engage reminder
    scheduler.add_job(
        engagement_reminder,
        CronTrigger(day_of_week="mon-fri", hour=12, minute=30),
        id="engagement_reminder",
    )

    # Saturday 10:00 AM IST — weekly report
    scheduler.add_job(
        weekly_report,
        CronTrigger(day_of_week="sat", hour=10, minute=0),
        id="weekly_report",
    )

    # Daily 11:55 PM IST — metrics snapshot
    scheduler.add_job(
        daily_metrics_snapshot,
        CronTrigger(hour=23, minute=55),
        id="daily_metrics_snapshot",
    )

    return scheduler
