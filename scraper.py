import aiohttp
import asyncio
from bs4 import BeautifulSoup
import time
from database import save_to_database, save_all_database_to_file
#====================================================================================================
async def fetch_with_retry(url, session, max_retries=3):
    for attempt in range(max_retries):
        try:
            async with session.get(url) as response:
                if response.status != 200:
                    raise aiohttp.ClientError(f"Bad status:{response.status}")
                result = await response.text()
                return result
        except Exception as e:
            if attempt == max_retries - 1:
                print(f"Failed in retrieving after {max_retries} times.")
                return None
            print(f"Failed in attemp {attempt+1}. Retry in {2**attempt} seconds")
            await asyncio.sleep(2 ** attempt)
#====================================================================================================
async def scrape_single_page(url, session, source):
    html =await fetch_with_retry(url, session)
    if not html:
        return []
    soup = BeautifulSoup(html , 'lxml')
    
    all_cards = soup.find_all('article' , class_='card job-card_jobCard__MkcJD')
    tasks = [parse_job_card(card, source, session) for card in all_cards]
    all_cards_list = await asyncio.gather(*tasks)
    return all_cards_list
#====================================================================================================
def parse_job_card_basic(card, source):
    """Parse job card HTML - no async, no fetching"""
    title = card.find('h2').text
    company = card.find('a', class_='job-card_profileUrl__fRi56 gtmJobListingPostedBy').text
    meta_data = card.find_all('li', class_='job-card_jobMetadata__item___QNud list-group-item')
    location = meta_data[1].text if len(meta_data) > 1 else 'Not listed'
    salary = meta_data[0].text if len(meta_data) > 0 else 'Not listed'
    url = card.find('h2', class_='job-card_jobResultHeading__title__IQ8iT')
    url = 'https://www.reed.co.uk' + url.find('a')['href']
    posted_date = card.find('div', class_='job-card_jobResultHeading__postedBy__sK_25').text
    posted_date = posted_date.split('by')[0].strip()
    
    return {
        'title': title,
        'company': company,
        'location': location,
        'salary': salary,
        'url': url,
        'posted_date': posted_date,
        'source': source
    }
#====================================================================================================
async def parse_job_card(card, source,session):
    title = card.find('h2').text
    company = card.find('a' , class_='job-card_profileUrl__fRi56 gtmJobListingPostedBy').text
    meta_data = card.find_all('li', class_='job-card_jobMetadata__item___QNud list-group-item')
    location = meta_data[1].text if len(meta_data) >1 else 'Not listed'
    salary = meta_data[0].text if len(meta_data)>0 else 'Not listed'
    url = card.find('h2' , class_='job-card_jobResultHeading__title__IQ8iT')
    url = 'https://www.reed.co.uk' + url.find('a')['href']
    description = await fetch_job_description(url,session)
    posted_date = card.find('div' , class_='job-card_jobResultHeading__postedBy__sK_25').text
    posted_date = posted_date.split('by')[0].strip()
    return {
    'title' : title,
    'company' : company,
    'location' : location,
    'salary' : salary,
    'url' : url,
    'posted_date' : posted_date,
    'source' : source,
    'description': description
    }  
#====================================================================================================
async def fetch_job_description(job_url, session):
    await asyncio.sleep(0.5)
    url = job_url
    try:
        async with session.get(url) as response:
            if response.status != 200:
                raise aiohttp.ClientError(f"Bad status:{response.status}")
            html = await response.text()
            soup= BeautifulSoup(html , 'lxml')
            pack_description = soup.find('div', class_='description')
            if pack_description:
                text = pack_description.text.strip()
                text = " ".join(text.split())
                return text
            return "No description found"
    except Exception as e:
        return f"Error: {e}"
#====================================================================================================
async def scrape_all_pages(base_url, max_pages , source):
    tasks = []
    async with aiohttp.ClientSession(headers={'User-Agent': 'Mozilla/5.0'}) as session:
        for page in range(max_pages):
            if page == 0:
                url = base_url
            else:
                url = f"{base_url}?pageno={page+1}"
            tasks.append(scrape_single_page(url , session,source))
            if page < max_pages-1:
                    await asyncio.sleep(2)
        result = await asyncio.gather(*tasks)
        jobs = []
        for page in result:
            for job in page:
                jobs.append(job)
        save_to_database(jobs)
        return jobs
    
if __name__ == '__main__':
    base_url = "https://www.reed.co.uk/jobs/junior-python-developer-jobs-in-london"
    headers = {'User-Agent': 'Mozilla/5.0'}
    before = time.time()
    test = asyncio.run(scrape_all_pages(base_url , 1 , source = 'Reed' ))
    print(f"Time spent:{time.time() - before}")
    save_all_database_to_file()
        
    

