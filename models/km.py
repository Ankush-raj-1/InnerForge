import re
import difflib

ALIASES = {
    "earphones": "Earbuds", "tws": "Earbuds", "headphones": "Headphone",
    "pc": "Computer", "desktop": "Computer", "cpu": "Computer",
    "dslr": "Camera", "mirrorless": "Camera", "mobile": "Smartphone", "phone": "Smartphone",
    "wristwatch": "Watch", "smartwatch": "Watch", "notebook": "Laptop",
    "engine": "Internal Combustion Engine", "car engine": "Internal Combustion Engine", "ic engine": "Internal Combustion Engine",
    "ev battery": "Electric Vehicle Battery Pack", "ev": "Electric Vehicle Battery Pack", "car battery": "Electric Vehicle Battery Pack",
    "brake": "Car Disc Brake System", "disc brake": "Car Disc Brake System", "brakes": "Car Disc Brake System",
    "tire": "Car Tire", "tyre": "Car Tire", "wheel": "Car Tire",
    "alternator": "Car Alternator", "car alternator": "Car Alternator",
    "tv": "Smart TV", "television": "Smart TV", "led tv": "Smart TV",
    "microwave": "Microwave Oven", "oven": "Microwave Oven",
    "fridge": "Refrigerator", "freezer": "Refrigerator",
    "ac": "Split Air Conditioner", "air conditioner": "Split Air Conditioner",
    "router": "Wi-Fi Router", "wifi": "Wi-Fi Router", "modem": "Wi-Fi Router",
    "powerbank": "Power Bank", "portable charger": "Power Bank",
    "speaker": "Bluetooth Speaker", "bt speaker": "Bluetooth Speaker",
    "bulb": "LED Bulb", "led": "LED Bulb", "light bulb": "LED Bulb",
    "kettle": "Electric Kettle", "washer": "Washing Machine",
    "car": "Sports Car", "sports car": "Sports Car", "supercar": "Sports Car",
    "bike": "Superbike (Motorcycle)", "motorcycle": "Superbike (Motorcycle)", "superbike": "Superbike (Motorcycle)",
    "v8": "V8 Engine", "v8 engine": "V8 Engine", "turbo": "Turbocharger", "turbocharger": "Turbocharger",
    "jet": "Jet Engine (Turbofan)", "jet engine": "Jet Engine (Turbofan)", "turbofan": "Jet Engine (Turbofan)",
    "electric car": "Electric Car", "tesla": "Electric Car", "drone": "Quadcopter Drone", "quadcopter": "Quadcopter Drone",
    "3d printer": "3D Printer", "printer": "3D Printer",
    "fighter": "Fighter Jet", "fighter jet": "Fighter Jet", "f22": "Fighter Jet", "rafale": "Fighter Jet",
    "helicopter": "Helicopter", "chopper": "Helicopter", "heli": "Helicopter",
    "plane": "Commercial Airliner", "airplane": "Commercial Airliner", "airliner": "Commercial Airliner", "boeing": "Commercial Airliner",
    "tank": "Main Battle Tank", "battle tank": "Main Battle Tank", "military tank": "Main Battle Tank",
    "radar": "Military Radar System", "military radar": "Military Radar System",
    "submarine": "Submarine", "sub": "Submarine",
    "robot": "Industrial Robot Arm", "robot arm": "Industrial Robot Arm",
    "wind turbine": "Wind Turbine", "turbine": "Wind Turbine",
    "excavator": "Hydraulic Excavator", "jcb": "Hydraulic Excavator", "digger": "Hydraulic Excavator",
    "gearbox": "Manual Gearbox (Transmission)", "transmission": "Manual Gearbox (Transmission)",
    "f1": "Formula 1 Race Car", "formula 1": "Formula 1 Race Car", "race car": "Formula 1 Race Car",
    "truck": "Diesel Semi-Truck", "semi truck": "Diesel Semi-Truck",
    "console": "Gaming Console", "ps5": "Gaming Console", "xbox": "Gaming Console",
    "vr": "VR Headset", "vr headset": "VR Headset",
    "solar": "Solar Panel", "solar panel": "Solar Panel"
}

def clean_query(raw_query: str):
    if raw_query is None:
        return None, "Search query cannot be empty."
    cleaned = re.sub(r"\s+", " ", raw_query.strip())
    if not cleaned:
        return None, "Search query cannot be empty."
    if len(cleaned) > 120:
        return None, "Search query is too long (maximum 120 characters)."
    return cleaned, None

def match_object(cleaned_query: str, objects: list):
    q_low = cleaned_query.lower()

    if q_low in ALIASES:
        target = ALIASES[q_low].lower()
        for item in objects:
            if item["object_name"].lower() == target:
                return item

    for item in objects:
        if item["object_name"].lower() == q_low:
            return item

    substring_hits = [
        item for item in objects
        if q_low in item["object_name"].lower() or q_low in item["category"].lower()
    ]
    if substring_hits:
        return substring_hits[0]

    names = [item["object_name"].lower() for item in objects]
    close = difflib.get_close_matches(q_low, names, n=1, cutoff=0.55)
    if close:
        for item in objects:
            if item["object_name"].lower() == close[0]:
                return item

    return None