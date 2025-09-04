import pandas as pd
import requests
import h3
import time
import folium
from tqdm import tqdm  

GOOGLE_API_KEY = "PASTE-GOOGLE_GEOCODE-API-KEY-HERE"
INPUT_FILE = "input_pincodes.csv"
OUTPUT_FILE = "pincode_with_h3.csv"
MAP_FILE = "h3_map.html"
RESOLUTION = 8                              
RATE_LIMIT_DELAY = 0.1                      
MAX_PINCODES = None                         
CUSTOM_PINCODES = []                        

def get_bounds_from_google(pincode, api_key):
    url = f"https://maps.googleapis.com/maps/api/geocode/json?address={pincode}&region=in&key={api_key}"
    response = requests.get(url)
    data = response.json()

    if data['status'] == 'OK':
        result = data['results'][0]
        geometry = result['geometry']
        bounds = geometry.get('bounds') or geometry.get('viewport')
        if bounds:
            ne = bounds['northeast']
            sw = bounds['southwest']
            return sw['lat'], sw['lng'], ne['lat'], ne['lng'], geometry['location']['lat'], geometry['location']['lng']

    print(f"[WARN] Failed to get bounds for pincode {pincode} — {data['status']}")
    return None, None, None, None, None, None

def get_rectangle_polygon(sw_lat, sw_lng, ne_lat, ne_lng):
    coords = [
        (sw_lng, sw_lat),
        (sw_lng, ne_lat),
        (ne_lng, ne_lat),
        (ne_lng, sw_lat),
        (sw_lng, sw_lat)
    ]
    return {
        "type": "Polygon",
        "coordinates": [coords]
    }

def process_pincodes_with_bounds():
    if CUSTOM_PINCODES:
        pincodes = pd.DataFrame({"pincode": CUSTOM_PINCODES})
    else:
        pincodes = pd.read_csv(INPUT_FILE, dtype=str)
        if MAX_PINCODES:
            pincodes = pincodes.head(MAX_PINCODES)

    results = []

    for _, row in tqdm(pincodes.iterrows(), total=len(pincodes), desc="Processing Pincodes"):
        pincode = row['pincode']
        sw_lat, sw_lng, ne_lat, ne_lng, center_lat, center_lng = get_bounds_from_google(pincode, GOOGLE_API_KEY)

        if None in [sw_lat, sw_lng, ne_lat, ne_lng]:
            results.append({
                "pincode": pincode,
                "latitude": None,
                "longitude": None,
                "h3": None,
                "pincode_lat": None,
                "pincode_lon": None
            })
            continue

        polygon = get_rectangle_polygon(sw_lat, sw_lng, ne_lat, ne_lng)
        h3_cells = list(h3.polyfill_geojson(polygon, RESOLUTION))

        for h3_code in h3_cells:
            hex_lat, hex_lng = h3.h3_to_geo(h3_code)
            results.append({
                "pincode": pincode,
                "latitude": hex_lat,
                "longitude": hex_lng,
                "h3": h3_code,
                "pincode_lat": center_lat,
                "pincode_lon": center_lng
            })

        time.sleep(RATE_LIMIT_DELAY)

    out_df = pd.DataFrame(results)
    out_df.to_csv(OUTPUT_FILE, index=False)
    print(f"[DONE] Processed {len(out_df)} H3 cells. Saved to {OUTPUT_FILE}")
    return out_df

def visualize_h3_hexes(df, output_html=MAP_FILE):
    df = df.dropna(subset=["latitude", "longitude", "h3"])
    if df.empty:
        print("[WARN] No data to visualize.")
        return

    lat_center = df["pincode_lat"].iloc[0]
    lon_center = df["pincode_lon"].iloc[0]
    fmap = folium.Map(location=[lat_center, lon_center], zoom_start=13)

    for _, row in df.iterrows():
        boundary = h3.h3_to_geo_boundary(row["h3"])
        folium.Polygon(
            locations=boundary,
            color="red",
            weight=1,
            fill=True,
            fill_opacity=0.3,
            popup=f"Pincode: {row['pincode']}\nH3: {row['h3']}"
        ).add_to(fmap)

    fmap.save(output_html)
    print(f"[DONE] Map saved to {output_html}")

def main():
    df = process_pincodes_with_bounds()
    visualize_h3_hexes(df)

if __name__ == "__main__":
    main()
