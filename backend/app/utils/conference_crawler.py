import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import re
import logging

logger = logging.getLogger(__name__)

class ConferenceCrawler:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def fetch_url(self, url: str) -> Optional[str]:
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
            return response.text
        except requests.RequestException as e:
            logger.error(f"Failed to fetch URL {url}: {e}")
            return None
    
    def parse_conference_list(self, html: str, source_name: str) -> List[Dict]:
        conferences = []
        soup = BeautifulSoup(html, 'lxml')
        
        if source_name == "ccf_rankings":
            conferences = self._parse_ccf_conferences(soup)
        elif source_name == "wiki_conferences":
            conferences = self._parse_wiki_conferences(soup)
        else:
            conferences = self._parse_generic_conferences(soup, source_name)
        
        return conferences
    
    def _parse_ccf_conferences(self, soup: BeautifulSoup) -> List[Dict]:
        conferences = []
        tables = soup.find_all('table')
        
        for table in tables:
            rows = table.find_all('tr')[1:]
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 5:
                    try:
                        conference = {
                            'conference_name': cols[0].get_text(strip=True),
                            'conference_name_en': cols[1].get_text(strip=True) if len(cols) > 1 else None,
                            'level': self._extract_level(cols[2].get_text(strip=True)) if len(cols) > 2 else 'C',
                            'deadline_date': self._parse_date(cols[3].get_text(strip=True)) if len(cols) > 3 else None,
                            'conference_date': self._parse_date(cols[4].get_text(strip=True), is_conference_date=True) if len(cols) > 4 else None,
                            'location': cols[5].get_text(strip=True) if len(cols) > 5 else None,
                            'link_url': self._extract_link(cols[0]),
                            'source_name': 'CCF Rankings',
                            'source_url': 'https://www.ccf.org.cn/Academic_Evaluation/Conference_Rankings/'
                        }
                        
                        if conference['conference_name'] and conference['deadline_date']:
                            conferences.append(conference)
                    except Exception as e:
                        logger.warning(f"Failed to parse conference row: {e}")
                        continue
        
        return conferences
    
    def _parse_wiki_conferences(self, soup: BeautifulSoup) -> List[Dict]:
        conferences = []
        tables = soup.find_all('table', {'class': 'wikitable'})
        
        for table in tables:
            rows = table.find_all('tr')[1:]
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 4:
                    try:
                        conference = {
                            'conference_name': cols[0].get_text(strip=True),
                            'conference_name_en': cols[0].get_text(strip=True),
                            'level': self._extract_level_from_name(cols[0].get_text(strip=True)),
                            'deadline_date': self._parse_date(cols[1].get_text(strip=True)) if len(cols) > 1 else None,
                            'conference_date': self._parse_date(cols[2].get_text(strip=True), is_conference_date=True) if len(cols) > 2 else None,
                            'location': cols[3].get_text(strip=True) if len(cols) > 3 else None,
                            'link_url': self._extract_link(cols[0]),
                            'source_name': 'Wiki CFPs',
                            'source_url': 'https://www.wikicfp.com/cfp/'
                        }
                        
                        if conference['conference_name'] and conference['deadline_date']:
                            conferences.append(conference)
                    except Exception as e:
                        logger.warning(f"Failed to parse wiki conference row: {e}")
                        continue
        
        return conferences
    
    def _parse_generic_conferences(self, soup: BeautifulSoup, source_name: str) -> List[Dict]:
        conferences = []
        
        conference_items = soup.find_all(['div', 'tr'], class_=re.compile(r'conference|item|row', re.I))
        
        if not conference_items:
            conference_items = soup.find_all('tr')[1:]
        
        for item in conference_items:
            try:
                text = item.get_text(strip=True)
                links = item.find_all('a')
                
                if links:
                    link = links[0]
                    conference_name = link.get_text(strip=True)
                    link_url = link.get('href', '')
                    
                    if link_url and not link_url.startswith('http'):
                        link_url = f"https://{link_url.lstrip('/')}"
                    
                    deadline_date = self._extract_date_from_text(text)
                    conference_date = self._extract_conference_date_from_text(text)
                    location = self._extract_location_from_text(text)
                    level = self._extract_level_from_text(text)
                    
                    if conference_name and deadline_date:
                        conference = {
                            'conference_name': conference_name,
                            'conference_name_en': conference_name,
                            'level': level,
                            'deadline_date': deadline_date,
                            'conference_date': conference_date,
                            'location': location,
                            'link_url': link_url,
                            'source_name': source_name,
                            'source_url': ''
                        }
                        conferences.append(conference)
            except Exception as e:
                logger.warning(f"Failed to parse generic conference: {e}")
                continue
        
        return conferences
    
    def _extract_link(self, element) -> Optional[str]:
        if not element:
            return None
        link = element.find('a')
        if link and link.get('href'):
            href = link.get('href')
            if href.startswith('http'):
                return href
            elif href.startswith('//'):
                return f"https:{href}"
        return None
    
    def _extract_level(self, level_text: str) -> str:
        level_text = level_text.upper()
        if 'A' in level_text or 'TOP' in level_text:
            return 'A'
        elif 'B' in level_text:
            return 'B'
        else:
            return 'C'
    
    def _extract_level_from_name(self, name: str) -> str:
        name_upper = name.upper()
        a_conferences = ['SIGGRAPH', 'SIGKDD', 'SIGMOD', 'VLDB', 'ICML', 'NIPS', 'NEURIPS', 'CVPR', 'ICCV', 'AAAI', 'IJCAI']
        b_conferences = ['WSDM', 'CIKM', 'EMNLP', 'NAACL', 'ACL', 'ECCV', 'ICLR', 'AISTATS']
        
        for conf in a_conferences:
            if conf in name_upper:
                return 'A'
        for conf in b_conferences:
            if conf in name_upper:
                return 'B'
        return 'C'
    
    def _extract_level_from_text(self, text: str) -> str:
        text_upper = text.upper()
        if 'CCF-A' in text_upper or 'CCF A' in text_upper:
            return 'A'
        elif 'CCF-B' in text_upper or 'CCF B' in text_upper:
            return 'B'
        elif 'CCF-C' in text_upper or 'CCF C' in text_upper:
            return 'C'
        else:
            return self._extract_level_from_name(text)
    
    def _parse_date(self, date_str: str, is_conference_date: bool = False) -> Optional[datetime]:
        if not date_str or date_str.lower() in ['n/a', 'tbd', 'pending', '']:
            return None
        
        date_str = date_str.strip()
        
        patterns = [
            r'(\d{4})-(\d{1,2})-(\d{1,2})',
            r'(\d{1,2})/(\d{1,2})/(\d{4})',
            r'(\d{1,2})-(\w{3})-(\d{4})',
            r'(\w{3})\s+(\d{1,2}),?\s+(\d{4})',
            r'(\d{4})\s+(\w{3})\s+(\d{1,2})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, date_str)
            if match:
                try:
                    if len(match.groups()) == 3:
                        if pattern == r'(\d{4})-(\d{1,2})-(\d{1,2})':
                            year, month, day = match.groups()
                        elif pattern == r'(\d{1,2})/(\d{1,2})/(\d{4})':
                            month, day, year = match.groups()
                        else:
                            year, month, day = self._parse_date_parts(match.groups(), pattern)
                        
                        year = int(year)
                        month = int(month) if str(month).isdigit() else self._month_to_number(str(month))
                        day = int(day)
                        
                        if year < 100:
                            year += 2000
                        
                        return datetime(year, month, day, 23, 59, 59)
                except (ValueError, TypeError):
                    continue
        
        return self._extract_date_from_text(date_str)
    
    def _parse_date_parts(self, groups, pattern):
        if len(groups) == 3:
            if pattern == r'(\d{1,2})-(\w{3})-(\d{4})':
                day, month, year = groups
                return year, month, day
            elif pattern == r'(\w{3})\s+(\d{1,2}),?\s+(\d{4})':
                month, day, year = groups
                return year, month, day
            elif pattern == r'(\d{4})\s+(\w{3})\s+(\d{1,2})':
                year, month, day = groups
                return year, month, day
        return groups[2], groups[1], groups[0]
    
    def _month_to_number(self, month_str: str) -> int:
        month_map = {
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
            'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12,
            'january': 1, 'february': 2, 'march': 3, 'april': 4, 'june': 6,
            'july': 7, 'august': 8, 'september': 9, 'october': 10, 'november': 11, 'december': 12
        }
        return month_map.get(month_str.lower(), 1)
    
    def _extract_date_from_text(self, text: str) -> Optional[datetime]:
        now = datetime.now()
        
        patterns = [
            r'(?:deadline|due|submission)[^\d]*(\d{4})-(\d{1,2})-(\d{1,2})',
            r'(?:deadline|due|submission)[^\d]*(\d{1,2})/(\d{1,2})/(\d{4})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    if pattern.startswith(r'(?:deadline|due|submission)[^\d]*(\d{4})-'):
                        year, month, day = match.groups()
                    else:
                        month, day, year = match.groups()
                    
                    year = int(year)
                    month = int(month)
                    day = int(day)
                    
                    if year < 100:
                        year += 2000
                    
                    return datetime(year, month, day, 23, 59, 59)
                except (ValueError, TypeError):
                    continue
        
        return None
    
    def _extract_conference_date_from_text(self, text: str) -> Optional[datetime]:
        patterns = [
            r'(?:conference|event|meeting)[^\d]*(\d{4})-(\d{1,2})-(\d{1,2})',
            r'(?:conference|event|meeting)[^\d]*(\d{1,2})/(\d{1,2})/(\d{4})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    if pattern.startswith(r'(?:conference|event|meeting)[^\d]*(\d{4})-'):
                        year, month, day = match.groups()
                    else:
                        month, day, year = match.groups()
                    
                    year = int(year)
                    month = int(month)
                    day = int(day)
                    
                    if year < 100:
                        year += 2000
                    
                    return datetime(year, month, day)
                except (ValueError, TypeError):
                    continue
        
        return None
    
    def _extract_location_from_text(self, text: str) -> Optional[str]:
        location_patterns = [
            r'(?:location|place|venue|city)[^\w]*([\w\s,]+?)(?:\n|$|\.|,)',
            r'(?:in|at)[\s]+([A-Z][\w\s,]+?)(?:\n|$|\.|,)',
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                location = match.group(1).strip()
                if len(location) > 2 and len(location) < 100:
                    return location
        
        return None
    
    def crawl_conferences(self, sources: List[Dict]) -> List[Dict]:
        all_conferences = []
        
        for source in sources:
            url = source.get('url')
            source_name = source.get('name', 'unknown')
            
            logger.info(f"Crawling conferences from {source_name}: {url}")
            
            html = self.fetch_url(url)
            if html:
                conferences = self.parse_conference_list(html, source_name)
                all_conferences.extend(conferences)
                logger.info(f"Found {len(conferences)} conferences from {source_name}")
        
        return all_conferences
    
    def filter_upcoming_conferences(self, conferences: List[Dict], days: int = 90) -> List[Dict]:
        now = datetime.now()
        cutoff_date = now + timedelta(days=days)
        
        upcoming = []
        for conf in conferences:
            deadline = conf.get('deadline_date')
            if deadline and now <= deadline <= cutoff_date:
                upcoming.append(conf)
        
        return upcoming
    
    def close(self):
        if self.session:
            self.session.close()

def get_default_crawler_sources() -> List[Dict]:
    return [
        {
            'name': 'ccf_rankings',
            'url': 'https://www.ccf.org.cn/Academic_Evaluation/Conference_Rankings/',
            'description': 'CCF推荐国际学术会议和期刊目录'
        },
        {
            'name': 'wiki_conferences',
            'url': 'https://www.wikicfp.com/cfp/call?conference=computer%20science',
            'description': 'WikiCFP计算机科学会议'
        },
        {
            'name': 'ai_conferences',
            'url': 'https://aideadlin.es/',
            'description': 'AI会议截止日期'
        }
    ]

if __name__ == "__main__":
    crawler = ConferenceCrawler()
    sources = get_default_crawler_sources()
    
    print("Testing conference crawler...")
    conferences = crawler.crawl_conferences(sources[:1])
    print(f"Total conferences found: {len(conferences)}")
    
    if conferences:
        print("\nSample conferences:")
        for conf in conferences[:3]:
            print(f"  - {conf['conference_name']} (Level: {conf['level']})")
            print(f"    Deadline: {conf.get('deadline_date')}")
            print(f"    Link: {conf.get('link_url')}")
    
    crawler.close()
