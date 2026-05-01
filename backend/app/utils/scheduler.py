import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger

from app.database import SessionLocal
from app.models.models import Notification, ConferenceDDL, NotificationType, NotificationSource, ConferenceLevel
from app.utils.conference_crawler import ConferenceCrawler, get_default_crawler_sources

logger = logging.getLogger(__name__)

class ConferenceDDLScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.crawler = ConferenceCrawler()
        self.is_running = False
    
    def start(self):
        if self.is_running:
            logger.warning("Scheduler is already running")
            return
        
        self._setup_jobs()
        self.scheduler.start()
        self.is_running = True
        logger.info("Conference DDL Scheduler started")
    
    def stop(self):
        if self.is_running:
            self.scheduler.shutdown()
            self.crawler.close()
            self.is_running = False
            logger.info("Conference DDL Scheduler stopped")
    
    def _setup_jobs(self):
        self.scheduler.add_job(
            self.crawl_and_update_conferences,
            CronTrigger(hour=2, minute=0),
            id='daily_conference_crawl',
            name='Daily conference DDL crawl',
            replace_existing=True
        )
        
        self.scheduler.add_job(
            self.cleanup_expired_conferences,
            CronTrigger(hour=3, minute=0),
            id='daily_cleanup',
            name='Daily cleanup of expired conferences',
            replace_existing=True
        )
        
        self.scheduler.add_job(
            self.send_reminder_notifications,
            CronTrigger(hour=8, minute=0),
            id='daily_reminder',
            name='Daily reminder for upcoming deadlines',
            replace_existing=True
        )
        
        logger.info("Scheduled jobs configured")
    
    def crawl_and_update_conferences(self):
        logger.info("Starting conference DDL crawl and update")
        
        db: Session = SessionLocal()
        try:
            sources = get_default_crawler_sources()
            conferences = self.crawler.crawl_conferences(sources)
            
            logger.info(f"Crawled {len(conferences)} conferences from sources")
            
            for conf_data in conferences:
                self._update_or_create_conference_ddl(db, conf_data)
            
            db.commit()
            logger.info("Conference DDL update completed successfully")
            
        except Exception as e:
            logger.error(f"Error during conference crawl: {e}", exc_info=True)
            db.rollback()
        finally:
            db.close()
    
    def _update_or_create_conference_ddl(self, db: Session, conf_data: Dict):
        conference_name = conf_data.get('conference_name', '')
        deadline_date = conf_data.get('deadline_date')
        source_name = conf_data.get('source_name', '')
        
        if not conference_name or not deadline_date:
            return
        
        existing_ddl = db.query(ConferenceDDL).filter(
            ConferenceDDL.conference_name == conference_name,
            ConferenceDDL.deadline_date == deadline_date
        ).first()
        
        if existing_ddl:
            self._update_existing_conference_ddl(db, existing_ddl, conf_data)
        else:
            self._create_new_conference_ddl(db, conf_data)
    
    def _create_new_conference_ddl(self, db: Session, conf_data: Dict):
        conference_name = conf_data.get('conference_name', '')
        level = conf_data.get('level', 'C')
        deadline_date = conf_data.get('deadline_date')
        
        notification_title = f"【{level}类会议】{conference_name} 投稿截止提醒"
        notification_content = self._generate_notification_content(conf_data)
        
        notification = Notification(
            title=notification_title,
            content=notification_content,
            type=NotificationType.CONFERENCE_DDL,
            source=NotificationSource.AUTO,
            priority=self._calculate_priority(level, deadline_date),
            expires_at=deadline_date,
            is_read=False
        )
        db.add(notification)
        db.flush()
        
        conference_ddl = ConferenceDDL(
            notification_id=notification.id,
            conference_name=conference_name,
            conference_name_en=conf_data.get('conference_name_en'),
            level=level,
            deadline_date=deadline_date,
            notification_date=datetime.now(),
            conference_date=conf_data.get('conference_date'),
            location=conf_data.get('location'),
            link_url=conf_data.get('link_url'),
            description=conf_data.get('description'),
            keywords=conf_data.get('keywords'),
            source_url=conf_data.get('source_url'),
            source_name=conf_data.get('source_name'),
            last_updated=datetime.now(),
            is_expired=False
        )
        db.add(conference_ddl)
        
        logger.info(f"Created new conference DDL: {conference_name} (Level: {level})")
    
    def _update_existing_conference_ddl(self, db: Session, existing_ddl: ConferenceDDL, conf_data: Dict):
        updated = False
        
        if conf_data.get('conference_name_en') and existing_ddl.conference_name_en != conf_data.get('conference_name_en'):
            existing_ddl.conference_name_en = conf_data.get('conference_name_en')
            updated = True
        
        if conf_data.get('level') and existing_ddl.level != conf_data.get('level'):
            existing_ddl.level = conf_data.get('level')
            updated = True
        
        if conf_data.get('conference_date') and existing_ddl.conference_date != conf_data.get('conference_date'):
            existing_ddl.conference_date = conf_data.get('conference_date')
            updated = True
        
        if conf_data.get('location') and existing_ddl.location != conf_data.get('location'):
            existing_ddl.location = conf_data.get('location')
            updated = True
        
        if conf_data.get('link_url') and existing_ddl.link_url != conf_data.get('link_url'):
            existing_ddl.link_url = conf_data.get('link_url')
            updated = True
        
        if conf_data.get('description') and existing_ddl.description != conf_data.get('description'):
            existing_ddl.description = conf_data.get('description')
            updated = True
        
        if updated:
            existing_ddl.last_updated = datetime.now()
            
            notification = db.query(Notification).filter(
                Notification.id == existing_ddl.notification_id
            ).first()
            
            if notification:
                notification.title = f"【{existing_ddl.level}类会议】{existing_ddl.conference_name} 投稿截止提醒"
                notification.content = self._generate_notification_content({
                    'conference_name': existing_ddl.conference_name,
                    'level': existing_ddl.level,
                    'deadline_date': existing_ddl.deadline_date,
                    'conference_date': existing_ddl.conference_date,
                    'location': existing_ddl.location,
                    'link_url': existing_ddl.link_url
                })
                notification.updated_at = datetime.now()
            
            logger.info(f"Updated conference DDL: {existing_ddl.conference_name}")
    
    def _generate_notification_content(self, conf_data: Dict) -> str:
        conference_name = conf_data.get('conference_name', '未知会议')
        level = conf_data.get('level', 'C')
        deadline_date = conf_data.get('deadline_date')
        conference_date = conf_data.get('conference_date')
        location = conf_data.get('location', '待定')
        link_url = conf_data.get('link_url', '')
        
        content_parts = [
            f"会议名称：{conference_name}",
            f"会议级别：{level}类",
            f"投稿截止：{deadline_date.strftime('%Y-%m-%d %H:%M:%S') if deadline_date else '待定'}",
        ]
        
        if conference_date:
            content_parts.append(f"会议日期：{conference_date.strftime('%Y-%m-%d') if conference_date else '待定'}")
        
        content_parts.append(f"会议地点：{location}")
        
        if link_url:
            content_parts.append(f"会议链接：{link_url}")
        
        content_parts.append("\n请及时准备投稿，切勿错过截止日期！")
        
        return "\n".join(content_parts)
    
    def _calculate_priority(self, level: str, deadline_date: Optional[datetime]) -> int:
        if not deadline_date:
            return 0
        
        now = datetime.now()
        days_until_deadline = (deadline_date - now).days
        
        level_priority = {'A': 3, 'B': 2, 'C': 1}
        base_priority = level_priority.get(level, 1)
        
        if days_until_deadline <= 3:
            base_priority += 2
        elif days_until_deadline <= 7:
            base_priority += 1
        
        return min(base_priority, 5)
    
    def cleanup_expired_conferences(self):
        logger.info("Starting cleanup of expired conferences")
        
        db: Session = SessionLocal()
        try:
            now = datetime.now()
            
            expired_ddls = db.query(ConferenceDDL).filter(
                ConferenceDDL.deadline_date < now,
                ConferenceDDL.is_expired == False
            ).all()
            
            for ddl in expired_ddls:
                ddl.is_expired = True
                
                notification = db.query(Notification).filter(
                    Notification.id == ddl.notification_id
                ).first()
                
                if notification:
                    notification.is_read = True
                
                logger.info(f"Marked conference DDL as expired: {ddl.conference_name}")
            
            db.commit()
            logger.info(f"Cleanup completed. Marked {len(expired_ddls)} conferences as expired.")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}", exc_info=True)
            db.rollback()
        finally:
            db.close()
    
    def send_reminder_notifications(self):
        logger.info("Checking for upcoming deadlines to send reminders")
        
        db: Session = SessionLocal()
        try:
            now = datetime.now()
            reminder_days = [7, 3, 1]
            
            for days in reminder_days:
                target_date = now + timedelta(days=days)
                next_day = target_date + timedelta(days=1)
                
                upcoming_ddls = db.query(ConferenceDDL).filter(
                    ConferenceDDL.deadline_date >= target_date,
                    ConferenceDDL.deadline_date < next_day,
                    ConferenceDDL.is_expired == False
                ).all()
                
                for ddl in upcoming_ddls:
                    reminder_title = f"【提醒】{ddl.conference_name} 投稿截止还有 {days} 天"
                    reminder_content = self._generate_reminder_content(ddl, days)
                    
                    reminder_notification = Notification(
                        title=reminder_title,
                        content=reminder_content,
                        type=NotificationType.CONFERENCE_DDL,
                        source=NotificationSource.AUTO,
                        priority=self._calculate_priority(ddl.level, ddl.deadline_date),
                        expires_at=ddl.deadline_date,
                        is_read=False
                    )
                    db.add(reminder_notification)
                    
                    logger.info(f"Created reminder for {ddl.conference_name}: {days} days remaining")
            
            db.commit()
            logger.info("Reminder notifications sent successfully")
            
        except Exception as e:
            logger.error(f"Error sending reminders: {e}", exc_info=True)
            db.rollback()
        finally:
            db.close()
    
    def _generate_reminder_content(self, ddl: ConferenceDDL, days_remaining: int) -> str:
        content_parts = [
            f"【重要提醒】距离投稿截止还有 {days_remaining} 天！",
            "",
            f"会议名称：{ddl.conference_name}",
            f"会议级别：{ddl.level}类",
            f"截止时间：{ddl.deadline_date.strftime('%Y-%m-%d %H:%M:%S') if ddl.deadline_date else '待定'}",
        ]
        
        if ddl.location:
            content_parts.append(f"会议地点：{ddl.location}")
        
        if ddl.link_url:
            content_parts.append(f"会议链接：{ddl.link_url}")
        
        content_parts.append("\n请抓紧时间准备和提交论文！")
        
        return "\n".join(content_parts)
    
    def run_manual_crawl(self) -> Dict:
        logger.info("Running manual conference crawl")
        
        db: Session = SessionLocal()
        try:
            sources = get_default_crawler_sources()
            conferences = self.crawler.crawl_conferences(sources)
            
            new_count = 0
            updated_count = 0
            
            for conf_data in conferences:
                conference_name = conf_data.get('conference_name', '')
                deadline_date = conf_data.get('deadline_date')
                
                if not conference_name or not deadline_date:
                    continue
                
                existing_ddl = db.query(ConferenceDDL).filter(
                    ConferenceDDL.conference_name == conference_name,
                    ConferenceDDL.deadline_date == deadline_date
                ).first()
                
                if existing_ddl:
                    self._update_existing_conference_ddl(db, existing_ddl, conf_data)
                    updated_count += 1
                else:
                    self._create_new_conference_ddl(db, conf_data)
                    new_count += 1
            
            db.commit()
            
            result = {
                "success": True,
                "total_crawled": len(conferences),
                "new_created": new_count,
                "updated": updated_count,
                "message": f"手动爬取完成：共获取 {len(conferences)} 条会议信息，新增 {new_count} 条，更新 {updated_count} 条"
            }
            
            logger.info(f"Manual crawl completed: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error during manual crawl: {e}", exc_info=True)
            db.rollback()
            return {
                "success": False,
                "error": str(e),
                "message": "手动爬取失败"
            }
        finally:
            db.close()

conference_scheduler = ConferenceDDLScheduler()

def init_scheduler():
    conference_scheduler.start()

def shutdown_scheduler():
    conference_scheduler.stop()
