import argparse
import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from google_places import fetch_google_places
from osm_places import fetch_osm_places
from visualize import visualize_map
import pandas as pd
import googlemaps
from utils import clean_old_outputs
from utils import export_summary


load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

def log_search(city, place_type, source):
    with open("data/search_history.txt", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat()} | {city} | {place_type} | {source}\n")

def get_city_coordinates(api_key, city_name):
    try:
        gmaps = googlemaps.Client(key=api_key)
        results = gmaps.geocode(city_name)
        if results:
            location = results[0]['geometry']['location']
            return (location['lat'], location['lng'])
        else:
            print(f"❌ No geocoding result found for '{city_name}'")
    except Exception as e:
        print(f"❌ Geocoding error: {e}")
    return None


def summarize_places(csv_path):
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"⚠️ Could not read file for summary: {e}")
        return

    print(f"\n📊 Summary for {csv_path}")
    
    if 'Rating' in df.columns and not df['Rating'].isnull().all():
        rating_df = df.dropna(subset=['Rating'])
        print(f"Total Places: {len(rating_df)}")
        print("Average Rating:", round(rating_df['Rating'].mean(), 2))
        print("Top 5 by Rating:")
        print(rating_df.sort_values(by='Rating', ascending=False)[['Name', 'Rating']].head(5))

    if 'Avg Sentiment' in df.columns and not df['Avg Sentiment'].isnull().all():
        sentiments = df['Avg Sentiment'].dropna()
        print("Average Sentiment:", round(sentiments.mean(), 2))
        print("Sentiment Distribution:")
        print(sentiments.describe())


    
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="City place extractor")
    parser.add_argument('--city', type=str, help='City name (e.g., Cairo)')
    parser.add_argument('--type', type=str, help='Place type (e.g., restaurant, cafe)')
    parser.add_argument('--source', choices=['google', 'osm', 'both'], default='both')
    parser.add_argument('--summary', action='store_true', help='Print summary stats')
    args = parser.parse_args()

    # Interactive mode fallback
    if not args.city:
        args.city = input("Enter city name (e.g., Cairo): ").strip()

    if not args.type:
        args.type = input("Enter place type (e.g., restaurant): ").strip()

    city = args.city
    place_type = args.type.lower()
    source = args.source.lower()

    city_coords = get_city_coordinates(API_KEY, city)
if not city_coords:
    print(f"❌ Could not determine coordinates for '{city}'.")
    sys.exit(1)


    # Logging search
    os.makedirs("data", exist_ok=True)
    clean_old_outputs("data", keep_last_n=3)
    log_search(city, place_type, source)

    # Timestamped output folder
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = f"data/output_{timestamp}"
    os.makedirs(output_dir, exist_ok=True)

    city_slug = city.replace(" ", "_").lower()
    gfile = os.path.join(output_dir, f"google_places_{city_slug}.csv")
    ofile = os.path.join(output_dir, f"osm_places_{city_slug}.csv")
    mapfile = os.path.join(output_dir, f"map_{city_slug}.html")

    # Fetch data
    if source in ['google', 'both']:
        if not API_KEY:
            print("❌ Google API key not found in .env")
            sys.exit(1)
        fetch_google_places(API_KEY, city_coords[city], place_type, gfile)

    if source in ['osm', 'both']:
        fetch_osm_places(city, place_type, ofile)

    if source == 'both':
        visualize_map(gfile, ofile, output_html=mapfile)

    if args.summary and os.path.exists(gfile):
        summarize_places(gfile)

if args.summary:
    summarize_places(gfile)
    export_summary(gfile, output_dir, fmt="md")  # or fmt="json"
