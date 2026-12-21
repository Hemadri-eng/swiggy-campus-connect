import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  Share2,
  Copy,
  Check,
  Users,
  Calendar,
  MapPin,
  Utensils,
  Plus,
  ShoppingBag,
  Lock,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';
import { EventDTO, RestaurantDTO } from '../types';

export const EventDetailPage: React.FC = () => {
  const { id, inviteCode } = useParams();
  const { user, setAuthModalOpen, showToast, addToCart, setCartOpen } = useApp();

  const [event, setEvent] = useState<EventDTO | null>(null);
  const [foodPlan, setFoodPlan] = useState<any | null>(null);
  const [loading, setLoading] = useState(true);
  const [copied, setCopied] = useState(false);
  const [dietNote, setDietNote] = useState('');
  const [customDish, setCustomDish] = useState('');
  const [customPrice, setCustomPrice] = useState(149);

  const loadData = async () => {
    setLoading(true);
    try {
      const url = inviteCode ? `/api/events/invite/${inviteCode}` : `/api/events/${id}`;
      const ev = await apiRequest<EventDTO>(url);
      setEvent(ev);
      const plan = await apiRequest(`/api/events/${ev.id}/food-plan`);
      setFoodPlan(plan);
    } catch (e: any) {
      showToast(e.message || 'Could not load event.', 'error');
      setEvent(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, inviteCode]);

  const handleRSVP = async (rsvp_status: 'going' | 'maybe' | 'withdrawn') => {
    if (!user || !event) {
      setAuthModalOpen(true);
      return;
    }
    const updated = await apiRequest<EventDTO>(`/api/events/${event.id}/rsvp`, {
      method: 'POST',
      body: JSON.stringify({ rsvp_status, dietary_note: dietNote || undefined }),
    });
    setEvent(updated);
    showToast(`RSVP updated to: ${rsvp_status.toUpperCase()}`, 'success');
  };

  const handleVoteDish = async (dishName: string, price: number, menuItemId?: number) => {
    if (!user || !event) {
      setAuthModalOpen(true);
      return;
    }
    const updated = await apiRequest<EventDTO>(`/api/events/${event.id}/food-votes`, {
      method: 'POST',
      body: JSON.stringify({ dish_name: dishName, estimated_price: price, menu_item_id: menuItemId, quantity: 1 }),
    });
    setEvent(updated);
    const plan = await apiRequest(`/api/events/${event.id}/food-plan`);
    setFoodPlan(plan);
    showToast(`Added "${dishName}" to group food plan!`, 'success');
  };

  const copyInviteLink = async () => {
    if (!event) return;
    const link = `${window.location.origin}/events/invite/${event.invite_code}`;
    try {
      await navigator.clipboard.writeText(link);
      setCopied(true);
      showToast('Invite link copied!', 'success');
      setTimeout(() => setCopied(false), 2000);
    } catch {
      showToast(`Invite code: ${event.invite_code}`, 'info');
    }
  };

  if (loading) {
    return (
      <div className="mx-auto max-w-5xl px-4 py-8">
        <div className="h-64 rounded-3xl bg-cream animate-pulse" />
      </div>
    );
  }

  if (!event) {
    return (
      <div className="mx-auto max-w-5xl px-4 py-16 text-center">
        <Lock className="w-8 h-8 text-muted mx-auto" />
        <h2 className="mt-3 text-xl font-bold">Event unavailable or private</h2>
        <p className="mt-1 text-sm text-muted">If this is a private campus event, please sign in with an invited account.</p>
        <Link to="/events" className="mt-4 inline-block text-sm font-bold text-brand-600 hover:underline">
          Back to Events
        </Link>
      </div>
    );
  }

  const inviteUrl = `${window.location.origin}/events/invite/${event.invite_code}`;

  return (
    <div className="mx-auto max-w-5xl px-4 md:px-6 py-6 space-y-6">
      <Link to="/events" className="inline-flex items-center gap-1.5 text-xs font-bold text-muted hover:text-charcoal">
        <ArrowLeft className="w-4 h-4" /> Back to Plan With Friends
      </Link>

      {/* Event Cover Hero */}
      <div className="rounded-[2rem] bg-gradient-to-br from-charcoal via-[#2D2A27] to-[#3B2618] text-white p-6 md:p-8 shadow-card">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <span className="rounded-full bg-brand-500 px-3 py-1 text-[11px] font-bold capitalize">
              {event.category.replace('_', ' ')}
            </span>
            <span className="rounded-full bg-white/15 px-3 py-1 text-[11px] font-semibold capitalize">
              {event.visibility}
            </span>
          </div>
          <span className="rounded-xl bg-white/10 px-3 py-1 text-xs font-mono">
            Invite: {event.invite_code}
          </span>
        </div>

        <h1 className="mt-4 text-2xl md:text-4xl font-extrabold">{event.title}</h1>
        {event.description && <p className="mt-2 text-sm text-white/80 max-w-2xl">{event.description}</p>}

        <div className="mt-6 grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
          <div className="rounded-2xl bg-white/10 p-3 flex items-center gap-2.5">
            <Calendar className="w-4 h-4 text-brand-300 shrink-0" />
            <div>
              <p className="text-white/60">When</p>
              <p className="font-bold">{event.event_date} · {event.event_time}</p>
            </div>
          </div>
          <div className="rounded-2xl bg-white/10 p-3 flex items-center gap-2.5">
            <MapPin className="w-4 h-4 text-brand-300 shrink-0" />
            <div className="min-w-0">
              <p className="text-white/60">Where</p>
              <p className="font-bold truncate">{event.location_text}</p>
            </div>
          </div>
          <div className="rounded-2xl bg-white/10 p-3 flex items-center gap-2.5">
            <Users className="w-4 h-4 text-brand-300 shrink-0" />
            <div>
              <p className="text-white/60">Budget & Group</p>
              <p className="font-bold">
                {event.participants_count}/{event.expected_participants} · ~₹{Math.round(event.per_person_budget || 0)}/head
              </p>
            </div>
          </div>
        </div>

        {/* Share Invite Bar */}
        <div className="mt-5 flex flex-wrap items-center gap-2">
          <button
            onClick={copyInviteLink}
            className="inline-flex items-center gap-2 rounded-xl bg-white text-charcoal px-4 py-2 text-xs font-bold hover:bg-cream transition"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5" />}
            {copied ? 'Copied Invite Link' : 'Copy Invite Link'}
          </button>
          <span className="text-[11px] text-white/60 truncate max-w-xs hidden sm:inline">
            <Share2 className="w-3 h-3 inline mr-1" />{inviteUrl}
          </span>
        </div>
      </div>

      {/* RSVP + Participants Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="md:col-span-2 rounded-3xl bg-white border border-black/[0.06] p-6 shadow-card space-y-4">
          <h2 className="text-lg font-extrabold text-charcoal">Join this event (RSVP)</h2>
          <p className="text-xs text-muted">
            Organised by <strong className="text-charcoal">{event.organiser?.full_name || 'Student'}</strong>
            {event.organiser?.college_name ? ` · ${event.organiser.college_name}` : ''}
          </p>

          <input
            type="text"
            value={dietNote}
            onChange={(e) => setDietNote(e.target.value)}
            placeholder="Optional dietary note (e.g. Pure veg, no onion/garlic)"
            className="w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-xs outline-none focus:border-brand-500"
          />

          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => handleRSVP('going')}
              className={`rounded-xl px-4 py-2.5 text-xs font-bold transition ${
                event.my_rsvp === 'going'
                  ? 'bg-emerald-600 text-white'
                  : 'bg-brand-500 text-white hover:bg-brand-600'
              }`}
            >
              {event.my_rsvp === 'going' ? '✓ Going' : 'Join Event (Going)'}
            </button>
            <button
              onClick={() => handleRSVP('maybe')}
              className={`rounded-xl px-4 py-2.5 text-xs font-bold border transition ${
                event.my_rsvp === 'maybe'
                  ? 'bg-amber-100 border-amber-400 text-amber-900'
                  : 'bg-white border-black/10 text-charcoal hover:bg-cream'
              }`}
            >
              Maybe
            </button>
            {event.my_rsvp && event.my_rsvp !== 'withdrawn' && (
              <button
                onClick={() => handleRSVP('withdrawn')}
                className="rounded-xl px-4 py-2.5 text-xs font-semibold text-red-600 hover:bg-red-50"
              >
                Withdraw RSVP
              </button>
            )}
          </div>
        </div>

        <div className="rounded-3xl bg-white border border-black/[0.06] p-6 shadow-card">
          <h3 className="text-sm font-extrabold text-charcoal mb-3">
            Participants ({event.participants?.filter((p) => p.rsvp_status !== 'withdrawn').length || 0})
          </h3>
          <div className="space-y-2.5 max-h-56 overflow-y-auto">
            {(event.participants || []).map((p) => (
              <div key={p.id} className="flex items-center justify-between text-xs">
                <div className="min-w-0">
                  <p className="font-bold text-charcoal truncate">{p.user.full_name}</p>
                  {p.dietary_note && <p className="text-[10px] text-muted truncate">{p.dietary_note}</p>}
                </div>
                <span
                  className={`shrink-0 rounded-full px-2 py-0.5 text-[10px] font-bold capitalize ${
                    p.rsvp_status === 'going'
                      ? 'bg-emerald-50 text-emerald-700'
                      : p.rsvp_status === 'maybe'
                      ? 'bg-amber-50 text-amber-700'
                      : 'bg-slate-100 text-slate-500'
                  }`}
                >
                  {p.rsvp_status}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Group Food Planning & Dish Voting */}
      {foodPlan && (
        <section className="rounded-3xl bg-white border border-black/[0.06] p-6 shadow-card space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="inline-flex items-center gap-2 text-lg font-extrabold text-charcoal">
                <Utensils className="w-5 h-5 text-brand-500" /> Event Food Plan & Budget Summary
              </h2>
              <p className="text-xs text-muted mt-0.5">
                Compare matching venues within ~₹{Math.round(foodPlan.per_person_budget)}/person & vote on dishes.
              </p>
            </div>
            <div className="text-right">
              <p className="text-[11px] text-muted">Group Votes Subtotal (Demo)</p>
              <p className="text-xl font-extrabold text-charcoal">
                ₹{Math.round(foodPlan.estimated_group_subtotal || 0)}
                {foodPlan.total_budget && (
                  <span className={`ml-2 text-xs font-bold ${foodPlan.within_budget ? 'text-emerald-600' : 'text-red-600'}`}>
                    / ₹{Math.round(foodPlan.total_budget)}
                  </span>
                )}
              </p>
            </div>
          </div>

          {/* Group Summary Table */}
          {foodPlan.group_food_summary?.length > 0 && (
            <div className="rounded-2xl bg-ivory p-4 space-y-2">
              <p className="text-xs font-bold text-charcoal mb-1">Group Order Summary</p>
              {foodPlan.group_food_summary.map((item: any, idx: number) => (
                <div key={idx} className="flex items-center justify-between text-xs border-b border-black/5 pb-1.5 last:border-0">
                  <span><strong>{item.dish_name}</strong> × {item.total_quantity}</span>
                  <span className="font-bold">₹{Math.round(item.line_total)}</span>
                </div>
              ))}
              <div className="pt-2 flex justify-end">
                <button
                  onClick={() => {
                    foodPlan.group_food_summary.forEach((item: any, idx: number) => {
                      addToCart({
                        restaurant_id: event.selected_restaurant_id || foodPlan.suggested_restaurants?.[0]?.id || 1,
                        restaurant_name: event.selected_restaurant?.name || foodPlan.suggested_restaurants?.[0]?.name || 'Group Event Order',
                        item_id: `ev-${event.id}-${idx}`,
                        item_name: item.dish_name,
                        price: item.unit_price || 120,
                        quantity: item.total_quantity,
                        is_veg: true,
                      });
                    });
                    setCartOpen(true);
                  }}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-brand-500 px-4 py-2 text-xs font-bold text-white hover:bg-brand-600"
                >
                  <ShoppingBag className="w-3.5 h-3.5" /> Move Summary to Cart (Swiggy MCP / Demo)
                </button>
              </div>
            </div>
          )}

          {/* Add Custom Vote */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (!customDish.trim()) return;
              handleVoteDish(customDish.trim(), Number(customPrice));
              setCustomDish('');
            }}
            className="flex flex-col sm:flex-row gap-2"
          >
            <input
              type="text"
              value={customDish}
              onChange={(e) => setCustomDish(e.target.value)}
              placeholder="Suggest a dish for the group (e.g. Veg Thali, Mini Cake)"
              className="flex-1 rounded-xl border border-black/10 px-3.5 py-2 text-xs outline-none focus:border-brand-500"
            />
            <input
              type="number"
              min={20}
              value={customPrice}
              onChange={(e) => setCustomPrice(Number(e.target.value))}
              className="w-28 rounded-xl border border-black/10 px-3 py-2 text-xs outline-none"
              placeholder="Est ₹"
            />
            <button
              type="submit"
              className="inline-flex items-center justify-center gap-1 rounded-xl bg-charcoal px-4 py-2 text-xs font-bold text-white hover:bg-brand-600"
            >
              <Plus className="w-3.5 h-3.5" /> Add Vote
            </button>
          </form>

          {/* Suggested Matching Restaurants */}
          <div>
            <h3 className="text-sm font-bold text-charcoal mb-3">Budget-Matched Restaurants & Menus</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {(foodPlan.suggested_restaurants || []).slice(0, 4).map((r: RestaurantDTO) => (
                <div key={r.id} className="rounded-2xl border border-black/10 p-4 space-y-2.5">
                  <div className="flex items-start justify-between">
                    <div>
                      <Link to={`/food/${r.id}`} className="font-bold text-sm text-charcoal hover:text-brand-600">
                        {r.name}
                      </Link>
                      <p className="text-[11px] text-muted">{r.area} · {r.category}</p>
                    </div>
                    {r.price_for_two && (
                      <span className="rounded-lg bg-cream px-2 py-0.5 text-[10px] font-bold">
                        ~₹{Math.round(r.price_for_two / 2)}/head
                      </span>
                    )}
                  </div>
                  <div className="space-y-1.5">
                    {(r.menus?.[0]?.items || []).slice(0, 2).map((item) => (
                      <div key={item.id} className="flex items-center justify-between text-xs bg-ivory rounded-xl px-3 py-1.5">
                        <span className="truncate">{item.name} · <strong>₹{Math.round(item.price)}</strong></span>
                        <button
                          onClick={() => handleVoteDish(item.name, item.price, item.id)}
                          className="ml-2 shrink-0 text-[11px] font-bold text-brand-600 hover:underline"
                        >
                          + Vote
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}
    </div>
  );
};
