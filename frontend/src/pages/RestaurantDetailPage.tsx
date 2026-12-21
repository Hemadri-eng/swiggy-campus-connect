import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  Heart,
  MapPin,
  ShieldCheck,
  Clock,
  Phone,
  Bike,
  UtensilsCrossed,
  Plus,
  Info,
  ShoppingBag,
  Star,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';
import { RestaurantDTO } from '../types';
import { VenueImage } from '../components/VenueImage';

export const RestaurantDetailPage: React.FC = () => {
  const { id } = useParams();
  const { user, addToCart, setCartOpen, setAuthModalOpen, showToast, mcpStatus } = useApp();
  const [restaurant, setRestaurant] = useState<RestaurantDTO | null>(null);
  const [loading, setLoading] = useState(true);
  const [vegOnly, setVegOnly] = useState(false);

  useEffect(() => {
    setLoading(true);
    apiRequest<RestaurantDTO>(`/api/restaurants/${id}`)
      .then(setRestaurant)
      .catch(() => setRestaurant(null))
      .finally(() => setLoading(false));
  }, [id]);

  const handleSave = async () => {
    if (!user || !restaurant) {
      setAuthModalOpen(true);
      return;
    }
    const res = await apiRequest<{ saved: boolean; message: string }>(`/api/restaurants/${restaurant.id}/save`, {
      method: 'POST',
    });
    setRestaurant({ ...restaurant, is_saved: res.saved });
    showToast(res.message, 'success');
  };

  if (loading) {
    return (
      <div className="mx-auto max-w-5xl px-4 py-8">
        <div className="h-72 rounded-3xl bg-cream animate-pulse" />
      </div>
    );
  }

  if (!restaurant) {
    return (
      <div className="mx-auto max-w-5xl px-4 py-16 text-center">
        <h2 className="text-xl font-bold">Restaurant not found</h2>
        <Link to="/food" className="mt-4 inline-block text-sm font-bold text-brand-600 hover:underline">
          Back to Food Discovery
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-5xl px-4 md:px-6 py-6 space-y-6">
      <Link to="/food" className="inline-flex items-center gap-1.5 text-xs font-bold text-muted hover:text-charcoal">
        <ArrowLeft className="w-4 h-4" /> Back to Food Discovery
      </Link>

      {/* Hero card */}
      <div className="overflow-hidden rounded-[2rem] bg-white border border-black/[0.06] shadow-card">
        <div className="grid grid-cols-1 md:grid-cols-5">
          <div className="md:col-span-2">
            <VenueImage
              imageUrl={restaurant.primary_image_url}
              name={restaurant.name}
              category={restaurant.category}
              className="h-64 md:h-full w-full min-h-[240px]"
            />
          </div>

          <div className="md:col-span-3 p-6 md:p-8 flex flex-col justify-between gap-4">
            <div>
              <div className="flex flex-wrap items-center gap-2 mb-3">
                <span className="rounded-full bg-cream px-2.5 py-1 text-[11px] font-semibold text-charcoal">
                  {restaurant.category}
                </span>
                {restaurant.is_veg_only && (
                  <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-[11px] font-semibold text-emerald-700 border border-emerald-200">
                    Pure Vegetarian
                  </span>
                )}
                {restaurant.is_verified && restaurant.data_status !== 'sample_demo' ? (
                  <span className="inline-flex items-center gap-1 rounded-full bg-brand-50 px-2.5 py-1 text-[11px] font-semibold text-brand-700">
                    <ShieldCheck className="w-3.5 h-3.5" /> Venue Info Sourced
                  </span>
                ) : (
                  <span className="rounded-full bg-amber-50 px-2.5 py-1 text-[11px] font-semibold text-amber-800 border border-amber-200">
                    Demo Sample Listing
                  </span>
                )}
              </div>

              <div className="flex items-start justify-between gap-4">
                <h1 className="text-2xl md:text-3xl font-extrabold text-charcoal leading-tight">
                  {restaurant.name}
                </h1>
                <button
                  onClick={handleSave}
                  className="shrink-0 flex h-10 w-10 items-center justify-center rounded-full border border-black/10 hover:bg-cream transition"
                  aria-label="Save restaurant"
                >
                  <Heart className={`w-5 h-5 ${restaurant.is_saved ? 'fill-brand-500 text-brand-500' : 'text-charcoal/70'}`} />
                </button>
              </div>

              <p className="mt-2 text-sm text-muted">{restaurant.description}</p>

              <div className="mt-4 space-y-2 text-xs text-charcoal/85">
                <p className="flex items-start gap-2">
                  <MapPin className="w-4 h-4 text-brand-500 shrink-0 mt-0.5" />
                  <span>{restaurant.address}</span>
                </p>
                <p className="flex items-center gap-2">
                  <Clock className="w-4 h-4 text-muted shrink-0" />
                  <span>
                    {restaurant.hours_verified && restaurant.operating_hours
                      ? restaurant.operating_hours
                      : 'Operating hours not verified yet — check live source before visiting.'}
                  </span>
                </p>
                <p className="flex items-center gap-2">
                  <Phone className="w-4 h-4 text-muted shrink-0" />
                  <span>{restaurant.phone || 'Public contact number not attached to this listing.'}</span>
                </p>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2 pt-3 border-t border-black/5">
              {restaurant.price_range_label && (
                <span className="rounded-xl bg-cream px-3 py-1.5 text-xs font-semibold text-charcoal">
                  {restaurant.price_range_label}
                </span>
              )}
              {restaurant.rating_verified && restaurant.rating != null ? (
                <span className="inline-flex items-center gap-1 rounded-xl bg-emerald-600 px-3 py-1.5 text-xs font-bold text-white">
                  <Star className="w-3.5 h-3.5 fill-white" /> {restaurant.rating.toFixed(1)} ({restaurant.rating_source})
                </span>
              ) : (
                <span className="rounded-xl bg-ivory px-3 py-1.5 text-[11px] font-medium text-muted border border-black/5">
                  Rating omitted (unverified)
                </span>
              )}
              {restaurant.delivery_available && (
                <span className="inline-flex items-center gap-1 rounded-xl bg-brand-50 px-3 py-1.5 text-xs font-semibold text-brand-700">
                  <Bike className="w-3.5 h-3.5" /> Delivery Listed
                </span>
              )}
              {restaurant.dine_in_available && (
                <span className="inline-flex items-center gap-1 rounded-xl bg-slate-100 px-3 py-1.5 text-xs font-semibold text-slate-700">
                  <UtensilsCrossed className="w-3.5 h-3.5" /> Dine-in
                </span>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Transparency Notice */}
      <div className="flex items-start gap-3 rounded-2xl bg-amber-50/80 border border-amber-200 px-4 py-3 text-xs text-amber-950">
        <Info className="w-4 h-4 shrink-0 mt-0.5 text-amber-700" />
        <div>
          <p className="font-bold">Data Source & Verification Transparency</p>
          <p className="mt-0.5">
            Source: <strong>{restaurant.source}</strong>. Menu items, prices, and student offers below are clearly labelled{' '}
            <strong>{mcpStatus?.is_live ? 'LIVE Swiggy MCP' : 'DEMO SAMPLE DATA'}</strong> until authenticated live Swiggy MCP menu retrieval is active.
            We never invent hygiene ratings or fake customer reviews.
          </p>
        </div>
      </div>

      {/* Proposed Student Deals */}
      {restaurant.deals && restaurant.deals.length > 0 && (
        <section className="space-y-3">
          <h2 className="text-lg font-extrabold text-charcoal">Student Savers & Proposed Offers</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {restaurant.deals.map((d) => (
              <div key={d.id} className="rounded-2xl bg-white border border-brand-200/70 p-4 shadow-sm">
                <div className="flex items-center justify-between gap-2">
                  <span className="rounded-full bg-brand-50 px-2.5 py-0.5 text-[10px] font-bold text-brand-700">
                    {d.is_proposed_partner_offer ? 'Proposed Partner Offer (Demo)' : 'Active Offer'}
                  </span>
                  {d.promo_code && (
                    <span className="rounded-lg border border-dashed border-brand-400 px-2 py-0.5 text-[10px] font-bold text-brand-700">
                      {d.promo_code}
                    </span>
                  )}
                </div>
                <p className="mt-2 font-bold text-sm text-charcoal">{d.title}</p>
                <p className="mt-0.5 text-xs text-muted">{d.description}</p>
                <div className="mt-3 flex items-center justify-between text-xs">
                  <span className="font-extrabold text-charcoal text-base">
                    ₹{Math.round(d.deal_price)}
                    {d.original_price && (
                      <span className="ml-2 text-xs font-normal text-muted line-through">₹{Math.round(d.original_price)}</span>
                    )}
                  </span>
                  <span className="text-muted">Est. extra charges: ₹{Math.round(d.estimated_charges)}</span>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Menu Section */}
      <section id="menu" className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-extrabold text-charcoal">Menu</h2>
            <p className="text-xs text-muted">
              {mcpStatus?.is_live ? 'Live Swiggy MCP ordering handoff enabled.' : 'Prototype demo menu items — adds to your simulated Demo Cart.'}
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setVegOnly((v) => !v)}
              className={`rounded-full px-3 py-1.5 text-xs font-bold border transition ${
                vegOnly ? 'bg-emerald-600 text-white border-emerald-600' : 'bg-white text-charcoal border-black/10'
              }`}
            >
              Veg only
            </button>
            <button
              onClick={() => setCartOpen(true)}
              className="inline-flex items-center gap-1.5 rounded-full bg-charcoal px-3.5 py-1.5 text-xs font-bold text-white"
            >
              <ShoppingBag className="w-3.5 h-3.5" /> Open Cart
            </button>
          </div>
        </div>

        {(restaurant.menus || []).map((menu) => {
          const visibleItems = vegOnly ? menu.items.filter((i) => i.is_veg) : menu.items;
          if (visibleItems.length === 0) return null;
          return (
            <div key={menu.id} className="rounded-3xl bg-white border border-black/[0.06] overflow-hidden shadow-card">
              <div className="bg-ivory px-5 py-3 border-b border-black/5 flex items-center justify-between">
                <div>
                  <h3 className="font-bold text-sm text-charcoal">{menu.name}</h3>
                  {menu.description && <p className="text-[11px] text-muted">{menu.description}</p>}
                </div>
                <span className="rounded-full bg-white px-2.5 py-1 text-[10px] font-semibold text-muted border border-black/5">
                  {menu.data_source === 'demo_sample' ? 'Demo Prices' : 'Verified'}
                </span>
              </div>
              <div className="divide-y divide-black/5">
                {visibleItems.map((item) => (
                  <div key={item.id} className="flex items-center justify-between gap-4 px-5 py-4">
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span
                          className={`h-2.5 w-2.5 rounded-full shrink-0 ${
                            item.is_veg ? 'bg-emerald-600' : 'bg-red-600'
                          }`}
                        />
                        <p className="font-bold text-sm text-charcoal">{item.name}</p>
                        {item.is_combo && (
                          <span className="rounded-md bg-brand-50 px-1.5 py-0.5 text-[10px] font-bold text-brand-700">
                            Combo
                          </span>
                        )}
                      </div>
                      {item.description && (
                        <p className="mt-1 text-xs text-muted">{item.description}</p>
                      )}
                      <p className="mt-1.5 text-sm font-extrabold text-charcoal">
                        ₹{Math.round(item.price)}
                        <span className="ml-2 text-[11px] font-normal text-muted">Serves {item.serves}</span>
                      </p>
                    </div>
                    <button
                      onClick={() =>
                        addToCart({
                          restaurant_id: restaurant.id,
                          restaurant_name: restaurant.name,
                          item_id: String(item.id),
                          item_name: item.name,
                          price: item.price,
                          is_veg: item.is_veg,
                        })
                      }
                      className="shrink-0 inline-flex items-center gap-1 rounded-xl border border-brand-500 bg-brand-50 px-3.5 py-2 text-xs font-extrabold text-brand-700 hover:bg-brand-500 hover:text-white transition"
                    >
                      <Plus className="w-3.5 h-3.5" /> Add
                    </button>
                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </section>
    </div>
  );
};
