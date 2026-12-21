"""Pydantic v2 request and response schemas with strict validation."""
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=180)
    password: str = Field(..., min_length=6, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=140)
    college_id: Optional[int] = None
    discovery_location_id: Optional[int] = None
    course: Optional[str] = Field(default=None, max_length=120)
    year: Optional[str] = Field(default=None, max_length=40)
    dietary_preference: str = Field(default="any")

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        v = v.strip().lower()
        if "@" not in v or "." not in v.split("@")[-1]:
            raise ValueError("Please enter a valid email address.")
        return v


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=180)
    password: str = Field(..., min_length=1, max_length=128)


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=140)
    handle: Optional[str] = Field(default=None, max_length=60)
    avatar_url: Optional[str] = Field(default=None, max_length=500)
    college_id: Optional[int] = None
    discovery_location_id: Optional[int] = None
    course: Optional[str] = Field(default=None, max_length=120)
    year: Optional[str] = Field(default=None, max_length=40)
    bio: Optional[str] = Field(default=None, max_length=400)
    dietary_preference: Optional[str] = None
    budget_preference: Optional[int] = Field(default=None, ge=30, le=10000)
    food_preferences: Optional[list[str]] = None
    interests: Optional[list[str]] = None
    show_college_publicly: Optional[bool] = None


class LocationSwitchRequest(BaseModel):
    location_slug: str


class RestaurantCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    location_id: int
    category: str = Field(..., min_length=2, max_length=80)
    cuisines: list[str] = Field(default_factory=list)
    description: Optional[str] = None
    address: str = Field(..., min_length=4, max_length=400)
    area: str = Field(..., min_length=2, max_length=120)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    price_for_two: Optional[int] = Field(default=None, ge=20, le=50000)
    price_tier: str = Field(default="₹₹")
    price_range_label: Optional[str] = None
    is_veg_only: bool = False
    has_veg_options: bool = True
    rating: Optional[float] = Field(default=None, ge=0, le=5)
    rating_source: Optional[str] = None
    rating_verified: bool = False
    operating_hours: Optional[str] = None
    hours_verified: bool = False
    is_open_now: Optional[bool] = None
    delivery_available: bool = False
    dine_in_available: bool = True
    swiggy_order_url: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    source: str = "Admin Entry"
    data_status: str = "verified_venue_demo_menu"
    is_verified: bool = False
    is_active: bool = True
    is_featured: bool = False


class RestaurantUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=200)
    category: Optional[str] = None
    cuisines: Optional[list[str]] = None
    description: Optional[str] = None
    address: Optional[str] = None
    area: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    price_for_two: Optional[int] = Field(default=None, ge=20, le=50000)
    price_tier: Optional[str] = None
    price_range_label: Optional[str] = None
    is_veg_only: Optional[bool] = None
    has_veg_options: Optional[bool] = None
    rating: Optional[float] = Field(default=None, ge=0, le=5)
    rating_source: Optional[str] = None
    rating_verified: Optional[bool] = None
    operating_hours: Optional[str] = None
    hours_verified: Optional[bool] = None
    is_open_now: Optional[bool] = None
    delivery_available: Optional[bool] = None
    dine_in_available: Optional[bool] = None
    swiggy_order_url: Optional[str] = None
    tags: Optional[list[str]] = None
    source: Optional[str] = None
    is_verified: Optional[bool] = None
    is_active: Optional[bool] = None
    is_featured: Optional[bool] = None


class RestaurantImageCreateRequest(BaseModel):
    image_url: str = Field(..., min_length=4, max_length=600)
    caption: Optional[str] = None
    attribution: Optional[str] = None
    is_authorised: bool = True
    is_primary: bool = True


class MenuItemCreateRequest(BaseModel):
    menu_id: Optional[int] = None
    menu_name: str = "Signature Menu"
    name: str = Field(..., min_length=2, max_length=160)
    description: Optional[str] = None
    price: float = Field(..., gt=0, le=50000)
    is_veg: bool = True
    is_bestseller: bool = False
    is_combo: bool = False
    is_filling: bool = True
    is_available: bool = True
    serves: int = Field(default=1, ge=1, le=20)
    tags: list[str] = Field(default_factory=list)
    data_source: str = "admin_verified"


class MenuItemUpdateRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(default=None, gt=0, le=50000)
    is_veg: Optional[bool] = None
    is_bestseller: Optional[bool] = None
    is_combo: Optional[bool] = None
    is_filling: Optional[bool] = None
    is_available: Optional[bool] = None
    serves: Optional[int] = Field(default=None, ge=1, le=20)


class DealCreateRequest(BaseModel):
    restaurant_id: int
    title: str = Field(..., min_length=3, max_length=180)
    description: Optional[str] = None
    deal_type: str = "under_149"
    original_price: Optional[float] = Field(default=None, ge=0)
    deal_price: float = Field(..., gt=0)
    estimated_charges: float = Field(default=0.0, ge=0)
    is_veg: bool = True
    requires_student_verification: bool = False
    is_proposed_partner_offer: bool = True
    promo_code: Optional[str] = None
    source_label: str = "Prototype / Proposed Student Offer (Demo Data)"
    is_active: bool = True


class BudgetRecommendationRequest(BaseModel):
    query: str = Field(default="", max_length=400)
    max_budget: Optional[float] = Field(default=150, gt=0, le=20000)
    veg_only: Optional[bool] = None
    location_slug: str = "udaipur"
    people_count: int = Field(default=1, ge=1, le=50)
    limit: int = Field(default=8, ge=1, le=25)


class EventCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=180)
    category: str = Field(..., min_length=2, max_length=80)
    description: Optional[str] = None
    event_date: str = Field(..., min_length=8, max_length=40)
    event_time: str = Field(..., min_length=3, max_length=20)
    location_text: str = Field(..., min_length=2, max_length=260)
    city_location_id: Optional[int] = None
    college_id: Optional[int] = None
    selected_restaurant_id: Optional[int] = None
    expected_participants: int = Field(default=6, ge=2, le=200)
    total_budget: Optional[float] = Field(default=None, ge=0)
    per_person_budget: Optional[float] = Field(default=None, ge=0)
    veg_requirement: str = "mixed"
    food_preferences: list[str] = Field(default_factory=list)
    restaurant_preference: Optional[str] = None
    visibility: str = "public"


class EventUpdateRequest(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[str] = None
    event_time: Optional[str] = None
    location_text: Optional[str] = None
    selected_restaurant_id: Optional[int] = None
    expected_participants: Optional[int] = Field(default=None, ge=2, le=200)
    total_budget: Optional[float] = Field(default=None, ge=0)
    per_person_budget: Optional[float] = Field(default=None, ge=0)
    veg_requirement: Optional[str] = None
    food_preferences: Optional[list[str]] = None
    restaurant_preference: Optional[str] = None
    visibility: Optional[str] = None
    status: Optional[str] = None


class EventRSVPRequest(BaseModel):
    rsvp_status: str = Field(default="going")  # going | maybe | withdrawn
    dietary_note: Optional[str] = Field(default=None, max_length=180)


class EventFoodVoteRequest(BaseModel):
    menu_item_id: Optional[int] = None
    dish_name: str = Field(..., min_length=2, max_length=160)
    estimated_price: Optional[float] = Field(default=None, ge=0)
    quantity: int = Field(default=1, ge=1, le=20)


class PostCreateRequest(BaseModel):
    community_id: int
    post_type: str = "discussion"
    title: Optional[str] = Field(default=None, max_length=200)
    content: str = Field(..., min_length=3, max_length=2500)
    restaurant_id: Optional[int] = None
    event_id: Optional[int] = None
    image_url: Optional[str] = Field(default=None, max_length=500)
    tags: list[str] = Field(default_factory=list)


class CommentCreateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)


class ReportCreateRequest(BaseModel):
    post_id: Optional[int] = None
    comment_id: Optional[int] = None
    reason: str = Field(..., min_length=3, max_length=200)
    details: Optional[str] = Field(default=None, max_length=1000)


class ReportResolveRequest(BaseModel):
    status: str  # reviewed | dismissed | action_taken
    hide_content: bool = False
    moderation_note: Optional[str] = None


class EventCategoryCreateRequest(BaseModel):
    slug: str = Field(..., min_length=2, max_length=60)
    name: str = Field(..., min_length=2, max_length=80)
    icon: str = "sparkles"
    description: Optional[str] = None


class BiteMateChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    conversation_id: Optional[int] = None
    session_token: Optional[str] = None
    location_slug: str = "udaipur"
    veg_only: Optional[bool] = None
    budget_hint: Optional[float] = None


class MCPModeRequest(BaseModel):
    mode: str  # demo | live


class MCPCartAddRequest(BaseModel):
    restaurant_id: int
    restaurant_name: str
    item_id: str
    item_name: str
    price: float = Field(..., gt=0)
    quantity: int = Field(default=1, ge=1, le=20)
    is_veg: bool = True
    address_id: Optional[str] = None


class MCPOrderConfirmRequest(BaseModel):
    explicit_confirmation: bool = False
    address_id: Optional[str] = None
    payment_method: str = "COD"
    note: Optional[str] = None


class UserRoleUpdateRequest(BaseModel):
    role: Optional[str] = None
    is_active: Optional[bool] = None


class ApiMessage(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    message: str
    data: Optional[Any] = None
