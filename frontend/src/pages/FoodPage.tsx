import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search, SlidersHorizontal, MapPin, Sparkles } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';
import { RestaurantDTO } from '../types';
import { RestaurantCard } from '../components/RestaurantCard';

interface CategoryItem {
  slug: string;
  label: string;
}

const PRICE_PRESETS = [
  { label: 'Any Budget', value: '' },
  { label: 'Under ₹99', value: '99' },
  { label: 'Under ₹149', value: '149' },
  { label: 'Under ₹199', value: '199' },
  { label: 'Under ₹300', value: '300' },
  { label: 'Under ₹600', value: '600' },
];

export const FoodPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const { user, discoveryLocationSlug, discoveryLocationCity, setAuthModalOpen, showToast, openBiteMate } = useApp();

  const [categories, setCategories] = useState<CategoryItem[]>([]);
  const [restaurants, setRestaurants] = useState<RestaurantDTO[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  const [search, setSearch] = useState(searchParams.get('search') || '');
  const [category, setCategory] = useState(searchParams.get('category') || 'all');
  const [maxPrice, setMaxPrice] = useState(searchParams.get('max_price') || '');
  const [vegOnly, setVegOnly] = useState(searchParams.get('veg') === 'true');
  const [deliveryOnly, setDeliveryOnly] = useState(false);
  const [sort, setSort] = useState('featured');

  useEffect(() => {
    apiRequest<CategoryItem[]>('/api/categories').then(setCategories).catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    const params = new URLSearchParams();
    params.set('location', discoveryLocationSlug);
    params.set('sort', sort);
    if (search.trim()) params.set('search', search.trim());
    if (category && category !== 'all') params.set('category', category);
    if (maxPrice) params.set('max_price', maxPrice);
    if (vegOnly) params.set('veg_only', 'true');
    if (deliveryOnly) params.set('delivery_only', 'true');

    apiRequest<{ results: RestaurantDTO[]; total: number }>(`/api/restaurants?${params.toString()}`)
      .then((res) => {
        setRestaurants(res.results || []);
        setTotal(res.total || 0);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [discoveryLocationSlug, search, category, maxPrice, vegOnly, deliveryOnly, sort]);

  const handleToggleSave = async (id: number) => {
    if (!user) {
      setAuthModalOpen(true);
      return;
    }
    try {
      const res = await apiRequest<{ saved: boolean; message: string }>(`/api/restaurants/${id}/save`, {
        method: 'POST',
      });
      setRestaurants((prev) => prev.map((r) => (r.id === id ? { ...r, is_saved: res.saved } : r)));
      showToast(res.message, 'success');
    } catch (e: any) {
      showToast(e.message, 'error');
    }
  };

  const resetFilters = () => {
    setSearch('');
    setCategory('all');
    setMaxPrice('');
    setVegOnly(false);
    setDeliveryOnly(false);
    setSort('featured');
    setSearchParams({});
  };

  return (
    <div className="mx-auto max-w-7xl px-4 md:px-6 py-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-brand-600">
            <MapPin className="w-3.5 h-3.5" /> Food Discovery · {discoveryLocationCity}
          </span>
          <h1 className="mt-1 text-3xl font-extrabold text-charcoal">
            Restaurants, cafes & bakeries
          </h1>
          <p className="mt-1 text-sm text-muted">
            {total} places listed · Venue info sourced from public listings; menu pricing is clearly flagged as demo data.
          </p>
        </div>

        <button
          onClick={() => openBiteMate(`Suggest affordable vegetarian meals in ${discoveryLocationCity} under ₹150.`)}
          className="inline-flex items-center gap-2 rounded-2xl bg-charcoal px-4 py-2.5 text-xs font-bold text-white hover:bg-brand-600 transition shrink-0"
        >
          <Sparkles className="w-3.5 h-3.5 text-brand-400" /> Ask BiteMate to pick
        </button>
      </div>

      {/* Search + Filter Controls */}
      <div className="rounded-3xl bg-white border border-black/[0.06] p-4 shadow-card space-y-4">
        <div className="flex flex-col md:flex-row gap-3">
          <div className="flex flex-1 items-center gap-2.5 rounded-2xl bg-cream px-4 py-2.5">
            <Search className="w-4 h-4 text-brand-500 shrink-0" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search dishes, cafes, bakeries, areas (e.g. Surajpole, dosa)..."
              className="w-full bg-transparent text-sm outline-none"
            />
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <select
              value={maxPrice}
              onChange={(e) => setMaxPrice(e.target.value)}
              className="rounded-xl border border-black/10 bg-white px-3 py-2 text-xs font-semibold text-charcoal outline-none"
            >
              {PRICE_PRESETS.map((p) => (
                <option key={p.label} value={p.value}>{p.label}</option>
              ))}
            </select>

            <button
              type="button"
              onClick={() => setVegOnly((v) => !v)}
              className={`rounded-xl px-3 py-2 text-xs font-bold border transition ${
                vegOnly
                  ? 'bg-emerald-600 text-white border-emerald-600'
                  : 'bg-white text-charcoal border-black/10 hover:bg-cream'
              }`}
            >
              Pure Veg
            </button>

            <button
              type="button"
              onClick={() => setDeliveryOnly((d) => !d)}
              className={`rounded-xl px-3 py-2 text-xs font-bold border transition ${
                deliveryOnly
                  ? 'bg-brand-500 text-white border-brand-500'
                  : 'bg-white text-charcoal border-black/10 hover:bg-cream'
              }`}
            >
              Delivery Listed
            </button>

            <select
              value={sort}
              onChange={(e) => setSort(e.target.value)}
              className="rounded-xl border border-black/10 bg-white px-3 py-2 text-xs font-semibold text-charcoal outline-none"
            >
              <option value="featured">Sort: Featured</option>
              <option value="price_asc">Price: Low to High</option>
              <option value="price_desc">Price: High to Low</option>
              <option value="name">Name: A to Z</option>
            </select>

            <button
              type="button"
              onClick={resetFilters}
              className="rounded-xl px-3 py-2 text-xs font-semibold text-muted hover:text-charcoal"
            >
              Reset
            </button>
          </div>
        </div>

        {/* Category Pills */}
        <div className="flex gap-2 overflow-x-auto no-scrollbar pb-1">
          {categories.map((cat) => (
            <button
              key={cat.slug}
              onClick={() => setCategory(cat.slug)}
              className={`shrink-0 rounded-full px-3.5 py-1.5 text-xs font-semibold transition border ${
                category === cat.slug
                  ? 'bg-charcoal text-white border-charcoal'
                  : 'bg-ivory text-charcoal/80 border-black/5 hover:border-brand-300'
              }`}
            >
              {cat.label}
            </button>
          ))}
        </div>
      </div>

      {/* Results Grid */}
      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="h-80 rounded-3xl bg-cream animate-pulse" />
          ))}
        </div>
      ) : restaurants.length === 0 ? (
        <div className="rounded-3xl bg-white border border-black/5 p-12 text-center shadow-card">
          <SlidersHorizontal className="w-8 h-8 text-muted mx-auto" />
          <h3 className="mt-3 font-bold text-charcoal">No spots match these filters</h3>
          <p className="mt-1 text-xs text-muted">Try clearing one of your filters or increasing the maximum price.</p>
          <button
            onClick={resetFilters}
            className="mt-4 rounded-xl bg-brand-500 px-4 py-2 text-xs font-bold text-white hover:bg-brand-600"
          >
            Clear all filters
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {restaurants.map((r) => (
            <RestaurantCard key={r.id} restaurant={r} onToggleSave={handleToggleSave} />
          ))}
        </div>
      )}
    </div>
  );
};
