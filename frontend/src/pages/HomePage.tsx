import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Search,
  Sparkles,
  CalendarPlus,
  ArrowRight,
  GraduationCap,
  Coffee,
  Percent,
  Users,
  MessageSquare,
  Heart,
  MapPin,
} from 'lucide-react';
import { motion } from 'framer-motion';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';
import { DealDTO, EventDTO, PostDTO, RestaurantDTO } from '../types';
import { RestaurantCard } from '../components/RestaurantCard';

const DEAL_COLLECTIONS = [
  { label: 'Under ₹99', subtitle: 'Everyday steals', filter: 'under_99', color: 'from-orange-50 to-amber-50 border-orange-200/70' },
  { label: 'Under ₹149', subtitle: 'Filling meals', filter: 'under_149', color: 'from-emerald-50 to-teal-50 border-emerald-200/70' },
  { label: 'Under ₹199', subtitle: 'Thalis & bowls', filter: 'under_199', color: 'from-sky-50 to-indigo-50 border-sky-200/70' },
  { label: 'Pure Veg', subtitle: 'Veg favourites', filter: 'veg_special', color: 'from-lime-50 to-emerald-50 border-lime-200/70' },
  { label: 'Cafe Combos', subtitle: 'Coffee & bakes', filter: 'combo', color: 'from-amber-50 to-orange-50 border-amber-200/70' },
  { label: 'Event Bundles', subtitle: 'Party packages', filter: 'event_package', color: 'from-rose-50 to-orange-50 border-rose-200/70' },
];

const AI_QUICK_PROMPTS = [
  'Find good vegetarian food under ₹150.',
  'Suggest vegetarian meals.',
  'Find a cafe for friends.',
  'Plan a birthday celebration for ₹2,000.',
];

export const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const { user, discoveryLocationSlug, discoveryLocationCity, campusName, openBiteMate, showToast, setAuthModalOpen } = useApp();

  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any | null>(null);
  const [popular, setPopular] = useState<RestaurantDTO[]>([]);
  const [cafes, setCafes] = useState<RestaurantDTO[]>([]);
  const [deals, setDeals] = useState<DealDTO[]>([]);
  const [events, setEvents] = useState<EventDTO[]>([]);
  const [posts, setPosts] = useState<PostDTO[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    setLoading(true);
    Promise.all([
      apiRequest<{ results: RestaurantDTO[] }>(`/api/restaurants?location=${discoveryLocationSlug}&limit=6`),
      apiRequest<{ results: RestaurantDTO[] }>(`/api/restaurants?location=${discoveryLocationSlug}&category=cafes&limit=4`),
      apiRequest<{ deals: DealDTO[] }>(`/api/deals?location=${discoveryLocationSlug}`),
      apiRequest<EventDTO[]>('/api/events'),
      apiRequest<{ posts: PostDTO[] }>('/api/community/posts?limit=3'),
    ])
      .then(([popRes, cafeRes, dealRes, evRes, postRes]) => {
        if (!active) return;
        setPopular(popRes.results || []);
        setCafes(cafeRes.results || []);
        setDeals(dealRes.deals || []);
        setEvents(evRes || []);
        setPosts(postRes.posts || []);
      })
      .catch(() => {})
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [discoveryLocationSlug]);

  useEffect(() => {
    const q = searchQuery.trim();
    if (q.length < 2) {
      setSearchResults(null);
      return;
    }
    const timer = setTimeout(() => {
      apiRequest(`/api/search?q=${encodeURIComponent(q)}&location=${discoveryLocationSlug}`)
        .then(setSearchResults)
        .catch(() => {});
    }, 240);
    return () => clearTimeout(timer);
  }, [searchQuery, discoveryLocationSlug]);

  const handleToggleSave = async (id: number) => {
    if (!user) {
      setAuthModalOpen(true);
      return;
    }
    try {
      const res = await apiRequest<{ saved: boolean; message: string }>(`/api/restaurants/${id}/save`, {
        method: 'POST',
      });
      const update = (list: RestaurantDTO[]) => list.map((r) => (r.id === id ? { ...r, is_saved: res.saved } : r));
      setPopular(update);
      setCafes(update);
      showToast(res.message, 'success');
    } catch (e: any) {
      showToast(e.message, 'error');
    }
  };

  const firstName = user?.profile?.full_name?.split(' ')[0] || 'Foodie';

  return (
    <div className="mx-auto max-w-7xl px-4 md:px-6 py-6 md:py-8 space-y-10">
      {/* A + B: Warm Hero Greeting & Prominent Search */}
      <motion.section
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35 }}
        className="relative overflow-hidden rounded-[2rem] bg-gradient-to-br from-[#FFF4E8] via-white to-[#FFF8F1] border border-brand-100 p-6 md:p-10 shadow-card"
      >
        <div className="max-w-2xl">
          <div className="flex flex-wrap items-center gap-2 mb-4">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white px-3 py-1 text-xs font-semibold text-charcoal border border-black/5 shadow-sm">
              <MapPin className="w-3.5 h-3.5 text-brand-500" /> Exploring {discoveryLocationCity}
            </span>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-brand-50 px-3 py-1 text-xs font-semibold text-brand-700 border border-brand-100">
              <GraduationCap className="w-3.5 h-3.5" /> {campusName}
            </span>
          </div>

          <h1 className="text-3xl md:text-5xl font-extrabold tracking-tight text-charcoal leading-[1.12]">
            Hey {firstName},<br />
            good food just got <span className="text-brand-500">student-friendly.</span>
          </h1>
          <p className="mt-3 text-sm md:text-base text-muted max-w-xl">
            Discover real eateries in {discoveryLocationCity}, unlock budget meal plans, organise group dinners with friends, and stay connected with {campusName}.
          </p>

          {/* Prominent Search */}
          <div className="relative mt-6">
            <div className="flex items-center gap-3 rounded-2xl bg-white px-4 py-3.5 shadow-card border border-black/10 focus-within:border-brand-500 focus-within:ring-4 focus-within:ring-brand-100 transition">
              <Search className="w-5 h-5 text-brand-500 shrink-0" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && searchQuery.trim()) {
                    navigate(`/food?search=${encodeURIComponent(searchQuery.trim())}`);
                  }
                }}
                placeholder="What are you craving today?"
                className="w-full bg-transparent text-sm md:text-base outline-none text-charcoal placeholder:text-muted/75"
              />
              {searchQuery && (
                <button
                  onClick={() => navigate(`/food?search=${encodeURIComponent(searchQuery.trim())}`)}
                  className="shrink-0 rounded-xl bg-brand-500 px-4 py-2 text-xs font-bold text-white hover:bg-brand-600"
                >
                  Search
                </button>
              )}
            </div>

            {/* Live Universal Search Dropdown */}
            {searchResults && (
              <div className="absolute left-0 right-0 mt-2 z-30 rounded-3xl bg-white p-4 shadow-floating border border-black/10 max-h-96 overflow-y-auto space-y-4">
                {searchResults.restaurants?.length > 0 && (
                  <div>
                    <p className="text-[11px] font-bold uppercase tracking-wider text-muted mb-2">Places</p>
                    <div className="space-y-1.5">
                      {searchResults.restaurants.map((r: RestaurantDTO) => (
                        <Link
                          key={r.id}
                          to={`/food/${r.id}`}
                          className="flex items-center justify-between rounded-xl px-3 py-2 hover:bg-ivory transition"
                        >
                          <div>
                            <p className="text-sm font-bold text-charcoal">{r.name}</p>
                            <p className="text-xs text-muted">{r.category} · {r.area}</p>
                          </div>
                          <ArrowRight className="w-4 h-4 text-brand-500" />
                        </Link>
                      ))}
                    </div>
                  </div>
                )}
                {searchResults.dishes?.length > 0 && (
                  <div>
                    <p className="text-[11px] font-bold uppercase tracking-wider text-muted mb-2">Dishes (Demo Menu)</p>
                    <div className="space-y-1">
                      {searchResults.dishes.map((d: any) => (
                        <Link
                          key={d.id}
                          to={`/food/${d.restaurant_id}#menu`}
                          className="flex items-center justify-between rounded-xl px-3 py-2 hover:bg-ivory text-xs"
                        >
                          <span><strong>{d.name}</strong> at {d.restaurant_name}</span>
                          <span className="font-bold text-brand-600">₹{Math.round(d.price)}</span>
                        </Link>
                      ))}
                    </div>
                  </div>
                )}
                {searchResults.events?.length > 0 && (
                  <div>
                    <p className="text-[11px] font-bold uppercase tracking-wider text-muted mb-2">Events</p>
                    {searchResults.events.map((ev: EventDTO) => (
                      <Link
                        key={ev.id}
                        to={`/events/${ev.id}`}
                        className="block rounded-xl px-3 py-2 hover:bg-ivory text-xs font-semibold text-charcoal"
                      >
                        {ev.title} · <span className="text-muted font-normal">{ev.event_date}</span>
                      </Link>
                    ))}
                  </div>
                )}
                {!searchResults.restaurants?.length && !searchResults.dishes?.length && !searchResults.events?.length && (
                  <p className="text-center text-xs text-muted py-3">No direct matches found in {discoveryLocationCity}.</p>
                )}
              </div>
            )}
          </div>

          {/* H: BiteMate Quick AI Prompts */}
          <div className="mt-5 flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1 text-xs font-bold text-charcoal">
              <Sparkles className="w-3.5 h-3.5 text-brand-500" /> Ask BiteMate:
            </span>
            {AI_QUICK_PROMPTS.map((prompt) => (
              <button
                key={prompt}
                type="button"
                onClick={() => openBiteMate(prompt)}
                className="rounded-full bg-white px-3 py-1.5 text-xs font-semibold text-charcoal/85 border border-black/10 hover:border-brand-400 hover:bg-brand-50 hover:text-brand-700 transition shadow-sm"
              >
                {prompt}
              </button>
            ))}
          </div>
        </div>
      </motion.section>

      {/* C: Student Savers Food Deals */}
      <section>
        <div className="flex items-end justify-between gap-4 mb-4">
          <div>
            <p className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-brand-600">
              <Percent className="w-3.5 h-3.5" /> Student Savers
            </p>
            <h2 className="mt-1 text-2xl font-extrabold text-charcoal">Meals that love your budget</h2>
          </div>
          <Link to="/savers" className="text-xs font-bold text-brand-600 hover:underline flex items-center gap-1 shrink-0">
            Open Budget Engine <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
          {DEAL_COLLECTIONS.map((col) => (
            <Link
              key={col.filter}
              to={`/savers?type=${col.filter}`}
              className={`rounded-2xl border bg-gradient-to-br p-4 transition hover:-translate-y-0.5 hover:shadow-card ${col.color}`}
            >
              <p className="font-extrabold text-base text-charcoal">{col.label}</p>
              <p className="mt-0.5 text-xs text-muted">{col.subtitle}</p>
            </Link>
          ))}
        </div>

        {deals.length > 0 && (
          <div className="mt-4 flex gap-3 overflow-x-auto no-scrollbar pb-2">
            {deals.slice(0, 6).map((d) => (
              <Link
                key={d.id}
                to={`/food/${d.restaurant_id}#menu`}
                className="min-w-[260px] rounded-2xl bg-white border border-black/[0.06] p-4 shadow-card hover:shadow-cardHover transition"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="rounded-full bg-brand-50 px-2.5 py-0.5 text-[10px] font-bold text-brand-700">
                    Proposed Offer (Demo)
                  </span>
                  {d.is_veg && <span className="h-2.5 w-2.5 rounded-full bg-emerald-600" title="Vegetarian" />}
                </div>
                <p className="mt-2 font-bold text-sm text-charcoal line-clamp-1">{d.title}</p>
                <p className="text-xs text-muted line-clamp-1">{d.restaurant?.name}</p>
                <div className="mt-3 flex items-baseline gap-2">
                  <span className="text-lg font-extrabold text-charcoal">₹{Math.round(d.deal_price)}</span>
                  {d.original_price && (
                    <span className="text-xs text-muted line-through">₹{Math.round(d.original_price)}</span>
                  )}
                  <span className="ml-auto text-[10px] text-muted">+~₹{Math.round(d.estimated_charges)} est.</span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>

      {/* D: Popular Around You */}
      <section>
        <div className="flex items-end justify-between gap-4 mb-5">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-brand-600">
              Verified Venues · {discoveryLocationCity}
            </p>
            <h2 className="mt-1 text-2xl font-extrabold text-charcoal">Popular around you</h2>
          </div>
          <Link to="/food" className="text-xs font-bold text-brand-600 hover:underline flex items-center gap-1 shrink-0">
            Explore all food <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-80 rounded-3xl bg-cream animate-pulse" />
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {popular.map((r) => (
              <RestaurantCard key={r.id} restaurant={r} onToggleSave={handleToggleSave} />
            ))}
          </div>
        )}
      </section>

      {/* F: Organise Something CTA — Plan With Friends */}
      <section className="rounded-[2rem] bg-charcoal text-white p-6 md:p-10 overflow-hidden relative shadow-card">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div className="max-w-xl">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-brand-500/20 px-3 py-1 text-xs font-bold text-brand-300 border border-brand-500/30">
              <CalendarPlus className="w-3.5 h-3.5" /> Plan With Friends
            </span>
            <h2 className="mt-3 text-2xl md:text-3xl font-extrabold leading-tight">
              Organise birthdays, hostel dinners & cafe meetups — zero WhatsApp chaos.
            </h2>
            <p className="mt-2 text-sm text-white/75">
              Set a group budget, share a unique invite link, track RSVPs, vote on dishes, and hand off to Swiggy ordering when you're ready.
            </p>
          </div>
          <div className="flex flex-wrap gap-3 shrink-0">
            <Link
              to="/events?create=1"
              className="inline-flex items-center gap-2 rounded-2xl bg-brand-500 px-5 py-3 text-sm font-bold text-white shadow-sm hover:bg-brand-600 transition"
            >
              <CalendarPlus className="w-4 h-4" /> Organise Something
            </Link>
            <Link
              to="/events"
              className="inline-flex items-center gap-2 rounded-2xl bg-white/10 px-5 py-3 text-sm font-semibold text-white hover:bg-white/20 transition"
            >
              Browse Meetups
            </Link>
          </div>
        </div>
      </section>

      {/* E: Explore Cafes */}
      {cafes.length > 0 && (
        <section>
          <div className="flex items-end justify-between gap-4 mb-5">
            <div>
              <p className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-brand-600">
                <Coffee className="w-3.5 h-3.5" /> Hangout & Study Spots
              </p>
              <h2 className="mt-1 text-2xl font-extrabold text-charcoal">Explore cafes & bakeries</h2>
            </div>
            <Link to="/food?category=cafes" className="text-xs font-bold text-brand-600 hover:underline flex items-center gap-1 shrink-0">
              See all cafes <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            {cafes.map((r) => (
              <RestaurantCard key={r.id} restaurant={r} onToggleSave={handleToggleSave} />
            ))}
          </div>
        </section>
      )}

      {/* G: Campus Community Highlights & Upcoming Meetups */}
      <section className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        <div className="lg:col-span-3 space-y-4">
          <div className="flex items-end justify-between">
            <div>
              <p className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-brand-600">
                <Users className="w-3.5 h-3.5" /> {campusName}
              </p>
              <h2 className="mt-1 text-2xl font-extrabold text-charcoal">Campus discussions</h2>
            </div>
            <Link to="/community" className="text-xs font-bold text-brand-600 hover:underline flex items-center gap-1">
              Open Community <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          <div className="space-y-3">
            {posts.map((p) => (
              <Link
                key={p.id}
                to="/community"
                className="block rounded-3xl bg-white border border-black/[0.06] p-5 shadow-card hover:shadow-cardHover transition"
              >
                <div className="flex items-center gap-2 text-xs text-muted">
                  <span className="font-bold text-charcoal">{p.author.full_name}</span>
                  <span>·</span>
                  <span className="rounded-full bg-cream px-2 py-0.5 text-[10px] font-semibold text-charcoal/80">
                    {p.community_name}
                  </span>
                </div>
                {p.title && <h3 className="mt-2 font-bold text-sm text-charcoal">{p.title}</h3>}
                <p className="mt-1 text-xs text-muted line-clamp-2">{p.content}</p>
                <div className="mt-3 flex items-center gap-4 text-[11px] font-semibold text-muted">
                  <span className="inline-flex items-center gap-1"><Heart className="w-3.5 h-3.5" /> {p.like_count}</span>
                  <span className="inline-flex items-center gap-1"><MessageSquare className="w-3.5 h-3.5" /> {p.comment_count}</span>
                </div>
              </Link>
            ))}
          </div>
        </div>

        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-end justify-between">
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-brand-600">Upcoming</p>
              <h2 className="mt-1 text-2xl font-extrabold text-charcoal">Open meetups</h2>
            </div>
            <Link to="/events" className="text-xs font-bold text-brand-600 hover:underline flex items-center gap-1">
              View all <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
          <div className="space-y-3">
            {events.slice(0, 3).map((ev) => (
              <Link
                key={ev.id}
                to={`/events/${ev.id}`}
                className="block rounded-3xl bg-white border border-black/[0.06] p-4 shadow-card hover:shadow-cardHover transition"
              >
                <div className="flex items-center justify-between text-[11px] font-semibold">
                  <span className="rounded-full bg-brand-50 px-2.5 py-0.5 text-brand-700 capitalize">
                    {ev.category.replace('_', ' ')}
                  </span>
                  <span className="text-muted">{ev.event_date} · {ev.event_time}</span>
                </div>
                <p className="mt-2 font-bold text-sm text-charcoal">{ev.title}</p>
                <p className="mt-0.5 text-xs text-muted line-clamp-1">{ev.location_text}</p>
                <div className="mt-3 flex items-center justify-between text-xs">
                  <span className="text-muted font-medium">
                    {ev.participants_count}/{ev.expected_participants} joined
                  </span>
                  {ev.per_person_budget && (
                    <span className="font-bold text-charcoal">~₹{Math.round(ev.per_person_budget)}/person</span>
                  )}
                </div>
              </Link>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
};
