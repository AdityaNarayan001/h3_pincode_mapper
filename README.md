# H3 Pincode Project

HexaPin is a Python tool that converts Indian pincodes into H3 hexagon indices (Uber’s hexagonal spatial index). Using the Google Geocoding API, it fetches the bounding box of a pincode, fills it with H3 cells at a chosen resolution, and allows you to quickly check if any latitude-longitude point falls within that pincode zone.

It also provides a visualization feature using Folium to render all H3 hexagons for a given pincode, making spatial data analysis and geospatial queries easy and intuitive.

![screenshot](asset/screenshot.png)

## Features

- Fetch latitude-longitude bounding boxes for pincodes using Google Geocoding API
- Generate H3 hex indices for pincode areas
- Output a CSV mapping pincodes to H3 cells with coordinates
- Visualize H3 hexagons on an interactive map
- Configurable H3 resolution and rate limits

## Use Case

- Reverse geocoding: Determine which pincode a location belongs to
- Spatial analytics: Aggregate location-based data efficiently using H3
- Delivery/logistics optimization
- GIS mapping and visualization

## Technologies Used

- Python
- H3 library
- Pandas
- Folium
- Requests
- tqdm

## Setup and Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/h3-pincode.git
   cd h3-pincode
   ```

2. **Create a virtual environment and activate it:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

## License

This project is licensed under the MIT License - see the LICENSE.md file for details.

## Contact

For any queries, please open an issue in the GitHub repository.
