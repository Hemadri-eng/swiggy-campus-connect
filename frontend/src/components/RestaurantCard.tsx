import React from 'react';
import { Link } from 'react-router-dom';
import { Heart, MapPin, ShieldCheck, Star, UtensilsCrossed, Bike } from 'lucide-react';
import { RestaurantDTO } from '../types';
import { VenueImage } from './VenueImage';

interface RestaurantCardProps {
  restaurant: RestaurantDTO;
  onToggleSave?: (id: number) => void;
}

export const RestaurantCard: React.FC<RestaurantCardProps> = ({ restaurant, onToggleSave }) => {
  return (
    <article className="group flex flex-col overflow-hidden rounded-3xl bg-white border border-black/[0.06] shadow-card transition-all duration-300 hover:shadow-cardHover hover:-translate-y-0.5">
      <div className="relative">
        <Link to={`/food/${restaurant.id}`}>
          <VenueImage
            imageUrl={restaurant.primary_image_url}
            name={restaurant.name}
            category={restaurant.category}
            className="h-44 w-full"
          />
        </Link>

        {/* Top pills */}
        <div className="absolute top-3 left-3 flex flex-wrap gap-1.5">
          {restaurant.is_veg_only && (
            <span className="inline-flex items-center gap-1 rounded-full bg-white/95 px-2.5 py-1 text-[11px] font-semibold text-emerald-700 shadow-sm">
              <span className="h-2 w-2 rounded-full bg-emerald-600" /> Pure Veg
            </span>
          )}
          {restaurant.data_status === 'sample_demo' && (
            <span className="rounded-full bg-amber-100/95 px-2.5 py-1 text-[11px] font-semibold text-amber-800 shadow-sm">
              Sample Listing
            </span>
          )}
          {restaurant.is_verified && restaurant.data_status !== 'sample_demo' && (
            <span className="inline-flex items-center gap-1 rounded-full bg-white/95 px-2.5 py-1 text-[11px] font-semibold text-charcoal shadow-sm">
              <ShieldCheck className="w-3.5 h-3.5 text-brand-500" /> Verified Venue
            </span>
          )}
        </div>

        {onToggleSave && (
          <button
            type="button"
            onClick={() => onToggleSave(restaurant.id)}
            aria-label={restaurant.is_saved ? 'Remove from saved' : 'Save restaurant'}
            className="absolute top-3 right-3 flex h-9 w-9 items-center justify-center rounded-full bg-white/95 shadow-sm transition hover:scale-105"
          >
            <Heart
              className={`h-4 w-4 ${restaurant.is_saved ? 'fill-brand-500 text-brand-500' : 'text-charcoal/70'}`}
            />
          </button>
        )}

        {restaurant.deals && restaurant.deals.length > 0 && (
          <div className="absolute bottom-3 left-3 rounded-xl bg-charcoal/90 px-2.5 py-1 text-[11px] font-semibold text-white backdrop-blur-sm">
            Demo offer from ₹{Math.round(restaurant.deals[0].deal_price)}
          </div>
        )}
      </div>

      <div className="flex flex-1 flex-col p-4">
        <div className="flex items-start justify-between gap-2">
          <Link to={`/food/${restaurant.id}`} className="font-bold text-[15px] leading-snug text-charcoal hover:text-brand-600 transition line-clamp-1">
            {restaurant.name}
          </Link>
          {restaurant.rating_verified && restaurant.rating != null ? (
            <span className="shrink-0 inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-1.5 py-0.5 text-xs font-bold text-white">
              <Star className="w-3 h-3 fill-white" /> {restaurant.rating.toFixed(1)}
            </span>
          ) : (
            <span className="shrink-0 rounded-lg bg-cream px-2 py-0.5 text-[10px] font-semibold text-muted">
              {restaurant.price_tier}
            </span>
          )}
        </div>

        <p className="mt-1 text-xs font-medium text-muted line-clamp-1">
          {restaurant.cuisines.join(' · ')}
        </p>

        <div className="mt-2.5 flex items-center gap-1.5 text-xs text-muted">
          <MapPin className="w-3.5 h-3.5 text-brand-500 shrink-0" />
          <span className="line-clamp-1">{restaurant.area}{restaurant.city ? `, ${restaurant.city}` : ''}</span>
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-2 text-[11px] font-medium">
          {restaurant.price_for_two && (
            <span className="rounded-full bg-cream px-2.5 py-1 text-charcoal/80">
              ~₹{restaurant.price_for_two} for two
            </span>
          )}
          {restaurant.delivery_available && (
            <span className="inline-flex items-center gap-1 rounded-full bg-brand-50 px-2.5 py-1 text-brand-700">
              <Bike className="w-3 h-3" /> Delivery
            </span>
          )}
          {restaurant.dine_in_available && (
            <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-1 text-slate-700">
              <UtensilsCrossed className="w-3 h-3" /> Dine-in
            </span>
          )}
        </div>

        <div className="mt-auto pt-4 flex items-center gap-2">
          <Link
            to={`/food/${restaurant.id}#menu`}
            className="flex-1 rounded-xl bg-brand-500 px-3 py-2 text-center text-xs font-bold text-white transition hover:bg-brand-600"
          >
            View Menu
          </Link>
          <Link
            to={`/food/${restaurant.id}`}
            className="flex-1 rounded-xl border border-black/10 bg-white px-3 py-2 text-center text-xs font-semibold text-charcoal transition hover:bg-cream"
          >
            View Details
          </Link>
        </div>
      </div>
    </article>
  );
};
