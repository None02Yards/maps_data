import osmnx as ox
import pandas as pd

def fetch_osm_places(city_name, amenity, output_path):
    tags = {'amenity': amenity}
    places = ox.geometries_from_place(city_name, tags)
    df = places[['name', 'geometry']].reset_index()
    df.to_csv(output_path, index=False)
    print(f"✅ Saved {len(df)} rows to {output_path}")
    return df
