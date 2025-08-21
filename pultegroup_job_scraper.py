#!/usr/bin/env python3

import requests
import json
import csv
import time
import sys
from typing import List, Dict, Optional
from urllib.parse import urljoin
import math


class PulteGroupJobScraper:
    
    def __init__(self):
        self.base_url = "https://pultegroup.wd1.myworkdayjobs.com"
        self.api_url = "https://pultegroup.wd1.myworkdayjobs.com/wday/cxs/pultegroup/PGI/jobs"
        self.session = requests.Session()
        self.setup_session()
        
    def setup_session(self):
        headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Origin': 'https://pultegroup.wd1.myworkdayjobs.com',
            'Referer': 'https://pultegroup.wd1.myworkdayjobs.com/PGI',
        }
        self.session.headers.update(headers)
        
    def get_initial_cookies(self):
        try:
            print("Getting initial cookies...")
            response = self.session.get("https://pultegroup.wd1.myworkdayjobs.com/PGI")
            if response.status_code == 200:
                print("Successfully got initial cookies")
                return True
            else:
                print(f"Failed to get cookies, status code: {response.status_code}")
                return False
        except Exception as e:
            print(f"Error getting cookies: {e}")
            return False
    
    def fetch_jobs(self, offset: int = 0, limit: int = 20, search_text: str = "") -> Optional[Dict]:
        payload = {
            "appliedFacets": {},
            "limit": limit,
            "offset": offset,
            "searchText": search_text
        }
        
        try:
            print(f"Fetching page {offset//limit + 1} (offset: {offset})...")
            response = self.session.post(
                self.api_url,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                job_count = len(data.get('jobPostings', []))
                total = data.get('total', 0)
                print(f"Successfully got {job_count} jobs (total: {total})")
                return data
            else:
                print(f"Request failed, status code: {response.status_code}")
                print(f"Response: {response.text[:200]}...")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Network error: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
            return None
        except Exception as e:
            print(f"Unknown error: {e}")
            return None
    
    def extract_job_data(self, job_posting: Dict) -> Dict[str, str]:
        return {
            'job_id': job_posting.get('bulletFields', [''])[0] if job_posting.get('bulletFields') else '',
            'title': job_posting.get('title', ''),
            'location': job_posting.get('locationsText', ''),
            'posted_date': job_posting.get('postedOn', ''),
            'external_path': job_posting.get('externalPath', ''),
            'full_url': urljoin(self.base_url, job_posting.get('externalPath', '')) if job_posting.get('externalPath') else ''
        }
    
    def scrape_all_jobs(self, search_text: str = "") -> List[Dict[str, str]]:
        all_jobs = []
        limit = 20
        offset = 0
        
        if not self.get_initial_cookies():
            print("Cannot get initial cookies, continuing...")
        
        print("Starting to scrape job data...")
        first_page = self.fetch_jobs(offset=0, limit=limit, search_text=search_text)
        
        if not first_page:
            print("Cannot get first page data, scraping failed")
            return []
        
        total_jobs = first_page.get('total', 0)
        total_pages = math.ceil(total_jobs / limit)
        
        print(f"Total jobs: {total_jobs}")
        print(f"Total pages: {total_pages}")
        print(f"Jobs per page: {limit}")
        job_postings = first_page.get('jobPostings', [])
        for job in job_postings:
            job_data = self.extract_job_data(job)
            all_jobs.append(job_data)
        
        for page in range(1, total_pages):
            offset = page * limit
            
            time.sleep(1)
            
            page_data = self.fetch_jobs(offset=offset, limit=limit, search_text=search_text)
            
            if page_data:
                job_postings = page_data.get('jobPostings', [])
                for job in job_postings:
                    job_data = self.extract_job_data(job)
                    all_jobs.append(job_data)
            else:
                print(f"Page {page + 1} data failed, skipping...")
                continue
        
        print(f"Scraping completed! Got {len(all_jobs)} job records")
        return all_jobs
    
    def save_to_csv(self, jobs_data: List[Dict[str, str]], filename: str = "pultegroup_jobs.csv"):
        if not jobs_data:
            print("No data to save")
            return
        
        fieldnames = ['job_id', 'title', 'location', 'posted_date', 'external_path', 'full_url']
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                
                for job in jobs_data:
                    writer.writerow(job)
            
            print(f"Data successfully saved to {filename}")
            print(f"File contains {len(jobs_data)} job records")
            
        except Exception as e:
            print(f"Error saving CSV file: {e}")
    
    def run(self, search_text: str = "", output_file: str = "pultegroup_jobs.csv"):
        print("=" * 60)
        print("PulteGroup Job Scraper")
        print("=" * 60)
        
        if search_text:
            print(f"Search keyword: '{search_text}'")
        
        jobs_data = self.scrape_all_jobs(search_text=search_text)
        
        if jobs_data:
            self.save_to_csv(jobs_data, output_file)
            
            print(f"\nFirst 5 records preview:")
            print("-" * 80)
            for i, job in enumerate(jobs_data[:5], 1):
                print(f"{i}. {job['title']} - {job['location']} - {job['posted_date']}")
            print("-" * 80)
        else:
            print("No data retrieved")


def main():
    scraper = PulteGroupJobScraper()
    
    search_keyword = ""
    output_filename = "pultegroup_jobs.csv"
    
    if len(sys.argv) > 1:
        search_keyword = sys.argv[1]
        print(f"Using command line search keyword: '{search_keyword}'")
    
    if len(sys.argv) > 2:
        output_filename = sys.argv[2]
    
    try:
        scraper.run(search_text=search_keyword, output_file=output_filename)
    except KeyboardInterrupt:
        print("\nUser cancelled the operation")
    except Exception as e:
        print(f"\nUnexpected error occurred: {e}")


if __name__ == "__main__":
    main()
