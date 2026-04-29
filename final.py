# This code will answer the question "How has New York Times coverage of “clean energy” changed from 2022–2025, and which sections (e.g., Science, Business, Politics, Technology, etc.) have shown the largest growth in reporting on the topic?"
import requests
import pandas as pd
import time
from collections import Counter, defaultdict

API_KEY = 'nimnAqTr8ebSG5HueIWKUgitNRdRWkwA06AI3vU9vOnYvPwo'
SEARCH_TERM = 'clean energy'
START_YEAR = 2022
END_YEAR = 2025
BASE_URL = 'https://api.nytimes.com/svc/search/v2/articlesearch.json'
#This lists out all the relevant information the code will use later to extract data from the NYT API

Sleep_Time = 15

Output_File = 'nyt_clean_energy_2022_2025.csv'
#This will set the sleep time in accordance with NYT API rate limits and the output file name

def fetch_articles(year, search_term, api_key):
    begin_date = f'{year}0101'
    end_date = f'{year}1231'
    
    all_articles = []
    page = 0
    while True:
        params = {
            'q': search_term,
            'begin_date': begin_date,
            'end_date': end_date,
            'page': page,
            'api-key': api_key
        }
#This will define the parameters for the API request, including the search term and date range
        response = requests.get(BASE_URL, params=params)
        
        if response.status_code != 200:
            print(f'Error: {response.status_code}')
            break
#This will stop the code if an error occurs during the API request and print the error code aiding in debugging
        data = response.json()
        articles = data.get('response', {}).get('docs', [])
        if not articles:
            break
        all_articles.extend(articles)

        if len(articles) < 10:
            break
#This will help to check if there are no more articles to fetch and break the loop accordingly
        page += 1
        print(f'Fetched page {page} for year {year}: sleeping for {Sleep_Time} seconds based on NYT reccommendations.')
        time.sleep(Sleep_Time)

    print(f'Total articles fetched for {year}: {len(all_articles)}')
    return all_articles
#This will print the total number of articles fetched for each year saving that information for later

def main():
    section_count_by_year = defaultdict(Counter)

    for year in range(START_YEAR, END_YEAR + 1):
        articles = fetch_articles(year, SEARCH_TERM, API_KEY)

        yearly_counts = Counter()
        for article in articles:
            section_name = article.get('section_name') or 'Unknown'
            yearly_counts[section_name] += 1
#This will count the number of articles per section for each year and use Unknown for articles without a section name

        for section, count in yearly_counts.items():
            section_count_by_year[section][year] = count

    rows = []
    for section, year_counts in section_count_by_year.items():
        row = {'Section_name': section}
        for y in range(START_YEAR, END_YEAR + 1):
            row[f'Count_{y}'] = year_counts.get(y, 0)
        rows.append(row)
#This will store the counts in a structured format for later conversion to a DataFrame and set them into rows

    df = pd.DataFrame(rows)

    delta_column_name = f'Delta_{START_YEAR}_{END_YEAR}'
    df[delta_column_name] = df[f'Count_{END_YEAR}'] - df[f'Count_{START_YEAR}']
#This will set up columns for the DataFrame to show the change in article counts from 2022 to 2025 

    total_row = {'Section_name': 'Total'}
    for y in range(START_YEAR, END_YEAR + 1):
        total_row[f'Count_{y}'] = int(df[f'Count_{y}'].sum())
    total_row[delta_column_name] = total_row[f'Count_{END_YEAR}'] - total_row[f'Count_{START_YEAR}']
    df = pd.concat([df, pd.DataFrame([total_row])], ignore_index=True)
#This will add a total row to the DataFrame summing up all sections for each year and the delta

    df.to_csv(Output_File, index=False)
    print(f'Data saved to {Output_File}')
#This will save the DataFrame to a CSV file and print a confirmation message
if __name__ == '__main__':
    main()
