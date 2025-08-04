import folium
import pandas as pd
from branca.element import Template, MacroElement
from folium.plugins import MarkerCluster

def sentiment_color(score):
    if pd.isna(score):
        return 'gray'
    elif score > 0.2:
        return 'green'
    elif score < -0.2:
        return 'red'
    else:
        return 'orange'

def visualize_map(google_csv, osm_csv, output_html='map.html'):
    m = folium.Map(location=[30.0444, 31.2357], zoom_start=13)

    # Google markers with sentiment coloring
    google_df = pd.read_csv(google_csv)
    cluster = MarkerCluster(name='Google Places').add_to(m)

    for _, row in google_df.iterrows():
        if pd.notna(row['Latitude']) and pd.notna(row['Longitude']):
            color = sentiment_color(row.get('Avg Sentiment', None))
            popup_html = f"""
            <b>{row['Name']}</b><br>
            {row.get('Phone', '')}<br>
            {row.get('Hours', '')}<br>
            <i>{row.get('Review', '')[:200]}</i><br>
            Sentiment: {round(row.get('Avg Sentiment', 0), 2)}
            """

            folium.Marker(
                location=[row['Latitude'], row['Longitude']],
                popup=popup_html,
                icon=folium.Icon(color=color)
            ).add_to(cluster)

    # OSM data
    osm_df = pd.read_csv(osm_csv)
    for _, row in osm_df.iterrows():
        geom = row['geometry']
        if isinstance(geom, str) and 'POINT' in geom:
            lng, lat = map(float, geom.strip('POINT ()').split())
            folium.CircleMarker(
                location=[lat, lng],
                radius=5,
                color='blue',
                fill=True,
                fill_color='blue',
                popup=row.get('name', 'Unnamed'),
                tooltip='OSM'
            ).add_to(m)

    folium.LayerControl().add_to(m)

    # Legend for sentiment colors
    legend_html = """
    {% macro html() %}
    <div style="
        position: fixed;
        bottom: 40px;
        left: 40px;
        width: 220px;
        height: 170px;
        background-color: white;
        border: 2px solid grey;
        border-radius: 8px;
        padding: 10px;
        font-size: 14px;
        box-shadow: 2px 2px 6px rgba(0,0,0,0.3);
        z-index:9999;
    ">
        <b>Legend</b><br>
        <i class="fa fa-map-marker" style="color:green"></i> Positive Sentiment<br>
        <i class="fa fa-map-marker" style="color:orange"></i> Neutral Sentiment<br>
        <i class="fa fa-map-marker" style="color:red"></i> Negative Sentiment<br>
        <i class="fa fa-map-marker" style="color:blue"></i> OSM Place<br>
    </div>
    {% endmacro %}
    """
    legend = MacroElement()
    legend._template = Template(legend_html)
    m.get_root().add_child(legend)

    m.save(output_html)