
import googlemaps
import time
from utils import save_to_csv
from textblob import TextBlob

def geocode_address(gmaps, address):
    try:
        geocode = gmaps.geocode(address)
        if geocode and 'geometry' in geocode[0]:
            loc = geocode[0]['geometry']['location']
            return loc['lat'], loc['lng']
    except Exception as e:
        print(f"❌ Geocode failed: {address} — {e}")
    return None, None

def fetch_google_places(api_key, city_coords, keyword, output_path):
    gmaps = googlemaps.Client(key=api_key)
    radius = 1500
    places, token = [], None

    print(f"📍 Searching for {keyword}s near {city_coords}...")

    while True:
        response = gmaps.places_nearby(
            location=city_coords,
            radius=radius,
            keyword=keyword,
            page_token=token
        )
        places += response['results']
        token = response.get('next_page_token')
        if not token:
            break
        time.sleep(2)

    rows = []
    all_reviews = []

    for p in places:
        name = p.get('name')
        address = p.get('vicinity')
        rating = p.get('rating')
        place_id = p.get('place_id')

        # Coordinates
        lat, lng = None, None
        if 'geometry' in p and 'location' in p['geometry']:
            lat = p['geometry']['location']['lat']
            lng = p['geometry']['location']['lng']
        else:
            lat, lng = geocode_address(gmaps, address)

        # Details
        phone, hours, avg_sentiment, first_review = "", "", None, ""
        try:
            details = gmaps.place(place_id=place_id)
            result = details.get('result', {})

            phone = result.get('formatted_phone_number', "")
            hours_list = result.get('opening_hours', {}).get('weekday_text', [])
            hours = "; ".join(hours_list)

            reviews = result.get("reviews", [])
            sentiment_scores = []

            for i, review in enumerate(reviews):
                text = review.get("text", "")
                author = review.get("author_name", "")
                time_desc = review.get("relative_time_description", "")
                sentiment = TextBlob(text).sentiment.polarity if text else None

                if i == 0:
                    first_review = text[:250]  # optional: shorten for popup

                all_reviews.append([
                    name, place_id, author, time_desc, text, sentiment
                ])

                if sentiment is not None:
                    sentiment_scores.append(sentiment)

            if sentiment_scores:
                avg_sentiment = sum(sentiment_scores) / len(sentiment_scores)

        except Exception as e:
            print(f"⚠️ Could not enrich details for {name}: {e}")

        rows.append([
            name, address, rating, place_id, lat, lng,
            phone, hours, avg_sentiment, first_review
        ])

    headers = [
        'Name', 'Address', 'Rating', 'Place ID', 'Latitude', 'Longitude',
        'Phone', 'Hours', 'Avg Sentiment', 'Review'
    ]
    save_to_csv(output_path, headers, rows)

    # Save review texts separately
    review_headers = ['Place Name', 'Place ID', 'Author', 'Time', 'Review Text', 'Sentiment']
    save_to_csv("data/google_reviews.csv", review_headers, all_reviews)

    return rows
