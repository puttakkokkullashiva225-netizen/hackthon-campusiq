from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()

def start_scheduler():
    from agents.notification_agent import run_notification_agent
    from agents.assignment_agent import run_assignment_agent
    from agents.fee_agent import run_fee_agent
    from agents.internship_agent import run_internship_agent
    from agents.wellbeing_agent import run_wellbeing_agent

    scheduler.add_job(
        run_notification_agent,
        CronTrigger(hour=7, minute=0),
        id="notification_agent",
        name="Daily Notification Agent",
        replace_existing=True
    )

    scheduler.add_job(
        run_assignment_agent,
        CronTrigger(hour=7, minute=30),
        id="assignment_agent",
        name="Daily Assignment Agent",
        replace_existing=True
    )

    scheduler.add_job(
        run_fee_agent,
        CronTrigger(hour=8, minute=0),
        id="fee_agent",
        name="Daily Fee Agent",
        replace_existing=True
    )

    scheduler.add_job(
        run_internship_agent,
        CronTrigger(hour=0, minute=0),
        id="internship_agent",
        name="Nightly Internship Agent",
        replace_existing=True
    )

    scheduler.add_job(
        run_wellbeing_agent,
        IntervalTrigger(minutes=90),
        id="wellbeing_agent",
        name="Wellbeing Reminder Agent",
        replace_existing=True
    )

    scheduler.start()
    logger.info("All agents scheduled and running")

def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler stopped")