"""The HOMEEASE product list (from the owner's notebook, Feb 2026) and its categories.

Used by `load_catalog` (creates missing items as drafts, safe on the live site) and by
`seed_demo` (dev only: also fills placeholder text and publishes). Names and taglines only
restate the notebook; real descriptions are written by the owner in the admin.
"""

# (slug, name, order)
CATEGORIES = [
    ("kitchen", "Kitchen", 1),
    ("laundry-cleaning", "Laundry & Cleaning", 2),
    ("water", "Water", 3),
    ("lighting-air", "Lighting & Air", 4),
    ("furniture-fittings", "Furniture & Fittings", 5),
    ("mobility", "Mobility", 6),
]

# Notebook order. Items 1-3 already exist as branded products.
PRODUCTS = [
    {
        "slug": "eco-anant-vastra",
        "name": "Eco Anant Vastra",
        "tagline": "Clothes washing system",
        "category": "laundry-cleaning",
    },
    {
        "slug": "eco-dish-mate",
        "name": "Eco Dish Mate",
        "tagline": "Dishwashing system",
        "category": "kitchen",
    },
    {
        "slug": "smart-water-systems",
        "name": "Smart Water Systems",
        "tagline": "Overhead water tank pump controller",
        "category": "water",
    },
    {
        "slug": "distant-water-heater",
        "name": "Distant Water Heater",
        "tagline": "For drinking warm water",
        "category": "water",
    },
    {
        "slug": "ir-sensor-water-tap",
        "name": "IR Sensor Water Tap",
        "tagline": "Infrared sensor-based water tap",
        "category": "water",
    },
    {
        "slug": "floor-cleaner",
        "name": "Floor Cleaner",
        "tagline": "For cleaning floors at home",
        "category": "laundry-cleaning",
    },
    {
        "slug": "kitchen-sink-waste-collector",
        "name": "Kitchen Sink Waste Collector",
        "tagline": "Collects waste at the kitchen sink",
        "category": "kitchen",
    },
    {
        "slug": "daylight-sensor-light",
        "name": "Daylight Sensor Light",
        "tagline": "Daylight-sensor-based balcony and street light",
        "category": "lighting-air",
    },
    {
        "slug": "emergency-light",
        "name": "Emergency Light",
        "tagline": "Emergency lighting for the home",
        "category": "lighting-air",
    },
    {
        "slug": "cupboards-and-beds",
        "name": "Cupboards and Beds",
        "tagline": "Home furniture",
        "category": "furniture-fittings",
    },
    {
        "slug": "kitchen-exhaust-fan",
        "name": "Kitchen Exhaust Fan",
        "tagline": "Exhaust fan for the kitchen",
        "category": "kitchen",
    },
    {
        "slug": "bathroom-exhaust-fan",
        "name": "Bathroom Exhaust Fan",
        "tagline": "Exhaust fan for the bathroom",
        "category": "lighting-air",
    },
    {
        "slug": "vegetable-slicer",
        "name": "Vegetable Slicer",
        "tagline": "For slicing vegetables",
        "category": "kitchen",
    },
    {
        "slug": "revolving-frying-tawa",
        "name": "Revolving Bowl / Tawa",
        "tagline": "Revolving bowl or tawa for frying",
        "category": "kitchen",
    },
    {
        "slug": "electric-bicycle",
        "name": "Electric Bicycle",
        "tagline": "Battery-assisted bicycle",
        "category": "mobility",
    },
    {
        "slug": "curtain-brackets",
        "name": "Curtain Brackets",
        "tagline": "Brackets for hanging curtains",
        "category": "furniture-fittings",
    },
    {
        "slug": "chapati-maker",
        "name": "Chapati Maker",
        "tagline": "For making chapatis",
        "category": "kitchen",
    },
    {
        "slug": "rainwater-harvesting",
        "name": "Rainwater Harvesting",
        "tagline": "Collect and store rainwater",
        "category": "water",
    },
    {
        "slug": "air-purifier-cooler",
        "name": "Air Purifier and Cooler",
        "tagline": "Air purifier with cooling",
        "category": "lighting-air",
    },
]

# Shown on the home page; the rest appear on the Products page only.
FEATURED_SLUGS = {"eco-anant-vastra", "eco-dish-mate", "smart-water-systems"}
