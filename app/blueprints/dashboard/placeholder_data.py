"""Phase 1 placeholder data for the Mana Illu home dashboard.

Telugu is structured as the primary household language with concise English
subtitles, formatted to fit a traditional Telugu newspaper & noticeboard feel.
"""

from datetime import datetime


def get_time_greeting(hour: int) -> dict[str, str]:
    """Return a time-of-day Telugu-primary greeting."""
    if 5 <= hour < 12:
        return {
            "telugu": "శుభోదయం",
            "english": "Good Morning • Shubhodayam",
            "subtitle": "నమస్కారం — మన ఇంటికి ప్రశాంతమైన, ఆనందకరమైన ఉదయం.",
            "subtitle_en": "Wishing our home a peaceful and bright morning.",
        }
    if 12 <= hour < 17:
        return {
            "telugu": "శుభ మధ్యాహ్నం",
            "english": "Good Afternoon • Shubha Madhyahnam",
            "subtitle": "నమస్కారం — మధ్యాహ్న భోజనం తర్వాత కాసేపు విశ్రాంతి.",
            "subtitle_en": "Hope everyone is having a restful afternoon.",
        }
    if 17 <= hour < 21:
        return {
            "telugu": "శుభ సాయంత్రం",
            "english": "Good Evening • Shubha Sayantram",
            "subtitle": "నమస్కారం — సంధ్యా దీపం, టీ వేళ అందరం కలుద్దాం.",
            "subtitle_en": "Evening lamp and family tea time at home.",
        }
    return {
        "telugu": "శుభ రాత్రి",
        "english": "Good Night • Shubha Ratri",
        "subtitle": "నమస్కారం — ఇంటి వారందరికీ ప్రశాంతమైన నిద్ర.",
        "subtitle_en": "Wishing everyone a quiet, restful night.",
    }


def get_dashboard_context() -> dict:
    """Build placeholder data context for the Phase 1 dashboard."""
    now = datetime.now()

    return {
        "now": now,
        "greeting": get_time_greeting(now.hour),
        "weather": {
            "location_te": "హైదరాబాద్ • ఇల్లు",
            "location_en": "Hyderabad • Home Verandah",
            "temperature": "26°C",
            "feels_like": "25°C",
            "condition_te": "ఆహ్లాదకరమైన ఎండ & గాలి",
            "condition_en": "Clear & Pleasant Breeze",
            "humidity": "52%",
            "breeze": "11 km/h NE",
        },
        "quote": {
            "telugu": "ఇల్లే స్వర్గం — ప్రేమ, సహనం ఉన్నచోట నిత్యం శాంతి నెలకొంటుంది.",
            "english": "Home is sanctuary — where love and patience abide, peace endures.",
            "attribution_te": "నేటి మంచి మాట",
            "attribution_en": "Daily Household Thought",
        },
        "schedule": [
            {
                "time": "07:00 AM",
                "title_te": "ఉదయం పూజ మరియు ఫిల్టర్ కాఫీ",
                "title_en": "Morning Puja & Filter Coffee",
                "meta_te": "కుటుంబం • నిత్యకృత్యం",
                "meta_en": "Family Routine",
            },
            {
                "time": "09:15 AM",
                "title_te": "ఆఫీసు & చదువుల సమయం",
                "title_en": "Work & Study Start",
                "meta_te": "అందరూ • వారం రోజులు",
                "meta_en": "Weekday",
            },
            {
                "time": "05:30 PM",
                "title_te": "సాయంత్రం నడక & తాజా పాలు",
                "title_en": "Evening Walk & Milk Pickup",
                "meta_te": "నాన్న • బయటి పని",
                "meta_en": "Nanna",
            },
            {
                "time": "08:00 PM",
                "title_te": "అందరం కలిసి రాత్రి భోజనం",
                "title_en": "Family Dinner Together",
                "meta_te": "ఇల్లు • అందరూ",
                "meta_en": "Everyone",
            },
        ],
        "tasks": [
            {
                "id": "task-1",
                "title_te": "తులసి కోట & వరండా మొక్కలకు నీరు పోయడం",
                "title_en": "Water tulsi & verandah plants",
                "assignee_te": "అమ్మ",
                "assignee_en": "Amma",
                "priority_te": "ఉదయం",
                "done": True,
            },
            {
                "id": "task-2",
                "title_te": "దోసె పిండి కోసం బియ్యం, మినప్పప్పు నానబెట్టడం",
                "title_en": "Soak rice & urad dal for dosa batter",
                "assignee_te": "వంటగది",
                "assignee_en": "Kitchen",
                "priority_te": "మధ్యాహ్నం",
                "done": False,
            },
            {
                "id": "task-3",
                "title_te": "రాగి బిందెలో త్రాగునీరు నింపడం",
                "title_en": "Refill copper water pot",
                "assignee_te": "అందరూ",
                "assignee_en": "Shared",
                "priority_te": "ఈరోజు",
                "done": False,
            },
            {
                "id": "task-4",
                "title_te": "మంచు పడకముందే మేడపై బట్టలు తీయడం",
                "title_en": "Fold terrace clothes before evening dew",
                "assignee_te": "వర్ష",
                "assignee_en": "Varsha",
                "priority_te": "సాయంత్రం 5:00",
                "done": False,
            },
        ],
        "groceries": [
            {
                "name_te": "తాజా కరివేపాకు & కొత్తిమీర",
                "name_en": "Fresh Curry Leaves & Coriander",
                "qty": "2 కట్టలు",
                "urgent": True,
            },
            {
                "name_te": "పాలు & గడ్డ పెరుగు",
                "name_en": "Farm Milk & Curd",
                "qty": "2 L + 500 g",
                "urgent": True,
            },
            {
                "name_te": "కందిపప్పు",
                "name_en": "Toor Dal",
                "qty": "2 kg",
                "urgent": False,
            },
            {
                "name_te": "ఆవు నెయ్యి",
                "name_en": "Cow Ghee",
                "qty": "500 ml",
                "urgent": False,
            },
            {
                "name_te": "యాలక్కాయ అరటిపండ్లు",
                "name_en": "Yelakki Bananas",
                "qty": "1 డజను",
                "urgent": False,
            },
        ],
        "announcements": [
            {
                "title_te": "ఆదివారం కుటుంబ విందు",
                "title_en": "Sunday Family Lunch",
                "message_te": "మధ్యాహ్నం 12:30కు అత్తయ్య, మావయ్య వస్తున్నారు. గోంగూర పచ్చడి, పులిహోర సిద్ధం చేద్దాం.",
                "message_en": "Attaya & Mavayya arriving at 12:30 PM — Gongura Pachadi & Pulihora planned.",
                "author": "అమ్మ • Amma",
                "posted": "ఈరోజు ఉదయం 8:30",
                "tone": "oxide",
            },
            {
                "title_te": "కరెంట్ బిల్లు గమనిక",
                "title_en": "Electricity Bill Reminder",
                "message_te": "నెలవారీ కరెంట్ బిల్లు 28వ తేదీ లోపు చెల్లించాలి. రసీదు సరిచూసుకోండి.",
                "message_en": "Monthly power bill is due by the 28th.",
                "author": "నాన్న • Nanna",
                "posted": "నిన్న • Yesterday",
                "tone": "coconut",
            },
        ],
        "rooms": [
            {
                "name_te": "హాల్ / వరండా",
                "name_en": "Living Room",
                "status_te": "క్రియాశీలం",
                "temp": "25°C",
                "devices_te": "ఫ్యాన్: 2వ వేగం • దీపం వెలుగుతోంది",
                "devices_en": "Fan Level 2 • Warm Lamp On",
                "accent": "oxide",
            },
            {
                "name_te": "వంటగది",
                "name_en": "Kitchen",
                "status_te": "నిశ్శబ్దం",
                "temp": "27°C",
                "devices_te": "ఎగ్జాస్ట్ ఆఫ్ • ఫిల్టర్ సిద్ధం",
                "devices_en": "Exhaust Off • Water Filter Ready",
                "accent": "coconut",
            },
            {
                "name_te": "పడకగది",
                "name_en": "Master Bedroom",
                "status_te": "పొదుపు",
                "temp": "24°C",
                "devices_te": "ఏసీ ఆఫ్ • కిటికీ తెరిచి ఉంది",
                "devices_en": "AC Off • Natural Breeze",
                "accent": "teak",
            },
            {
                "name_te": "పూజ గది",
                "name_en": "Puja Room",
                "status_te": "ప్రశాంతం",
                "temp": "24°C",
                "devices_te": "నిత్య దీపం • స్వచ్ఛమైన గాలి",
                "devices_en": "Diya Lit • Peaceful",
                "accent": "brass",
            },
        ],
    }
