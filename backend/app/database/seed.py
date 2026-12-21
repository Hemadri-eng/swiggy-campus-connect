"""Seed script with verified Udaipur venues (clearly labelled demo menus/offers)
and NMIMS MPSTME Indore campus community data.

NOTE: Venue names, categories, cuisines, and addresses come from public web listings.
No fake hygiene ratings, fabricated customer ratings, or random photos are assigned.
Menu prices and student deals are explicitly labelled as prototype demo data.
"""
from datetime import datetime, timezone
import re
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.models import (
    College,
    Community,
    CommunityMembership,
    Comment,
    Event,
    EventCategory,
    EventParticipant,
    Like,
    Location,
    MenuItem,
    Notification,
    Post,
    Restaurant,
    RestaurantMenu,
    StudentDeal,
    StudentProfile,
    User,
)


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


UDAIPUR_VENUES = [
    {
        "name": "Natraj Dining Hall and Restaurant",
        "category": "Vegetarian Restaurant",
        "cuisines": ["Rajasthani", "Gujarati", "North Indian", "Vegetarian"],
        "address": "Near City Railway Station, Bapu Bazar, Udaipur, Rajasthan 313001",
        "area": "Bapu Bazar",
        "latitude": 24.5762,
        "longitude": 73.6947,
        "price_for_two": 450,
        "price_tier": "₹₹",
        "price_range_label": "₹400–₹500 for two (public listing estimate)",
        "is_veg_only": True,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": True,
        "description": "Long-standing pure vegetarian dining hall famous in Udaipur for traditional Rajasthani and Gujarati thalis including Dal Baati Churma.",
        "tags": ["budget", "vegetarian", "thali", "group-friendly", "student-popular"],
        "source": "Public web listing (Wanderlog / Udaipur dining guides)",
        "menus": [
            ("Thali & Meals (Demo Prices)", [
                ("Mini Dal Baati Plate (Demo)", "Sample student portion with dal, 2 baati, ghee & chutney.", 129, True, True, True, True, 1),
                ("Rajasthani Student Combo (Demo)", "Sabzi, dal fry, 3 chapatis, steamed rice & pickle.", 139, True, True, True, True, 1),
                ("Gujarati Veg Thali (Demo)", "Traditional seasonal veg, kadhi, dal, rotis & sweet.", 199, True, True, False, True, 1),
                ("Khichdi Kadhi Comfort Bowl (Demo)", "Warm ghee khichdi paired with spiced Rajasthani kadhi.", 95, True, False, False, True, 1),
            ]),
        ],
    },
    {
        "name": "Ruchivantam | Authentic South Indian Restaurant",
        "category": "Budget Eatery",
        "cuisines": ["South Indian", "Vegetarian", "Fast Food"],
        "address": "University Rd, Near Ayad Bridge, Ayad, Kharakua, Udaipur, Rajasthan 313001",
        "area": "University Road",
        "latitude": 24.5858,
        "longitude": 73.7042,
        "price_for_two": 350,
        "price_tier": "₹",
        "price_range_label": "Budget-friendly (public listing)",
        "is_veg_only": True,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": True,
        "description": "Cozy pure-vegetarian South Indian eatery near University Road known for crispy dosas, Gini dosa, idlis, and filter coffee.",
        "tags": ["budget", "vegetarian", "south-indian", "near-colleges", "student-popular"],
        "source": "Public web listing (EazyDiner / Udaipur guides)",
        "menus": [
            ("Dosas & Idlis (Demo Prices)", [
                ("Classic Masala Dosa (Demo)", "Crisp dosa with spiced potato filling, sambar & chutneys.", 89, True, True, False, True, 1),
                ("Idli Vada Duo (Demo)", "2 soft steamed idlis and 1 crispy medu vada with sambar.", 79, True, False, True, True, 1),
                ("Gini Dosa (Demo)", "Loaded veggie cheese dosa folded in signature style.", 145, True, True, False, True, 1),
                ("Student South Indian Combo (Demo)", "Plain dosa, 1 idli & South Indian filter coffee.", 129, True, False, True, True, 1),
            ]),
        ],
    },
    {
        "name": "Mr. & Mrs. Idly",
        "category": "Budget Eatery",
        "cuisines": ["South Indian", "Vegetarian"],
        "address": "Ras Bagh, Mail Colony, Surajpole, Udaipur, Rajasthan 313001",
        "area": "Surajpole",
        "latitude": 24.5784,
        "longitude": 73.6942,
        "price_for_two": 450,
        "price_tier": "₹₹",
        "price_range_label": "Approx. ₹450 for two (public listing)",
        "is_veg_only": True,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": False,
        "description": "Popular Udaipur South Indian outlet serving classic and fusion dosas, button idlis, and uttapams.",
        "tags": ["vegetarian", "south-indian", "group-friendly", "quick-bite"],
        "source": "Public web listing (Justdial / Udaipur guides)",
        "menus": [
            ("Signatures (Demo Prices)", [
                ("Steamed Button Idli Bowl (Demo)", "Mini idlis tossed in spiced ghee podi and chutney.", 99, True, True, False, True, 1),
                ("Mysore Masala Dosa (Demo)", "Spiced red chutney dosa with aloo masala.", 135, True, True, False, True, 1),
                ("Onion Tomato Uttapam (Demo)", "Thick savoury rice pancake topped with fresh veggies.", 119, True, False, False, True, 1),
                ("Filter Coffee & Upma Combo (Demo)", "Classic breakfast combo for morning lectures.", 115, True, False, True, True, 1),
            ]),
        ],
    },
    {
        "name": "Shankar Madrasi Masala Dosa",
        "category": "Street Food",
        "cuisines": ["South Indian", "Street Food", "Fast Food", "Vegetarian"],
        "address": "Surajpole, Udaipur, Rajasthan 313001",
        "area": "Surajpole",
        "latitude": 24.5789,
        "longitude": 73.6951,
        "price_for_two": 200,
        "price_tier": "₹",
        "price_range_label": "Street food pricing (public listing)",
        "is_veg_only": True,
        "has_veg_options": True,
        "delivery_available": False,
        "dine_in_available": True,
        "is_featured": True,
        "description": "Local street-side fast-food favourite in Surajpole known for quick, crispy butter masala dosas and affordable South Indian snacks.",
        "tags": ["under-99", "street-food", "budget", "vegetarian", "quick-bite"],
        "source": "Public web listing (Justdial Udaipur)",
        "menus": [
            ("Street Fast Food (Demo Prices)", [
                ("Butter Masala Dosa (Demo)", "Crispy golden street-style dosa finished with butter.", 70, True, True, False, True, 1),
                ("Plain Butter Dosa (Demo)", "Crisp plain dosa served with coconut chutney & sambar.", 55, True, False, False, True, 1),
                ("Cheese Masala Dosa (Demo)", "Grated cheese twist on the Surajpole classic.", 95, True, True, False, True, 1),
            ]),
        ],
    },
    {
        "name": "Sankalp Restaurant",
        "category": "Vegetarian Restaurant",
        "cuisines": ["South Indian", "Vegetarian", "Healthy Food"],
        "address": "Near 100 Feet Rd, Shobhagpura, Udaipur, Rajasthan 313011",
        "area": "Shobhagpura",
        "latitude": 24.6024,
        "longitude": 73.7113,
        "price_for_two": 500,
        "price_tier": "₹₹",
        "price_range_label": "Budget family dining (public listing)",
        "is_veg_only": True,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": False,
        "description": "Established pure vegetarian South Indian chain outlet on 100 Feet Road offering spacious seating for groups and family meals.",
        "tags": ["vegetarian", "group-friendly", "south-indian", "family-friendly"],
        "source": "Official chain listing (sankalprestaurants.com)",
        "menus": [
            ("Dosa & Platters (Demo Prices)", [
                ("Samba Rice Meal (Demo)", "Wholesome sambar rice served with papad & pickle.", 149, True, False, False, True, 1),
                ("Paper Masala Dosa (Demo)", "Extra-crisp golden dosa with traditional masala.", 179, True, True, False, True, 1),
                ("Steamed Idli Platter (Demo)", "3 fluffy idlis with piping hot sambar & 3 chutneys.", 119, True, False, False, True, 1),
            ]),
        ],
    },
    {
        "name": "Neelam Restaurant",
        "category": "Budget Eatery",
        "cuisines": ["North Indian", "South Indian", "Fast Food", "Vegetarian"],
        "address": "Near Chandpole, Udaipur, Rajasthan 313001",
        "area": "Chandpole",
        "latitude": 24.5794,
        "longitude": 73.6815,
        "price_for_two": 400,
        "price_tier": "₹",
        "price_range_label": "₹250–₹550 for two (public listing)",
        "is_veg_only": True,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": False,
        "description": "Classic long-standing budget eatery near Chandpole favoured for quick North Indian, South Indian, and fast-food meals.",
        "tags": ["budget", "old-city", "vegetarian", "quick-bite"],
        "source": "Public web listing (District.in Udaipur)",
        "menus": [
            ("Everyday Meals (Demo Prices)", [
                ("Dal Tadka + 3 Butter Roti (Demo)", "Everyday comfort dinner combo.", 125, True, True, True, True, 1),
                ("Veg Hakka Noodles (Demo)", "Stir-fried Indo-Chinese noodles with seasonal veggies.", 135, True, False, False, True, 1),
                ("Jeera Rice & Rajma Bowl (Demo)", "Filling single-bowl hostel-style favourite.", 119, True, False, True, True, 1),
                ("Classic Veg Sandwich (Demo)", "Freshly toasted chutney vegetable sandwich.", 75, True, False, False, False, 1),
            ]),
        ],
    },
    {
        "name": "Jheel's Ginger Coffee Bar and Bakery",
        "category": "Cafe",
        "cuisines": ["Cafe", "Bakery", "Italian", "Healthy Food", "Desserts"],
        "address": "52 & 56, Gangaur Ghat, Near Jheel Guest House, Udaipur, Rajasthan 313001",
        "area": "Gangaur Ghat",
        "latitude": 24.5792,
        "longitude": 73.6805,
        "price_for_two": 1200,
        "price_tier": "₹₹₹",
        "price_range_label": "₹1,200–₹1,400 for two (public listing)",
        "is_veg_only": False,
        "has_veg_options": True,
        "delivery_available": False,
        "dine_in_available": True,
        "is_featured": True,
        "description": "Iconic lakeside café overlooking Gangaur Ghat, well known for cold coffee, banana bread, breakfast plates, and calm morning views.",
        "tags": ["cafe", "lakeside", "study-friendly", "friends-hangout", "coffee"],
        "source": "Public web listing (District.in / Shades of Udaipur)",
        "menus": [
            ("Coffee & Bakery (Demo Prices)", [
                ("Classic Cold Coffee (Demo)", "Signature chilled blended coffee.", 189, True, True, False, False, 1),
                ("Warm Banana Bread Slice (Demo)", "House-baked moist banana bread.", 149, True, True, False, False, 1),
                ("Veggie Pesto Panini (Demo)", "Grilled sourdough panini with basil pesto & veggies.", 269, True, False, False, True, 1),
                ("Margherita Thin-Crust Pizza (Demo)", "Classic tomato sauce, mozzarella & fresh basil.", 349, True, False, False, True, 2),
            ]),
        ],
    },
    {
        "name": "Aosa – Bakehouse & Roastery",
        "category": "Cafe",
        "cuisines": ["Cafe", "Bakery", "Desserts", "Healthy Food"],
        "address": "42/A, Near UIT Circle, Fatehpura, Udaipur, Rajasthan 313001",
        "area": "Fatehpura",
        "latitude": 24.5975,
        "longitude": 73.6871,
        "price_for_two": 800,
        "price_tier": "₹₹",
        "price_range_label": "Approx. ₹800 for two (public listing)",
        "is_veg_only": False,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": True,
        "description": "Modern artisan bakehouse and in-house coffee roastery near UIT Circle and Fateh Sagar Lake — great for quiet study sessions or catch-ups.",
        "tags": ["cafe", "study-friendly", "coffee", "bakery", "quiet", "wifi-vibe"],
        "source": "Public web listing (Shades of Udaipur)",
        "menus": [
            ("Roastery & Bakes (Demo Prices)", [
                ("Iced Americano (Demo)", "Small-batch roasted single-origin iced brew.", 159, True, False, False, False, 1),
                ("Cappuccino (Demo)", "Silky micro-foam espresso cup.", 169, True, True, False, False, 1),
                ("Butter Croissant (Demo)", "Flaky laminated artisan croissant.", 145, True, True, False, False, 1),
                ("Avocado Sourdough Toast (Demo)", "Toasted artisan loaf with smashed avocado & herbs.", 289, True, False, False, True, 1),
            ]),
        ],
    },
    {
        "name": "94 Patisserie & Bakery (Nik 94)",
        "category": "Bakery",
        "cuisines": ["Bakery", "Desserts", "Cafe"],
        "address": "13 Moksh Marg, Shastri Circle, Ashok Nagar, Udaipur, Rajasthan 313001",
        "area": "Shastri Circle",
        "latitude": 24.5882,
        "longitude": 73.6998,
        "price_for_two": 700,
        "price_tier": "₹₹",
        "price_range_label": "₹600–₹800 for two (public listing)",
        "is_veg_only": False,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": True,
        "description": "French-style patisserie near Shastri Circle known for butter croissants, celebration cakes, and dark-chocolate pastries.",
        "tags": ["bakery", "desserts", "birthday", "cakes", "cafe"],
        "source": "Public web listing (Shades of Udaipur)",
        "menus": [
            ("Pastries & Celebration (Demo Prices)", [
                ("Belgian Dark Chocolate Pastry (Demo)", "Rich layered dark chocolate truffle slice.", 149, True, True, False, False, 1),
                ("Almond Croissant (Demo)", "Twice-baked croissant filled with almond frangipane.", 179, True, True, False, False, 1),
                ("Mini Celebration Cake 500g (Demo)", "Half-kg customisable birthday cake.", 650, True, False, True, True, 6),
            ]),
        ],
    },
    {
        "name": "15 A.D. Bakery",
        "category": "Bakery",
        "cuisines": ["Bakery", "Desserts", "Fast Food", "Vegetarian"],
        "address": "Saheli Marg, Opposite UDA, New Fatehpura, UIT Circle, Udaipur, Rajasthan 313001",
        "area": "New Fatehpura",
        "latitude": 24.5979,
        "longitude": 73.6860,
        "price_for_two": 400,
        "price_tier": "₹",
        "price_range_label": "₹300–₹500 for two (public listing)",
        "is_veg_only": True,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": True,
        "description": "Popular neighbourhood bakery near UIT Circle known for banana walnut cake, honey almond cake, cheesecakes, and affordable quick bites.",
        "tags": ["bakery", "budget", "desserts", "birthday", "late-evening"],
        "source": "Public web listing (Shades of Udaipur)",
        "menus": [
            ("Cakes & Quick Bites (Demo Prices)", [
                ("Banana Walnut Tea Cake Slice (Demo)", "Soft bakery favourite for evening tea.", 85, True, True, False, False, 1),
                ("Baked Cheesecake Slice (Demo)", "Creamy classic cheesecake.", 149, True, True, False, False, 1),
                ("Veg Puff & Cold Drink Combo (Demo)", "Crispy bakery puff paired with chilled beverage.", 99, True, False, True, False, 1),
                ("Birthday Bento Cake (Demo)", "Student-budget mini celebration cake.", 399, True, True, True, True, 4),
            ]),
        ],
    },
    {
        "name": "Rainbow Restaurant",
        "category": "Cafe",
        "cuisines": ["Italian", "North Indian", "Cafe", "Chinese"],
        "address": "By the banks of Lal Ghat, Next to Jaiwana Haveli, Udaipur, Rajasthan 313001",
        "area": "Lal Ghat",
        "latitude": 24.5781,
        "longitude": 73.6808,
        "price_for_two": 1000,
        "price_tier": "₹₹",
        "price_range_label": "₹900–₹1,200 for two (public listing)",
        "is_veg_only": False,
        "has_veg_options": True,
        "delivery_available": False,
        "dine_in_available": True,
        "is_featured": False,
        "description": "Classic Old City rooftop spot by Lal Ghat with relaxed seating, Italian & North Indian plates, and sunset views over Lake Pichola.",
        "tags": ["rooftop", "lakeside", "group-friendly", "friends-hangout", "sunset"],
        "source": "Public web listing (The Wicked Soul)",
        "menus": [
            ("Group Sharing & Mains (Demo Prices)", [
                ("Arrabiata Penne Pasta (Demo)", "Tangy tomato garlic penne with herbs & parmesan.", 249, True, True, False, True, 1),
                ("Veg Fried Rice & Manchurian (Demo)", "Indo-Chinese group dinner favourite.", 269, True, False, True, True, 2),
                ("Paneer Butter Masala + 2 Naan (Demo)", "Rich tomato-butter gravy with tandoori naan.", 299, True, True, True, True, 1),
            ]),
        ],
    },
    {
        "name": "Ambrai Restaurant",
        "category": "Fine Dining",
        "cuisines": ["North Indian", "Rajasthani", "Italian"],
        "address": "Amet Haveli, Outside Chandpole, Gangaur Ghat, Udaipur, Rajasthan 313001",
        "area": "Gangaur Ghat",
        "latitude": 24.5798,
        "longitude": 73.6796,
        "price_for_two": 2400,
        "price_tier": "₹₹₹₹",
        "price_range_label": "₹2,000–₹2,800 for two (public listing)",
        "is_veg_only": False,
        "has_veg_options": True,
        "delivery_available": False,
        "dine_in_available": True,
        "is_featured": False,
        "description": "Celebrated water's-edge dining venue at Amet Haveli overlooking Lake Pichola, City Palace, and Jagmandir.",
        "tags": ["fine-dining", "lakeside", "farewell", "celebration", "group-friendly"],
        "source": "Public web listing (Udaipur dining guides)",
        "menus": [
            ("Mewari Highlights (Demo Prices)", [
                ("Gatte ki Sabzi (Demo)", "Gram flour dumplings in spiced yogurt gravy.", 490, True, True, False, True, 2),
                ("Dal Maharani (Demo)", "Slow-simmered black lentils finished with cream.", 440, True, True, False, True, 2),
                ("Garlic Naan Basket (Demo)", "Assorted crisp tandoori breads.", 280, True, False, False, False, 3),
            ]),
        ],
    },
    {
        "name": "Udai Kothi Restaurant",
        "category": "Hotel Dining",
        "cuisines": ["Rajasthani", "North Indian", "Italian"],
        "address": "Near Chandpole, Hanuman Ghat, Udaipur, Rajasthan 313001",
        "area": "Hanuman Ghat",
        "latitude": 24.5809,
        "longitude": 73.6788,
        "price_for_two": 2200,
        "price_tier": "₹₹₹₹",
        "price_range_label": "₹2,000–₹2,500 for two (public listing)",
        "is_veg_only": False,
        "has_veg_options": True,
        "delivery_available": False,
        "dine_in_available": True,
        "is_featured": False,
        "description": "Poolside heritage hotel dining overlooking Lake Pichola, popular for special dinners and farewell celebrations.",
        "tags": ["hotel-dining", "lakeside", "celebration", "rooftop"],
        "source": "Public web listing (Udaipur dining guides)",
        "menus": [
            ("Dinner Selection (Demo Prices)", [
                ("Paneer Lababdar (Demo)", "Creamy spiced cottage cheese gravy.", 480, True, True, False, True, 2),
                ("Veg Pulao with Raita (Demo)", "Fragrant spiced basmati rice with mint raita.", 390, True, False, False, True, 2),
            ]),
        ],
    },
    {
        "name": "Chunda Palace Dining & Bakery",
        "category": "Hotel Dining",
        "cuisines": ["Rajasthani", "North Indian", "Desserts", "Bakery"],
        "address": "1, Haridas Ji Ki Magri, Main Road, Udaipur, Rajasthan 313001",
        "area": "Haridas Ji Ki Magri",
        "latitude": 24.5855,
        "longitude": 73.6754,
        "price_for_two": 2600,
        "price_tier": "₹₹₹₹",
        "price_range_label": "Heritage hotel dining",
        "is_veg_only": False,
        "has_veg_options": True,
        "delivery_available": False,
        "dine_in_available": True,
        "is_featured": False,
        "description": "Hand-painted heritage palace hotel featuring a rooftop Mewari & North Indian restaurant plus an in-house traditional sweets and bakery counter.",
        "tags": ["hotel-dining", "heritage", "desserts", "celebration"],
        "source": "Public web listing (Heritage Hotels of India)",
        "menus": [
            ("Royal Sweets & Mains (Demo Prices)", [
                ("Mewari Veg Platter (Demo)", "Assorted regional vegetarian delicacies.", 650, True, True, True, True, 2),
                ("Traditional Ghevar Dessert (Demo)", "Classic Rajasthani celebratory sweet.", 290, True, False, False, False, 2),
            ]),
        ],
    },
    {
        "name": "Taj Fateh Prakash Palace — Sunset View Terrace",
        "category": "Hotel Dining",
        "cuisines": ["Rajasthani", "North Indian", "Cafe", "Desserts"],
        "address": "The City Palace Complex, Udaipur, Rajasthan 313001",
        "area": "City Palace",
        "latitude": 24.5754,
        "longitude": 73.6835,
        "price_for_two": 3500,
        "price_tier": "₹₹₹₹",
        "price_range_label": "Luxury heritage palace dining",
        "is_veg_only": False,
        "has_veg_options": True,
        "delivery_available": False,
        "dine_in_available": True,
        "is_featured": False,
        "description": "Lake-facing terrace dining inside The City Palace Complex overlooking Lake Pichola and Jagmandir Island, plus high tea at Durbar Hall.",
        "tags": ["hotel-dining", "heritage", "lakeside", "special-occasion"],
        "source": "Public web listing (Heritage Hotels of India / District.in)",
        "menus": [
            ("Royal Tea & Dining (Demo Prices)", [
                ("Afternoon High Tea Tray (Demo)", "Assorted savoury bites, scones & pastries with tea.", 950, True, True, True, False, 2),
            ]),
        ],
    },
    {
        "name": "Shiv Niwas Palace — The Pool Deck",
        "category": "Hotel Dining",
        "cuisines": ["Rajasthani", "North Indian", "Desserts"],
        "address": "The City Palace Complex, Udaipur, Rajasthan 313001",
        "area": "City Palace",
        "latitude": 24.5751,
        "longitude": 73.6831,
        "price_for_two": 3200,
        "price_tier": "₹₹₹₹",
        "price_range_label": "Heritage hotel dining",
        "is_veg_only": False,
        "has_veg_options": True,
        "delivery_available": False,
        "dine_in_available": True,
        "is_featured": False,
        "description": "Open-air crescent-pool deck venue inside The City Palace Complex offering heritage Mewar dishes, light bites, and classic desserts.",
        "tags": ["hotel-dining", "heritage", "celebration"],
        "source": "Public web listing (Heritage Hotels of India / Shades of Udaipur)",
        "menus": [
            ("Pool Deck Bites (Demo Prices)", [
                ("Royal Malai Kofta (Demo)", "Classic cottage cheese & nut dumplings in rich gravy.", 620, True, True, False, True, 2),
            ]),
        ],
    },
    {
        "name": "Prince Faluda & Ice Cream",
        "category": "Dessert Outlet",
        "cuisines": ["Desserts", "Street Food", "Vegetarian"],
        "address": "Near Sukhadia Circle, New Fatehpura, Udaipur, Rajasthan 313001",
        "area": "Sukhadia Circle",
        "latitude": 24.5973,
        "longitude": 73.6941,
        "price_for_two": 220,
        "price_tier": "₹",
        "price_range_label": "Budget dessert spot",
        "is_veg_only": True,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": True,
        "description": "Well-known Sukhadia Circle dessert stop serving rich dry-fruit faludas, kulfi, and traditional creamy ice creams.",
        "tags": ["desserts", "under-99", "under-149", "budget", "late-evening", "sukhadia-circle"],
        "source": "Public web listing (Swiggy / Udaipur guides)",
        "menus": [
            ("Faludas & Ice Creams (Demo Prices)", [
                ("Classic Rose Faluda (Demo)", "Chilled milk, vermicelli, basil seeds, rose syrup & ice cream.", 95, True, True, False, False, 1),
                ("Royal Dry-Fruit Faluda (Demo)", "Loaded with roasted nuts, kulfi & rabri.", 139, True, True, False, False, 1),
                ("Kesar Pista Kulfi Stick (Demo)", "Rich cardamom-saffron frozen dessert.", 65, True, False, False, False, 1),
            ]),
        ],
    },
    {
        "name": "The Dessert Zone",
        "category": "Dessert Outlet",
        "cuisines": ["Desserts", "Bakery", "Fast Food"],
        "address": "Near Hotel Mewargarh Palace, Sajjangarh Road, Fateh Sagar Area, Udaipur, Rajasthan 313001",
        "area": "Fateh Sagar",
        "latitude": 24.5994,
        "longitude": 73.6712,
        "price_for_two": 400,
        "price_tier": "₹₹",
        "price_range_label": "Budget-moderate desserts",
        "is_veg_only": True,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": False,
        "description": "Evening hangout near Sajjangarh Road / Fateh Sagar known for waffles, red velvet jar cakes, cheesecakes, and thick shakes.",
        "tags": ["desserts", "waffles", "late-evening", "friends-hangout"],
        "source": "Public web listing (Magicpin Udaipur)",
        "menus": [
            ("Waffles & Shakes (Demo Prices)", [
                ("Dark Chocolate Waffle (Demo)", "Crisp golden waffle drizzled with melted chocolate.", 149, True, True, False, False, 1),
                ("Red Velvet Jar Cake (Demo)", "Layered sponge & cream cheese frosting in a jar.", 139, True, False, False, False, 1),
                ("Oreo Thick Shake (Demo)", "Creamy blended chocolate cookie shake.", 129, True, True, False, False, 1),
            ]),
        ],
    },
]

# Clearly labelled sample/demo entries for Indore so switching discovery city works end-to-end
INDORE_SAMPLE_VENUES = [
    {
        "name": "Super Corridor Tiffin Hub (Sample Listing)",
        "category": "Budget Eatery",
        "cuisines": ["North Indian", "Vegetarian", "Healthy Food"],
        "address": "Sample Address — Near Super Corridor, Bada Bangarda, Indore, MP 453112",
        "area": "Super Corridor",
        "latitude": 22.7621,
        "longitude": 75.8054,
        "price_for_two": 260,
        "price_tier": "₹",
        "price_range_label": "Demo sample dataset",
        "is_veg_only": True,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": True,
        "description": "Clearly labelled demonstration listing representing an affordable campus-adjacent vegetarian meal spot for testing Indore location switching.",
        "tags": ["sample-data", "budget", "vegetarian", "near-campus"],
        "source": "Demo Sample Dataset (not a live business listing)",
        "data_status": "sample_demo",
        "is_verified": False,
        "menus": [
            ("Student Meals (Demo Sample)", [
                ("Campus Veg Thali (Demo)", "Dal, seasonal sabzi, 4 rotis & rice.", 99, True, True, True, True, 1),
                ("Paneer Bhurji Combo (Demo)", "Paneer bhurji with 2 parathas & curd.", 145, True, False, True, True, 1),
            ]),
        ],
    },
    {
        "name": "Campus Brew Lounge (Sample Listing)",
        "category": "Cafe",
        "cuisines": ["Cafe", "Fast Food", "Desserts"],
        "address": "Sample Address — Gandhi Nagar Main Road, Indore, MP 453112",
        "area": "Gandhi Nagar",
        "latitude": 22.7535,
        "longitude": 75.8180,
        "price_for_two": 450,
        "price_tier": "₹₹",
        "price_range_label": "Demo sample dataset",
        "is_veg_only": False,
        "has_veg_options": True,
        "delivery_available": True,
        "dine_in_available": True,
        "is_featured": True,
        "description": "Clearly labelled demonstration cafe listing used to showcase Indore campus discovery until live Swiggy MCP credentials are connected.",
        "tags": ["sample-data", "cafe", "study-friendly", "group-friendly"],
        "source": "Demo Sample Dataset (not a live business listing)",
        "data_status": "sample_demo",
        "is_verified": False,
        "menus": [
            ("Coffee & Snacks (Demo Sample)", [
                ("Cold Coffee + Fries Combo (Demo)", "Student study-break combo.", 149, True, True, True, False, 1),
                ("Grilled Cheese Sandwich (Demo)", "Herb butter toasted sandwich.", 119, True, False, False, True, 1),
            ]),
        ],
    },
]


def seed_database(db: Session) -> None:
    if db.query(Location).first():
        return

    # 1. Locations (Restaurant discovery city kept separate from Campus Community)
    udaipur = Location(
        slug="udaipur",
        city="Udaipur",
        state="Rajasthan",
        country="India",
        default_area="Fatehpura / City Centre",
        latitude=24.5854,
        longitude=73.7125,
        is_active=True,
        is_default=True,
    )
    indore = Location(
        slug="indore",
        city="Indore",
        state="Madhya Pradesh",
        country="India",
        default_area="Super Corridor / Gandhi Nagar",
        latitude=22.7196,
        longitude=75.8577,
        is_active=True,
        is_default=False,
    )
    db.add_all([udaipur, indore])
    db.flush()

    # 2. Colleges (Campus Community anchored at NMIMS MPSTME, Indore)
    nmims = College(
        slug="nmims-mpstme-indore",
        name="SVKM's NMIMS MPSTME, Indore",
        short_name="NMIMS MPSTME, Indore",
        city="Indore",
        state="Madhya Pradesh",
        address="Off. Super Corridor, Bada Bangarda, Near Gandhi Nagar, Indore – 453112",
        domain="nmims.edu.in",
        is_active=True,
        is_default=True,
    )
    db.add(nmims)
    db.flush()

    # 3. Event Categories
    categories = [
        ("birthday", "Birthday Party", "cake", "Celebrate milestones with group cakes and budget dining."),
        ("hostel_dinner", "Hostel Dinner", "utensils", "Split filling meals with your hostel wing."),
        ("cafe_meetup", "Cafe Meetup", "coffee", "Study dates, creative jams, and chilled coffee catch-ups."),
        ("friends_gathering", "Friends' Gathering", "users", "Casual weekend outings around the city."),
        ("group_lunch", "Group Lunch", "sun", "Midday thalis, bowls, and combos between lectures."),
        ("farewell", "Farewell Party", "sparkles", "Memorable lakeside or rooftop farewell dinners."),
        ("college_celebration", "College Celebration", "trophy", "Club wins, fest after-parties, and team treats."),
        ("festival", "Festival Gathering", "flame", "Celebrate festivals together with authentic food."),
        ("food_outing", "Food Outing", "map-pin", "Street food trails and cafe-hopping adventures."),
    ]
    for slug, name, icon, desc in categories:
        db.add(EventCategory(slug=slug, name=name, icon=icon, description=desc))

    # 4. Demo Users (Student + Peer + Admin)
    admin = User(email="admin@campusconnect.local", password_hash=hash_password("Admin@123"), role="admin")
    aarav = User(email="aarav@nmims.edu.in", password_hash=hash_password("Campus@123"), role="student")
    meera = User(email="meera@nmims.edu.in", password_hash=hash_password("Campus@123"), role="student")
    rohan = User(email="rohan@nmims.edu.in", password_hash=hash_password("Campus@123"), role="student")
    db.add_all([admin, aarav, meera, rohan])
    db.flush()

    db.add_all([
        StudentProfile(
            user_id=admin.id,
            full_name="Campus Connect Admin",
            handle="cc_admin",
            college_id=nmims.id,
            discovery_location_id=udaipur.id,
            course="Platform Moderation",
            year="Staff",
            dietary_preference="any",
            bio="Prototype administrator for managing verified listings, deals, and moderation.",
            is_student_verified=True,
        ),
        StudentProfile(
            user_id=aarav.id,
            full_name="Aarav Sharma",
            handle="aarav_mpstme",
            college_id=nmims.id,
            discovery_location_id=udaipur.id,
            course="B.Tech Computer Engineering",
            year="3rd Year",
            dietary_preference="veg",
            budget_preference=150,
            food_preferences=["South Indian", "Rajasthani", "Cafes", "Desserts"],
            interests=["Cafe hopping", "Budget eats", "Coding nights"],
            bio="Exploring Udaipur cafes while staying plugged into NMIMS MPSTME Indore food clubs.",
            is_student_verified=True,
        ),
        StudentProfile(
            user_id=meera.id,
            full_name="Meera Joshi",
            handle="meera_j",
            college_id=nmims.id,
            discovery_location_id=udaipur.id,
            course="B.Tech Information Technology",
            year="2nd Year",
            dietary_preference="veg",
            budget_preference=200,
            food_preferences=["Bakery", "Italian", "Healthy Food"],
            interests=["Photography", "Study cafes", "Birthday planning"],
            bio="Always hunting for quiet study cafes and great croissants.",
            is_student_verified=True,
        ),
        StudentProfile(
            user_id=rohan.id,
            full_name="Rohan Verma",
            handle="rohan_v",
            college_id=nmims.id,
            discovery_location_id=udaipur.id,
            course="MBA Tech",
            year="4th Year",
            dietary_preference="any",
            budget_preference=180,
            food_preferences=["North Indian", "Street Food", "Fast Food"],
            interests=["Group dinners", "Street food trails", "Hostel feasts"],
            bio="Organising hostel dinners & farewell treats without breaking the budget.",
            is_student_verified=False,
        ),
    ])

    # 5. Seed Restaurants (Real Udaipur venues + labelled Indore sample entries)
    restaurant_map: dict[str, Restaurant] = {}
    now = datetime.now(timezone.utc)

    def insert_venues(venues_list, loc: Location):
        for v in venues_list:
            data_status = v.get("data_status", "verified_venue_demo_menu")
            is_verified = v.get("is_verified", True if data_status != "sample_demo" else False)
            rest = Restaurant(
                slug=slugify(v["name"]),
                location_id=loc.id,
                name=v["name"],
                category=v["category"],
                cuisines=v["cuisines"],
                description=v["description"],
                address=v["address"],
                area=v["area"],
                latitude=v.get("latitude"),
                longitude=v.get("longitude"),
                price_for_two=v.get("price_for_two"),
                price_tier=v.get("price_tier", "₹₹"),
                price_range_label=v.get("price_range_label"),
                is_veg_only=v.get("is_veg_only", False),
                has_veg_options=v.get("has_veg_options", True),
                rating=None,  # Honestly left blank unless sourced from verified API/MCP
                rating_source=None,
                rating_verified=False,
                operating_hours=None,
                hours_verified=False,
                is_open_now=None,
                delivery_available=v.get("delivery_available", False),
                dine_in_available=v.get("dine_in_available", True),
                tags=v.get("tags", []),
                source=v["source"],
                data_status=data_status,
                is_verified=is_verified,
                is_featured=v.get("is_featured", False),
                last_verified_at=now if is_verified else None,
            )
            db.add(rest)
            db.flush()
            restaurant_map[rest.slug] = rest

            for idx, (menu_name, items) in enumerate(v.get("menus", [])):
                menu = RestaurantMenu(
                    restaurant_id=rest.id,
                    name=menu_name,
                    description="Sample menu entries & prices for prototype demonstration.",
                    sort_order=idx,
                    data_source="demo_sample",
                )
                db.add(menu)
                db.flush()
                for name, desc, price, is_veg, best, combo, filling, serves in items:
                    db.add(MenuItem(
                        menu_id=menu.id,
                        restaurant_id=rest.id,
                        name=name,
                        description=desc,
                        price=float(price),
                        is_veg=is_veg,
                        is_bestseller=best,
                        is_combo=combo,
                        is_filling=filling,
                        serves=serves,
                        data_source="demo_sample",
                    ))

    insert_venues(UDAIPUR_VENUES, udaipur)
    insert_venues(INDORE_SAMPLE_VENUES, indore)

    # 6. Student Deals (Explicitly marked as Prototype / Proposed Partner Offers)
    deals_spec = [
        ("shankar-madrasi-masala-dosa", "Crisp Butter Masala Dosa Special", "Affordable Surajpole classic priced for everyday student cravings.", "under_99", 85, 70, 5, True, False, None),
        ("ruchivantam-authentic-south-indian-restaurant", "Idli Vada Morning Fuel", "2 steamed idlis + 1 vada with hot sambar before classes.", "under_99", 95, 79, 10, True, False, None),
        ("15-a-d-bakery", "Bakery Puff & Chilled Drink Combo", "Quick evening study snack near UIT Circle.", "under_99", 120, 99, 10, True, True, "CAMPUS99"),
        ("prince-faluda-ice-cream", "Classic Rose Faluda Treat", "Sweet Sukhadia Circle classic under ₹99.", "under_99", 110, 95, 8, True, False, None),
        ("natraj-dining-hall-and-restaurant", "Mini Dal Baati Student Plate", "Traditional Rajasthani flavours scaled for a student budget.", "under_149", 159, 129, 18, True, True, "THALI129"),
        ("ruchivantam-authentic-south-indian-restaurant", "South Indian Filter Coffee Combo", "Plain dosa, 1 idli & hot filter coffee combo.", "under_149", 160, 129, 15, True, True, "DOSACOMBO"),
        ("neelam-restaurant", "Dal Tadka + 3 Butter Roti Box", "Filling vegetarian dinner under ₹149.", "under_149", 150, 125, 15, True, False, None),
        ("mr-mrs-idly", "Filter Coffee & Upma Breakfast", "Classic energetic start to campus mornings.", "under_149", 135, 115, 12, True, False, None),
        ("natraj-dining-hall-and-restaurant", "Gujarati Veg Thali (Evening)", "Complete unlimited-style traditional meal experience.", "under_199", 230, 199, 22, True, True, "SAVE199"),
        ("aosa-bakehouse-roastery", "Artisan Coffee + Croissant Pairing", "Proposed weekday student study-table combo.", "combo", 314, 249, 18, True, True, "STUDYBREW"),
        ("94-patisserie-bakery-nik-94", "Hostel Birthday Mini Cake Bundle", "500g celebration cake proposed for group birthdays.", "event_package", 750, 650, 35, True, True, "BDAYCAMPUS"),
        ("jheel-s-ginger-coffee-bar-and-bakery", "Lakeside Friends Coffee Table", "Proposed afternoon group coffee & banana bread share.", "under_199", 240, 189, 0, True, True, None),
    ]
    for slug, title, desc, dtype, orig, price, charges, veg, req_verif, code in deals_spec:
        rest = restaurant_map.get(slug)
        if rest:
            db.add(StudentDeal(
                restaurant_id=rest.id,
                title=title,
                description=desc,
                deal_type=dtype,
                original_price=float(orig),
                deal_price=float(price),
                estimated_charges=float(charges),
                is_veg=veg,
                requires_student_verification=req_verif,
                is_proposed_partner_offer=True,
                promo_code=code,
                source_label="Proposed Partner Offer (Demo Data — not live)",
            ))

    # 7. Communities (Anchored at NMIMS MPSTME, Indore)
    comm_specs = [
        ("nmims-mpstme-campus", "NMIMS MPSTME Campus Hub", "campus", "Official-style hangout hub for NMIMS MPSTME, Indore students to share food tips & meetups.", "graduation-cap"),
        ("hostel-eats", "Hostel Community", "hostel", "Late-night cravings, split-order pools, and hostel celebration planning.", "home"),
        ("food-lovers", "Food Lovers Club", "food_lovers", "Honest reviews, hidden gems, and budget challenges across cities.", "flame"),
        ("cafe-explorers", "Cafe Explorers", "cafe_explorers", "Work-friendly cafes, cold coffee rankings, and lakeside hangout spots.", "coffee"),
        ("veg-community", "Vegetarian Food Circle", "vegetarian", "Pure veg thalis, South Indian classics, and filling veg bowls under ₹150.", "leaf"),
        ("event-groups", "Event & Party Planners", "event_groups", "Coordinate birthdays, farewell dinners, and group outings seamlessly.", "party-popper"),
    ]
    comms = {}
    for slug, name, cat, desc, icon in comm_specs:
        c = Community(slug=slug, name=name, category=cat, description=desc, college_id=nmims.id, icon=icon)
        db.add(c)
        db.flush()
        comms[slug] = c

    # Join default members
    for u in (aarav, meera, rohan):
        for c in comms.values():
            db.add(CommunityMembership(community_id=c.id, user_id=u.id))

    # 8. Sample Events (Plan With Friends)
    ev1 = Event(
        invite_code="UDAIPUR-CAFE01",
        title="Sunday Sunset Cafe Meetup",
        category="cafe_meetup",
        description="Chill evening catch-up over coffee and bakery bites. Bring friends or meet fellow NMIMS MPSTME students visiting Udaipur!",
        event_date="2026-12-27",
        event_time="17:00",
        location_text="Aosa – Bakehouse & Roastery, Near UIT Circle, Fatehpura, Udaipur",
        city_location_id=udaipur.id,
        college_id=nmims.id,
        organiser_id=meera.id,
        selected_restaurant_id=restaurant_map["aosa-bakehouse-roastery"].id,
        expected_participants=6,
        total_budget=1800,
        per_person_budget=300,
        veg_requirement="veg_only",
        food_preferences=["Coffee", "Bakery", "Quiet ambience"],
        restaurant_preference="Aosa – Bakehouse & Roastery",
        visibility="public",
    )
    ev2 = Event(
        invite_code="BDAY-BASH2026",
        title="Aarav's Budget Birthday Dinner",
        category="birthday",
        description="Splitting a hearty thali dinner plus a mini celebration cake afterwards. Strictly pocket-friendly!",
        event_date="2026-12-29",
        event_time="19:30",
        location_text="Natraj Dining Hall, Bapu Bazar, Udaipur",
        city_location_id=udaipur.id,
        college_id=nmims.id,
        organiser_id=rohan.id,
        selected_restaurant_id=restaurant_map["natraj-dining-hall-and-restaurant"].id,
        expected_participants=8,
        total_budget=2000,
        per_person_budget=250,
        veg_requirement="veg_only",
        food_preferences=["Rajasthani", "Thali", "Cake"],
        restaurant_preference="Natraj Dining Hall and Restaurant",
        visibility="public",
    )
    ev3 = Event(
        invite_code="HOSTEL-DOSA99",
        title="Post-Exam South Indian Food Trail",
        category="food_outing",
        description="Exploring Surajpole & University Road dosa spots on a strict ₹150 budget per student.",
        event_date="2026-12-30",
        event_time="13:00",
        location_text="University Rd, Near Ayad Bridge, Udaipur",
        city_location_id=udaipur.id,
        college_id=nmims.id,
        organiser_id=aarav.id,
        selected_restaurant_id=restaurant_map["ruchivantam-authentic-south-indian-restaurant"].id,
        expected_participants=10,
        total_budget=1500,
        per_person_budget=150,
        veg_requirement="veg_only",
        food_preferences=["South Indian", "Budget", "Street Food"],
        restaurant_preference="Ruchivantam | Authentic South Indian Restaurant",
        visibility="public",
    )
    db.add_all([ev1, ev2, ev3])
    db.flush()

    db.add_all([
        EventParticipant(event_id=ev1.id, user_id=meera.id, rsvp_status="going"),
        EventParticipant(event_id=ev1.id, user_id=aarav.id, rsvp_status="going", dietary_note="Veg · iced coffee lover"),
        EventParticipant(event_id=ev2.id, user_id=rohan.id, rsvp_status="going"),
        EventParticipant(event_id=ev2.id, user_id=aarav.id, rsvp_status="going"),
        EventParticipant(event_id=ev2.id, user_id=meera.id, rsvp_status="maybe"),
        EventParticipant(event_id=ev3.id, user_id=aarav.id, rsvp_status="going"),
        EventParticipant(event_id=ev3.id, user_id=rohan.id, rsvp_status="going"),
    ])

    # 9. Community Posts & Discussions
    p1 = Post(
        community_id=comms["cafe-explorers"].id,
        author_id=meera.id,
        restaurant_id=restaurant_map["aosa-bakehouse-roastery"].id,
        post_type="cafe_experience",
        title="Best quiet corner near Fatehpura for reading & coffee?",
        content="Checked out Aosa near UIT Circle this week — love the calm roastery vibe for catching up on assignments without loud music. Anyone up for a Sunday evening coffee meetup?",
        tags=["cafe", "study-friendly", "udaipur"],
    )
    p2 = Post(
        community_id=comms["veg-community"].id,
        author_id=aarav.id,
        restaurant_id=restaurant_map["ruchivantam-authentic-south-indian-restaurant"].id,
        post_type="recommendation",
        title="Pure-veg South Indian spots near University Road",
        content="If you're in Udaipur on a tight student budget, Ruchivantam on University Road and Shankar Madrasi Masala Dosa at Surajpole are solid picks for crisp dosas. Drop your favourite under-₹150 veg meals!",
        tags=["vegetarian", "budget", "south-indian"],
    )
    p3 = Post(
        community_id=comms["nmims-mpstme-campus"].id,
        author_id=rohan.id,
        event_id=ev2.id,
        post_type="announcement",
        title="Welcome NMIMS MPSTME Indore Foodies!",
        content="Remember: our campus community stays anchored at NMIMS MPSTME, Indore even when you switch the food discovery city to Udaipur. Join our upcoming birthday dinner plan or pitch a Super Corridor food crawl!",
        tags=["nmims-mpstme", "indore", "welcome"],
    )
    db.add_all([p1, p2, p3])
    db.flush()

    db.add_all([
        Comment(post_id=p1.id, author_id=aarav.id, content="Count me in! Joining the Sunday Sunset Cafe Meetup RSVP right now."),
        Comment(post_id=p2.id, author_id=meera.id, content="Also add 15 A.D. Bakery for affordable evening tea cake after classes!"),
        Like(post_id=p1.id, user_id=aarav.id),
        Like(post_id=p1.id, user_id=rohan.id),
        Like(post_id=p2.id, user_id=meera.id),
        Like(post_id=p3.id, user_id=aarav.id),
    ])

    # 10. Notifications for demo student
    db.add_all([
        Notification(
            user_id=aarav.id,
            title="Welcome to Swiggy Campus Connect!",
            body="Prototype mode is active. Food discovery is set to Udaipur while your campus community is NMIMS MPSTME, Indore.",
            notif_type="system",
            link="/food",
        ),
        Notification(
            user_id=aarav.id,
            title="New Café Meetup RSVP Open",
            body="Meera invited NMIMS MPSTME students to Sunday Sunset Cafe Meetup at Aosa – Bakehouse & Roastery.",
            notif_type="event",
            link=f"/events/{ev1.id}",
        ),
    ])

    db.commit()
