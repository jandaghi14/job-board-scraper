import sqlite3
from datetime import datetime
import json

DB_Name = 'main_database.db'
def get_connection():
    return sqlite3.connect(DB_Name)

def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS jobs (
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       title TEXT,
                       company TEXT,
                       location TEXT,
                       salary TEXT,
                       url TEXT UNIQUE,
                       scraped_at TEXT,
                       posted_date TEXT,
                       source TEXT,
                       description TEXT 
                   )
                   """)
    conn.commit()
    conn.close()
create_table()
def save_to_database(jobs):
    conn= get_connection()
    cursor = conn.cursor()
    for job in jobs:
        timestamp = datetime.now().strftime("%d/%m/%Y, %H:%M:%S")
        cursor.execute("""
                    INSERT OR IGNORE INTO jobs  (title , company , location, salary, url,scraped_at, posted_date, source, description)
                    VALUES(?,?,?,?,?,?,?,?,?)
                    """,(job['title'],job['company'],job['location'],job['salary'],job['url'],timestamp,job['posted_date'], job['source'], job['description']))
    conn.commit()
    conn.close()

def get_all_database():
    conn= get_connection()
    cursor = conn.cursor()
    result=cursor.execute("""
                   SELECT * FROM jobs
                   """).fetchall()
    conn.close()
    return result

def save_all_database_to_file(filename = f"Output-{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.json"):
    test = []
    result = get_all_database()
    for job in result:
        test.append({
            'database_id' : job[0],
            'title' : job[1],
            'company' : job[2],
            'location' : job[3],
            'salary' : job[4],
            'url' : job[5],
            'timestamp' : job[6],
            'posted_date' : job[7],
            'source' : job[8],
            'description': job[9]
        })
    with open(filename , "w",encoding='utf-8') as file:
        json.dump(test, file, indent=4, ensure_ascii=False)
        print('successfully save in JSON!!!')

    
if __name__ == '__main__':
    print(get_all_database())