export interface LocationItem {
  id: number;
  slug: string;
  city: string;
  state: string;
  country: string;
  default_area?: string;
  is_default: boolean;
}

export interface CollegeItem {
  id: number;
  slug: string;
  name: string;
  short_name: string;
  city: string;
  state: string;
  address?: string;
  is_default: boolean;
}

export interface UserProfile {
  full_name: string;
  handle?: string | null;
  avatar_url?: string | null;
  college_id?: number | null;
  college_name?: string | null;
  college_city?: string | null;
  discovery_location_id?: number | null;
  discovery_location_slug: string;
  discovery_location_city: string;
  course?: string | null;
  year?: string | null;
  bio?: string | null;
  dietary_preference: string;
  budget_preference?: number;
  food_preferences: string[];
  interests: string[];
  is_student_verified: boolean;
  show_college_publicly: boolean;
}

export interface User {
  id: number;
  email: string;
  role: 'student' | 'admin';
  is_active: boolean;
  profile: UserProfile | null;
}

export interface PublicUser {
  id: number;
  full_name: string;
  handle?: string | null;
  avatar_url?: string | null;
  college_name?: string | null;
  course?: string | null;
  year?: string | null;
  dietary_preference?: string;
  is_student_verified?: boolean;
}

export interface MenuItemDTO {
  id: number;
  menu_id: number;
  restaurant_id: number;
  name: string;
  description?: string | null;
  price: number;
  is_veg: boolean;
  is_bestseller: boolean;
  is_combo: boolean;
  is_filling: boolean;
  is_available: boolean;
  serves: number;
  data_source: string;
}

export interface RestaurantMenuDTO {
  id: number;
  name: string;
  description?: string | null;
  data_source: string;
  items: MenuItemDTO[];
}

export interface DealDTO {
  id: number;
  restaurant_id: number;
  title: string;
  description?: string | null;
  deal_type: string;
  original_price?: number | null;
  deal_price: number;
  estimated_charges: number;
  estimated_total: number;
  is_veg: boolean;
  requires_student_verification: boolean;
  is_proposed_partner_offer: boolean;
  promo_code?: string | null;
  is_active: boolean;
  source_label: string;
  restaurant?: {
    id: number;
    name: string;
    area: string;
    category: string;
    cuisines: string[];
    is_veg_only: boolean;
  };
}

export interface RestaurantDTO {
  id: number;
  slug: string;
  location_id: number;
  city?: string | null;
  location_slug?: string | null;
  name: string;
  category: string;
  cuisines: string[];
  description?: string | null;
  address: string;
  area: string;
  phone?: string | null;
  website?: string | null;
  price_for_two?: number | null;
  price_tier: string;
  price_range_label?: string | null;
  lowest_demo_item_price?: number | null;
  is_veg_only: boolean;
  has_veg_options: boolean;
  rating?: number | null;
  rating_source?: string | null;
  rating_verified: boolean;
  operating_hours?: string | null;
  hours_verified: boolean;
  is_open_now?: boolean | null;
  delivery_available: boolean;
  dine_in_available: boolean;
  swiggy_order_url?: string | null;
  tags: string[];
  source: string;
  data_status: string;
  is_verified: boolean;
  is_active: boolean;
  is_featured: boolean;
  last_verified_at?: string | null;
  primary_image_url?: string | null;
  images: Array<{
    id: number;
    image_url: string;
    caption?: string;
    attribution?: string;
    is_authorised: boolean;
    is_primary: boolean;
  }>;
  is_saved: boolean;
  deals: DealDTO[];
  menus?: RestaurantMenuDTO[];
}

export interface EventDTO {
  id: number;
  invite_code: string;
  title: string;
  category: string;
  description?: string | null;
  event_date: string;
  event_time: string;
  location_text: string;
  city_name?: string | null;
  college_name?: string | null;
  organiser_id: number;
  organiser?: PublicUser | null;
  selected_restaurant_id?: number | null;
  selected_restaurant?: {
    id: number;
    name: string;
    area: string;
    category: string;
    price_for_two?: number | null;
  } | null;
  expected_participants: number;
  participants_count: number;
  total_budget?: number | null;
  per_person_budget?: number | null;
  veg_requirement: string;
  food_preferences: string[];
  restaurant_preference?: string | null;
  visibility: 'public' | 'private';
  status: string;
  my_rsvp?: string | null;
  is_organiser: boolean;
  participants?: Array<{
    id: number;
    user: PublicUser;
    rsvp_status: string;
    dietary_note?: string | null;
  }>;
  food_votes?: Array<{
    id: number;
    menu_item_id?: number | null;
    dish_name: string;
    estimated_price?: number | null;
    quantity: number;
    user: PublicUser;
  }>;
}

export interface CommunityDTO {
  id: number;
  slug: string;
  name: string;
  category: string;
  description?: string | null;
  college_name?: string | null;
  college_city?: string | null;
  icon: string;
  is_private: boolean;
  member_count: number;
  post_count: number;
  is_joined: boolean;
}

export interface PostDTO {
  id: number;
  community_id: number;
  community_name?: string | null;
  community_slug?: string | null;
  author: PublicUser;
  post_type: string;
  title?: string | null;
  content: string;
  image_url?: string | null;
  tags: string[];
  restaurant?: { id: number; name: string; area: string; category: string } | null;
  event?: { id: number; title: string; event_date: string; category: string } | null;
  like_count: number;
  comment_count: number;
  is_liked: boolean;
  is_saved: boolean;
  comments: Array<{
    id: number;
    post_id: number;
    author: PublicUser;
    content: string;
    created_at?: string;
  }>;
  created_at?: string;
}

export interface MCPStatusDTO {
  requested_mode: 'demo' | 'live';
  effective_mode: 'demo' | 'live';
  is_live: boolean;
  mode_label: string;
  endpoint: string;
  oauth: {
    authenticated: boolean;
    client_registered: boolean;
    scope?: string | null;
    redirect_uri: string;
    token_exposed_to_frontend: boolean;
  };
  discovered_tools_count: number;
  last_probe?: any;
  note: string;
}

export interface CartDTO {
  source_mode: string;
  is_live: boolean;
  label: string;
  restaurant_id: number | null;
  restaurant_name: string | null;
  items: Array<{
    item_id: string;
    item_name: string;
    price: number;
    quantity: number;
    is_veg: boolean;
  }>;
  subtotal: number;
  taxes_and_packaging_estimate: number;
  delivery_fee_estimate: number;
  discount: number;
  total_estimate: number;
  coupon_applied: string | null;
  available_demo_coupons: Array<{ code: string; label: string; eligible: boolean }>;
}
