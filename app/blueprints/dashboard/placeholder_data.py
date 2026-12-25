"""Phase 1 placeholder data for the Mana Illu home dashboard.

In later phases, these structures will be replaced by SQLAlchemy database queries
and live integrations (weather API, ESP32 sensors, shared lists).
"""

from datetime import datetime


def get_time_greeting(hour: int) -> dict[str, str]:
    """Return a time-of-day Telugu and English greeting."""
    if 5 <= hour < 12:
        return {
            "telugu": "శుభోదయం",
            "transliteration": "Shubhodayam",
            "english": "Good Morning",
            "subtitle": "నమస్కారం • Wishing our home a calm, bright morning.",
        }
    if 12 <= hour < 17:
        return {
            "telugu": "శుభ మధ్యాహ్నం",
            "transliteration": "Shubha Madhyahnam",
            "english": "Good Afternoon",
            "subtitle": "నమస్కారం • Hope everyone is having a warm afternoon.",
        }
    if 17 <= hour < 21:
        return {
            "telugu": "శుభ సాయంత్రం",
            "transliteration": "Shubha Sayantram",
            "english": "Good Evening",
            "subtitle": "నమస్కారం • Time to wind down together at home.",
        }
    return {
        "telugu": "శుభ రాత్రి",
        "transliteration": "Shubha Ratri",
        "english": "Good Night",
        "subtitle": "నమస్కారం • Peaceful rest for the whole family.",
    }


def get_dashboard_context() -> dict:
    """Build placeholder data context for the Phase 1 dashboard."""
    now = datetime.now()

    return {
        "now": now,
        "greeting": get_time_greeting(now.hour),
        "weather": {
            "location": "Home • Hyderabad",
            "location_te": "ఇల్లు • హైదరాబాద్",
            "temperature": "26°C",
            "feels_like": "25°C",
            "condition": "Clear & Pleasant",
            "condition_te": "ఆహ్లాదకరమైన వాతావరణం",
            "humidity": "52%",
            "breeze": "11 km/h NE",
            "icon": "sun",
        },
        "quote": {
            "telugu": "ఇల్లే స్వర్గం — ప్రేమ, సహనం ఉన్నచోట ప్రశాంతత ఉంటుంది.",
            "english": "Home is sanctuary — where love and patience live, peace follows naturally.",
            "attribution": "Daily Family Thought • నేటి మంచి మాట",
        },
        "schedule": [
            {
                "time": "07:00 AM",
                "title": "Morning Puja & Filter Coffee",
                "title_te": "ఉదయం పూజ మరియు కాఫీ",
                "tag": "Routine",
                "person": "Family",
            },
            {
                "time": "09:15 AM",
                "title": "School & Work Start",
                "title_te": "పాఠశాల & ఆఫీస్ సమయం",
                "tag": "Weekday",
                "person": "All",
            },
            {
                "time": "05:30 PM",
                "title": "Evening Walk & Fresh Milk Pickup",
                "title_te": "సాయంత్రం నడక & పాలు",
                "tag": "Errand",
                "person": "Nanna",
            },
            {
                "time": "08:00 PM",
                "title": "Family Dinner Together",
                "title_te": "కుటుంబ విందు",
                "tag": "Home",
                "person": "Everyone",
            },
        ],
        "tasks": [
            {
                "id": "task-1",
                "title": "Water verandah & tulsi plants",
                "title_te": "తులసి మొక్కలకు నీరు పోయడం",
                "assignee": "Amma",
                "priority": "Morning",
                "done": True,
            },
            {
                "id": "task-2",
                "title": "Soak rice & urad dal for dosa batter",
                "title_te": "దోసె పిండి కోసం బియ్యం నానబెట్టడం",
                "assignee": "Kitchen",
                "priority": "Afternoon",
                "done": False,
            },
            {
                "id": "task-3",
                "title": "Refill copper water matka",
                "title_te": "రాగి బిందెలో నీరు నింపడం",
                "assignee": "Shared",
                "priority": "Today",
                "done": False,
            },
            {
                "id": "task-4",
                "title": "Check balcony clothes before evening dew",
                "title_te": "బట్టలు తీయడం",
                "assignee": "Varsha",
                "priority": "5:00 PM",
                "done": False,
            },
        ],
        "groceries": [
            {"name": "Fresh Curry Leaves & Coriander", "name_te": "కరివేపాకు & కొత్తిమీర", "qty": "2 bunches", "urgent": True},
            {"name": "Farm Milk & Curd", "name_te": "పాలు & పెరుగు", "qty": "2 L + 500 g", "urgent": True},
            {"name": "Toor Dal (Kandi Pappu)", "name_te": "కందిపప్పు", "qty": "2 kg", "urgent": False},
            {"name": "Cow Ghee", "name_te": "నెయ్యి", "qty": "500 ml", "urgent": False},
            {"name": "Yelakki Bananas", "name_te": "అరటిపండ్లు", "qty": "1 dozen", "urgent": False},
        ],
        "announcements": [
            {
                "title": "Sunday Family Lunch",
                "title_te": "ఆదివారం కుటుంబ భోజనం",
                "message": "Attaya & Mavayya are visiting at 12:30 PM. Let's plan Gongura Pachadi and Pulihora.",
                "author": "Amma",
                "posted": "Today, 8:30 AM",
                "tone": "warm",
            },
            {
                "title": "Electricity Bill Reminder",
                "title_te": "కరెంట్ బిల్లు గమనిక",
                "message": "Monthly BESCOM/TSSPDCL bill is due on the 28th. Auto-pay confirmation pending.",
                "author": "Nanna",
                "posted": "Yesterday",
                "tone": "olive",
            },
        ],
        "rooms": [
            {
                "name": "Living Room",
                "name_te": "హాల్",
                "status": "Active",
                "temp": "25°C",
                "devices": "Fan: Level 2 • Warm Lamp On",
                "occupancy": "Display Always On",
                "accent": "terracotta",
            },
            {
                "name": "Kitchen",
                "name_te": "వంటగది",
                "status": "Quiet",
                "temp": "27°C",
                "devices": "Exhaust Off • RO Ready",
                "occupancy": "Standby",
                "accent": "olive",
            },
            {
                "name": "Master Bedroom",
                "name_te": "పడకగది",
                "status": "Eco",
                "temp": "24°C",
                "devices": "AC Off • Curtains Open",
                "occupancy": "Unoccupied",
                "accent": "earth",
            },
            {
                "name": "Puja & Verandah",
                "name_te": "పూజ గది",
                "status": "Calm",
                "temp": "24°C",
                "devices": "Diya Lit • Window Vent",
                "occupancy": "Fresh Air",
                "accent": "ochre",
            },
        ],
    }
