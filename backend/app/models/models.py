"""Complete relational SQLAlchemy models for Swiggy Campus Connect."""
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    JSON,
)
from sqlalchemy.orm import relationship

from app.database.session import Base


def utcnow():
    return datetime.now(timezone.utc)


class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(64), unique=True, nullable=False, index=True)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    country = Column(String(80), nullable=False, default="India")
    default_area = Column(String(120), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    restaurants = relationship("Restaurant", back_populates="location")


class College(Base):
    __tablename__ = "colleges"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    short_name = Column(String(80), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    address = Column(String(300), nullable=True)
    domain = Column(String(120), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    student_profiles = relationship("StudentProfile", back_populates="college")
    communities = relationship("Community", back_populates="college")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(180), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    role = Column(String(20), nullable=False, default="student", index=True)  # student | admin
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    profile = relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    saved_restaurants = relationship("SavedRestaurant", back_populates="user", cascade="all, delete-orphan")
    ai_conversations = relationship("AIConversation", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    full_name = Column(String(140), nullable=False)
    handle = Column(String(60), unique=True, nullable=True, index=True)
    avatar_url = Column(String(500), nullable=True)
    college_id = Column(Integer, ForeignKey("colleges.id", ondelete="SET NULL"), nullable=True)
    discovery_location_id = Column(Integer, ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)
    course = Column(String(120), nullable=True)
    year = Column(String(40), nullable=True)
    bio = Column(String(400), nullable=True)
    dietary_preference = Column(String(40), nullable=False, default="any")  # veg | non_veg | eggetarian | any
    budget_preference = Column(Integer, nullable=True, default=150)
    food_preferences = Column(JSON, default=list)  # list of strings
    interests = Column(JSON, default=list)  # list of strings
    is_student_verified = Column(Boolean, default=False, nullable=False)
    show_college_publicly = Column(Boolean, default=True, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="profile")
    college = relationship("College", back_populates="student_profiles")
    discovery_location = relationship("Location")


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(160), unique=True, nullable=False, index=True)
    external_swiggy_id = Column(String(120), nullable=True, index=True)
    location_id = Column(Integer, ForeignKey("locations.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(200), nullable=False, index=True)
    category = Column(String(80), nullable=False, index=True)  # Restaurant, Hotel Dining, Cafe, Bakery, Dessert Outlet, Vegetarian Restaurant, Budget Eatery, Street Food, Fine Dining
    cuisines = Column(JSON, default=list, nullable=False)  # ["Rajasthani", "North Indian"]
    description = Column(Text, nullable=True)
    address = Column(String(400), nullable=False)
    area = Column(String(120), nullable=False, index=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    phone = Column(String(40), nullable=True)
    website = Column(String(300), nullable=True)
    price_for_two = Column(Integer, nullable=True)  # INR estimate or verified range midpoint
    price_tier = Column(String(10), nullable=False, default="₹₹")  # ₹ | ₹₹ | ₹₹₹ | ₹₹₹₹
    price_range_label = Column(String(100), nullable=True)
    is_veg_only = Column(Boolean, default=False, nullable=False, index=True)
    has_veg_options = Column(Boolean, default=True, nullable=False)
    rating = Column(Float, nullable=True)  # Only populate when sourced/verified
    rating_source = Column(String(120), nullable=True)
    rating_verified = Column(Boolean, default=False, nullable=False)
    operating_hours = Column(String(200), nullable=True)
    hours_verified = Column(Boolean, default=False, nullable=False)
    is_open_now = Column(Boolean, nullable=True)
    delivery_available = Column(Boolean, default=False, nullable=False)
    dine_in_available = Column(Boolean, default=True, nullable=False)
    swiggy_order_url = Column(String(400), nullable=True)
    tags = Column(JSON, default=list)  # ["study-friendly", "group-friendly", "lakeside", "budget"]
    source = Column(String(200), nullable=False, default="Public web listings (venue verified)")
    data_status = Column(String(60), nullable=False, default="verified_venue_demo_menu")
    # verified_venue_demo_menu | live_swiggy_mcp | sample_demo
    is_verified = Column(Boolean, default=False, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    is_featured = Column(Boolean, default=False, nullable=False)
    last_verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    location = relationship("Location", back_populates="restaurants")
    images = relationship("RestaurantImage", back_populates="restaurant", cascade="all, delete-orphan")
    menus = relationship("RestaurantMenu", back_populates="restaurant", cascade="all, delete-orphan")
    deals = relationship("StudentDeal", back_populates="restaurant", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_restaurants_loc_cat", "location_id", "category"),
    )


class RestaurantImage(Base):
    __tablename__ = "restaurant_images"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False, index=True)
    image_url = Column(String(600), nullable=False)
    caption = Column(String(200), nullable=True)
    attribution = Column(String(200), nullable=True)
    is_authorised = Column(Boolean, default=False, nullable=False)
    is_primary = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    restaurant = relationship("Restaurant", back_populates="images")


class RestaurantMenu(Base):
    __tablename__ = "restaurant_menus"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(120), nullable=False)  # e.g. "Signature Dishes", "Student Combos"
    description = Column(String(300), nullable=True)
    sort_order = Column(Integer, default=0, nullable=False)
    data_source = Column(String(80), nullable=False, default="demo_sample")  # demo_sample | live_swiggy_mcp | admin_verified
    created_at = Column(DateTime, default=utcnow, nullable=False)

    restaurant = relationship("Restaurant", back_populates="menus")
    items = relationship("MenuItem", back_populates="menu", cascade="all, delete-orphan")


class MenuItem(Base):
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True)
    menu_id = Column(Integer, ForeignKey("restaurant_menus.id", ondelete="CASCADE"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(160), nullable=False, index=True)
    description = Column(String(400), nullable=True)
    price = Column(Float, nullable=False, index=True)
    is_veg = Column(Boolean, default=True, nullable=False, index=True)
    is_bestseller = Column(Boolean, default=False, nullable=False)
    is_combo = Column(Boolean, default=False, nullable=False)
    is_filling = Column(Boolean, default=True, nullable=False)
    is_available = Column(Boolean, default=True, nullable=False)
    serves = Column(Integer, default=1, nullable=False)
    tags = Column(JSON, default=list)
    data_source = Column(String(80), nullable=False, default="demo_sample")  # demo_sample | live_swiggy_mcp | admin_verified
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    menu = relationship("RestaurantMenu", back_populates="items")


class StudentDeal(Base):
    __tablename__ = "student_deals"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(180), nullable=False)
    description = Column(String(400), nullable=True)
    deal_type = Column(String(60), nullable=False, default="budget_bucket")
    # under_99 | under_149 | under_199 | combo | veg_special | partner_offer | event_package
    original_price = Column(Float, nullable=True)
    deal_price = Column(Float, nullable=False, index=True)
    estimated_charges = Column(Float, nullable=False, default=0.0)
    is_veg = Column(Boolean, default=True, nullable=False)
    requires_student_verification = Column(Boolean, default=False, nullable=False)
    is_proposed_partner_offer = Column(Boolean, default=True, nullable=False)
    promo_code = Column(String(40), nullable=True)
    valid_until = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    source_label = Column(String(160), nullable=False, default="Prototype / Proposed Student Offer (Demo Data)")
    created_at = Column(DateTime, default=utcnow, nullable=False)

    restaurant = relationship("Restaurant", back_populates="deals")


class SavedRestaurant(Base):
    __tablename__ = "saved_restaurants"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User", back_populates="saved_restaurants")
    restaurant = relationship("Restaurant")

    __table_args__ = (UniqueConstraint("user_id", "restaurant_id", name="uq_user_saved_restaurant"),)


class EventCategory(Base):
    __tablename__ = "event_categories"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(60), unique=True, nullable=False)
    name = Column(String(80), nullable=False)
    icon = Column(String(40), nullable=False, default="sparkles")
    description = Column(String(240), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    invite_code = Column(String(32), unique=True, nullable=False, index=True)
    title = Column(String(180), nullable=False)
    category = Column(String(80), nullable=False, index=True)
    description = Column(Text, nullable=True)
    event_date = Column(String(40), nullable=False)  # YYYY-MM-DD
    event_time = Column(String(20), nullable=False)  # HH:MM
    location_text = Column(String(260), nullable=False)
    city_location_id = Column(Integer, ForeignKey("locations.id", ondelete="SET NULL"), nullable=True)
    college_id = Column(Integer, ForeignKey("colleges.id", ondelete="SET NULL"), nullable=True)
    organiser_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    selected_restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="SET NULL"), nullable=True)
    expected_participants = Column(Integer, nullable=False, default=6)
    total_budget = Column(Float, nullable=True)
    per_person_budget = Column(Float, nullable=True)
    veg_requirement = Column(String(40), nullable=False, default="mixed")  # veg_only | mixed | non_veg_preferred
    food_preferences = Column(JSON, default=list)
    restaurant_preference = Column(String(200), nullable=True)
    visibility = Column(String(20), nullable=False, default="public", index=True)  # public | private
    cover_image_url = Column(String(500), nullable=True)
    status = Column(String(30), nullable=False, default="upcoming")  # upcoming | ongoing | completed | cancelled
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    organiser = relationship("User")
    selected_restaurant = relationship("Restaurant")
    city_location = relationship("Location")
    college = relationship("College")
    participants = relationship("EventParticipant", back_populates="event", cascade="all, delete-orphan")
    food_votes = relationship("EventFoodVote", back_populates="event", cascade="all, delete-orphan")


class EventParticipant(Base):
    __tablename__ = "event_participants"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    rsvp_status = Column(String(20), nullable=False, default="going")  # going | maybe | withdrawn
    dietary_note = Column(String(180), nullable=True)
    joined_at = Column(DateTime, default=utcnow, nullable=False)

    event = relationship("Event", back_populates="participants")
    user = relationship("User")

    __table_args__ = (UniqueConstraint("event_id", "user_id", name="uq_event_participant"),)


class EventFoodVote(Base):
    __tablename__ = "event_food_votes"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    menu_item_id = Column(Integer, ForeignKey("menu_items.id", ondelete="CASCADE"), nullable=True)
    dish_name = Column(String(160), nullable=False)
    estimated_price = Column(Float, nullable=True)
    quantity = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    event = relationship("Event", back_populates="food_votes")
    user = relationship("User")


class Community(Base):
    __tablename__ = "communities"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    name = Column(String(140), nullable=False)
    category = Column(String(60), nullable=False)  # campus | hostel | food_lovers | cafe_explorers | vegetarian | event_groups
    description = Column(String(400), nullable=True)
    college_id = Column(Integer, ForeignKey("colleges.id", ondelete="SET NULL"), nullable=True)
    icon = Column(String(40), default="users", nullable=False)
    is_private = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    college = relationship("College", back_populates="communities")
    memberships = relationship("CommunityMembership", back_populates="community", cascade="all, delete-orphan")
    posts = relationship("Post", back_populates="community", cascade="all, delete-orphan")


class CommunityMembership(Base):
    __tablename__ = "community_memberships"

    id = Column(Integer, primary_key=True, index=True)
    community_id = Column(Integer, ForeignKey("communities.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    joined_at = Column(DateTime, default=utcnow, nullable=False)

    community = relationship("Community", back_populates="memberships")
    user = relationship("User")

    __table_args__ = (UniqueConstraint("community_id", "user_id", name="uq_community_member"),)


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    community_id = Column(Integer, ForeignKey("communities.id", ondelete="CASCADE"), nullable=False, index=True)
    author_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="SET NULL"), nullable=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="SET NULL"), nullable=True)
    post_type = Column(String(40), nullable=False, default="discussion")
    # discussion | recommendation | cafe_experience | announcement | meetup | photo
    title = Column(String(200), nullable=True)
    content = Column(Text, nullable=False)
    image_url = Column(String(500), nullable=True)
    tags = Column(JSON, default=list)
    is_hidden = Column(Boolean, default=False, nullable=False)
    moderation_note = Column(String(300), nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    community = relationship("Community", back_populates="posts")
    author = relationship("User")
    restaurant = relationship("Restaurant")
    event = relationship("Event")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")
    likes = relationship("Like", back_populates="post", cascade="all, delete-orphan")


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False, index=True)
    author_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    is_hidden = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    post = relationship("Post", back_populates="comments")
    author = relationship("User")


class Like(Base):
    __tablename__ = "likes"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    post = relationship("Post", back_populates="likes")

    __table_args__ = (UniqueConstraint("post_id", "user_id", name="uq_post_like"),)


class SavedPost(Base):
    __tablename__ = "saved_posts"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    __table_args__ = (UniqueConstraint("post_id", "user_id", name="uq_saved_post"),)


class ContentReport(Base):
    __tablename__ = "content_reports"

    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), nullable=True)
    comment_id = Column(Integer, ForeignKey("comments.id", ondelete="CASCADE"), nullable=True)
    reason = Column(String(200), nullable=False)
    details = Column(Text, nullable=True)
    status = Column(String(30), nullable=False, default="open")  # open | reviewed | dismissed | action_taken
    reviewed_by_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)


class UserBlock(Base):
    __tablename__ = "user_blocks"

    id = Column(Integer, primary_key=True, index=True)
    blocker_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    blocked_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    __table_args__ = (UniqueConstraint("blocker_id", "blocked_user_id", name="uq_user_block"),)


class AIConversation(Base):
    __tablename__ = "ai_conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    session_token = Column(String(80), nullable=False, index=True)
    title = Column(String(160), default="BiteMate Chat", nullable=False)
    location_slug = Column(String(64), default="udaipur", nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="ai_conversations")
    messages = relationship("AIMessage", back_populates="conversation", cascade="all, delete-orphan")


class AIMessage(Base):
    __tablename__ = "ai_messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("ai_conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user | assistant
    content = Column(Text, nullable=False)
    meta = Column(JSON, default=dict)  # intent, extracted params, recommendations, source mode
    created_at = Column(DateTime, default=utcnow, nullable=False)

    conversation = relationship("AIConversation", back_populates="messages")


class OrderReference(Base):
    __tablename__ = "order_references"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id", ondelete="SET NULL"), nullable=True)
    mode = Column(String(20), nullable=False, default="demo")  # demo | live
    external_order_id = Column(String(120), nullable=True)
    items_snapshot = Column(JSON, default=list)
    subtotal = Column(Float, nullable=False, default=0.0)
    taxes_and_charges = Column(Float, nullable=False, default=0.0)
    discount = Column(Float, nullable=False, default=0.0)
    total = Column(Float, nullable=False, default=0.0)
    status = Column(String(40), nullable=False, default="preview")  # preview | awaiting_confirmation | submitted_live | cancelled
    note = Column(String(300), nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(160), nullable=False)
    body = Column(String(320), nullable=False)
    notif_type = Column(String(40), default="info", nullable=False)  # deal | event | community | system
    link = Column(String(240), nullable=True)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    user = relationship("User", back_populates="notifications")


class MCPConnectionLog(Base):
    __tablename__ = "mcp_connection_logs"

    id = Column(Integer, primary_key=True, index=True)
    mode = Column(String(20), nullable=False)
    event = Column(String(100), nullable=False)
    status = Column(String(40), nullable=False)
    detail = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)
