import pytest
from bs4 import BeautifulSoup
from scraper import parse_job_card_basic, fetch_job_description, fetch_with_retry
from aioresponses import aioresponses
import aiohttp
from aiohttp import ClientError

def test_parse_job_card_basic_valid():
    """Test parsing a complete job card"""
    html = '''
    <article class="card job-card_jobCard__MkcJD">
        <h2 class="job-card_jobResultHeading__title__IQ8iT">
            <a href="/jobs/python-developer/12345">Python Developer</a>
        </h2>
        <a class="job-card_profileUrl__fRi56 gtmJobListingPostedBy">Tech Corp</a>
        <ul>
            <li class="job-card_jobMetadata__item___QNud list-group-item">£50,000</li>
            <li class="job-card_jobMetadata__item___QNud list-group-item">London</li>
        </ul>
        <div class="job-card_jobResultHeading__postedBy__sK_25">2 days ago by Tech Corp</div>
    </article>
    '''
    card = BeautifulSoup(html, 'lxml').find('article')
    result = parse_job_card_basic(card, 'Reed')
    
    assert result['title'].strip() == 'Python Developer'
    assert result['company'] == 'Tech Corp'
    assert result['salary'] == '£50,000'
    assert result['location'] == 'London'
    assert result['url'] == 'https://www.reed.co.uk/jobs/python-developer/12345'
    assert result['posted_date'] == '2 days ago'
    assert result['source'] == 'Reed'


@pytest.mark.asyncio
async def test_fetch_job_description_success():
    """Test fetching job description successfully"""
    fake_html = '''
    <html>
        <div class="description">
            This is a Python developer role requiring 3 years experience.
        </div>
    </html>
    '''
    with aioresponses() as mock:
        mock.get('https://www.reed.co.uk/jobs/test123' , body= fake_html , status = 200)
        async with aiohttp.ClientSession() as session:
            response = await fetch_job_description('https://www.reed.co.uk/jobs/test123' , session)
            assert 'Python developer' in response
            assert '3 years experience' in response


@pytest.mark.asyncio
async def test_fetch_job_description_bad_status():
    with aioresponses() as mock:
        mock.get('https://www.reed.co.uk/jobs/test123'  , status = 404)
        async with aiohttp.ClientSession() as session:
            response = await fetch_job_description('https://www.reed.co.uk/jobs/test123' , session)
            assert 'Error:' in response 
    

@pytest.mark.asyncio
async def test_fetch_job_description_no_description():
    with aioresponses() as mock:
        mock.get('https://www.reed.co.uk/jobs/test123'  , status = 200)
        async with aiohttp.ClientSession() as session:
            response = await fetch_job_description('https://www.reed.co.uk/jobs/test123' , session)
            assert response == 'No description found' 

@pytest.mark.asyncio
async def test_fetch_with_retry_success():
    with aioresponses() as mock:
        fake_html = '<html><body>Test content</body></html>'
        mock.get('https://www.example.com' , body = fake_html , status = 200)
        async with aiohttp.ClientSession() as session:
            response = await fetch_with_retry('https://www.example.com', session)
            assert 'Test content' in response

@pytest.mark.asyncio
async def test_fetch_with_retry_retries_then_succeeds():
    fake_html = '<html><body>Success after retry</body></html>'
    with aioresponses() as mock:
        mock.get('https://example.com/test', exception=ClientError('Connection failed'))
        mock.get('https://example.com/test', exception=ClientError('Connection failed'))
        mock.get('https://example.com/test', body = fake_html, status= 200)
        async with aiohttp.ClientSession() as session:
            response = await fetch_with_retry('https://example.com/test', session)
            assert 'Success after retry' in response
        
