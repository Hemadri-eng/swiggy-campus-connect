import React, { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Percent, Sparkles, ArrowRight, ShieldCheck } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';
import { DealDTO } from '../types';

const TABS = [
  { key: 'all', label: 'All Deals' },
  { key: 'under_99', label: 'Under ₹99' },
  { key: 'under_149', label: 'Under ₹149' },
  { key: 'under_199', label: 'Under ₹199' },
  { key: 'veg_special', label: 'Veg Specials' },
  { key: 'combo', label: 'Combos' },
  { key: 'event_package', label: 'Event Packages' },
];

export const StudentSaversPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const { discoveryLocationSlug, discoveryLocationCity, addToCart, showToast } = useApp();

  const [tab, setTab] = useState(searchParams.get('type') || 'all');
  const [deals, setDeals] = useState<DealDTO[]>([]);
  const [budgetQuery, setBudgetQuery] = useState('I have ₹150. I want a filling vegetarian dinner.');
  const [maxBudget, setMaxBudget] = useState(150);
  const [vegOnly, setVegOnly] = useState(true);
  const [recResult, setRecResult] = useState<any | null>(null);
  const [recLoading, setRecLoading] = useState(false);

  useEffect(() => {
    const params = new URLSearchParams({ location: discoveryLocationSlug });
    if (tab !== 'all') params.set('deal_type', tab);
    apiRequest<{ deals: DealDTO[] }>(`/api/deals?${params.toString()}`)
      .then((res) => setDeals(res.deals || []))
      .catch(() => {});
  }, [discoveryLocationSlug, tab]);

  const runBudgetEngine = async (e?: React.FormEvent) => {
    e?.preventDefault();
    setRecLoading(true);
    try {
      const res = await apiRequest('/api/recommendations/budget', {
        method: 'POST',
        body: JSON.stringify({
          query: budgetQuery,
          max_budget: maxBudget,
          veg_only: vegOnly,
          location_slug: discoveryLocationSlug,
          limit: 6,
        }),
      });
      setRecResult(res);
    } catch (err: any) {
      if (e) showToast(err?.message || 'Could not run budget matcher.', 'error');
    } finally {
      setRecLoading(false);
    }
  };

  useEffect(() => {
    runBudgetEngine();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [discoveryLocationSlug]);

  return (
    <div className="mx-auto max-w-7xl px-4 md:px-6 py-6 space-y-8">
      <div>
        <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-brand-600">
          <Percent className="w-3.5 h-3.5" /> Student Savers · {discoveryLocationCity}
        </span>
        <h1 className="mt-1 text-3xl font-extrabold text-charcoal">Eat well on a student budget</h1>
        <p className="mt-1 text-sm text-muted">
          Item prices and estimated taxes/delivery fees are shown separately. Offers marked as proposed are prototype demo data.
        </p>
      </div>

      {/* Budget Recommendation Engine */}
      <section className="rounded-[2rem] bg-gradient-to-br from-brand-50 via-white to-amber-50/70 border border-brand-200/70 p-6 md:p-8 shadow-card">
        <div className="flex items-center gap-2 mb-3">
          <Sparkles className="w-5 h-5 text-brand-500" />
          <h2 className="text-xl font-extrabold text-charcoal">Budget Meal Matcher</h2>
        </div>

        <form onSubmit={runBudgetEngine} className="space-y-4">
          <div className="flex flex-col md:flex-row gap-3">
            <input
              type="text"
              value={budgetQuery}
              onChange={(e) => setBudgetQuery(e.target.value)}
              placeholder='Try: "I have ₹150. I want a filling vegetarian dinner."'
              className="flex-1 rounded-2xl border border-black/10 bg-white px-4 py-3 text-sm outline-none focus:border-brand-500"
            />
            <div className="flex items-center gap-2">
              <input
                type="number"
                min={50}
                max={5000}
                value={maxBudget}
                onChange={(e) => setMaxBudget(Number(e.target.value))}
                className="w-24 rounded-2xl border border-black/10 bg-white px-3 py-3 text-sm font-bold text-charcoal outline-none"
                title="Max budget (INR)"
              />
              <button
                type="button"
                onClick={() => setVegOnly((v) => !v)}
                className={`rounded-2xl px-4 py-3 text-xs font-bold border transition ${
                  vegOnly ? 'bg-emerald-600 text-white border-emerald-600' : 'bg-white text-charcoal border-black/10'
                }`}
              >
                Veg
              </button>
              <button
                type="submit"
                disabled={recLoading}
                className="rounded-2xl bg-brand-500 px-5 py-3 text-xs font-bold text-white hover:bg-brand-600 transition shrink-0"
              >
                {recLoading ? 'Matching...' : 'Find Meals'}
              </button>
            </div>
          </div>
        </form>

        {recResult && (
          <div className="mt-6 space-y-3">
            <p className="text-xs text-muted">
              Parsed budget: <strong className="text-charcoal">₹{Math.round(recResult.parsed_intent.per_person_budget)}/person</strong> ·{' '}
              Dietary: <strong className="text-charcoal">{recResult.parsed_intent.veg_only ? 'Vegetarian' : 'Any'}</strong> ·{' '}
              Found <strong className="text-charcoal">{recResult.count}</strong> matching options
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {recResult.recommendations.map((rec: any) => (
                <div key={rec.menu_item_id} className="rounded-2xl bg-white border border-black/[0.06] p-4 shadow-sm flex flex-col">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <p className="font-bold text-sm text-charcoal">{rec.dish_name}</p>
                      <Link to={`/food/${rec.restaurant.id}`} className="text-xs font-semibold text-brand-600 hover:underline">
                        {rec.restaurant.name} · {rec.restaurant.area}
                      </Link>
                    </div>
                    <span className="rounded-xl bg-brand-50 px-2.5 py-1 text-sm font-extrabold text-brand-700">
                      ₹{Math.round(rec.item_price)}
                    </span>
                  </div>

                  <ul className="mt-3 space-y-1 text-[11px] text-muted">
                    {rec.reasons.slice(0, 3).map((reason: string, i: number) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <ShieldCheck className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
                        <span>{reason}</span>
                      </li>
                    ))}
                  </ul>

                  <div className="mt-3 rounded-xl bg-ivory px-3 py-2 text-[11px] text-charcoal/80 space-y-0.5">
                    <div className="flex justify-between">
                      <span>Base item price</span>
                      <span className="font-semibold">₹{Math.round(rec.item_price)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Est. tax (5%)</span>
                      <span>₹{rec.estimated_taxes.toFixed(0)}</span>
                    </div>
                    {rec.estimated_delivery_fee > 0 && (
                      <div className="flex justify-between">
                        <span>Est. delivery fee</span>
                        <span>₹{rec.estimated_delivery_fee.toFixed(0)}</span>
                      </div>
                    )}
                    <div className="flex justify-between font-bold border-t border-black/5 pt-1">
                      <span>Est. Total ({rec.estimated_delivery_fee > 0 ? 'delivery' : 'dine-in'})</span>
                      <span>₹{Math.round(rec.estimated_delivery_fee > 0 ? rec.estimated_total_delivery : rec.estimated_total_dine_in)}</span>
                    </div>
                  </div>

                  <button
                    onClick={() =>
                      addToCart({
                        restaurant_id: rec.restaurant.id,
                        restaurant_name: rec.restaurant.name,
                        item_id: String(rec.menu_item_id),
                        item_name: rec.dish_name,
                        price: rec.item_price,
                        is_veg: rec.is_veg,
                      })
                    }
                    className="mt-auto pt-3 w-full rounded-xl bg-charcoal py-2 text-xs font-bold text-white hover:bg-brand-600 transition"
                  >
                    Add to Demo Cart
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}
      </section>

      {/* Deal Collection Tabs */}
      <section className="space-y-4">
        <div className="flex gap-2 overflow-x-auto no-scrollbar pb-1">
          {TABS.map((t) => (
            <button
              key={t.key}
              onClick={() => {
                setTab(t.key);
                setSearchParams(t.key === 'all' ? {} : { type: t.key });
              }}
              className={`shrink-0 rounded-full px-4 py-2 text-xs font-bold border transition ${
                tab === t.key
                  ? 'bg-charcoal text-white border-charcoal'
                  : 'bg-white text-charcoal/80 border-black/10 hover:border-brand-300'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {deals.map((d) => (
            <div key={d.id} className="rounded-3xl bg-white border border-black/[0.06] p-5 shadow-card flex flex-col">
              <div className="flex items-center justify-between gap-2">
                <span className="rounded-full bg-amber-50 px-2.5 py-0.5 text-[10px] font-bold text-amber-800 border border-amber-200">
                  Proposed Offer · Demo
                </span>
                {d.promo_code && (
                  <span className="rounded-lg border border-dashed border-brand-400 px-2 py-0.5 text-[10px] font-bold text-brand-700">
                    {d.promo_code}
                  </span>
                )}
              </div>
              <h3 className="mt-3 font-bold text-base text-charcoal">{d.title}</h3>
              <p className="mt-1 text-xs text-muted">{d.description}</p>
              <p className="mt-2 text-xs font-semibold text-brand-600">{d.restaurant?.name} · {d.restaurant?.area}</p>

              <div className="mt-4 pt-3 border-t border-black/5 flex items-center justify-between">
                <div>
                  <span className="text-xl font-extrabold text-charcoal">₹{Math.round(d.deal_price)}</span>
                  {d.original_price && (
                    <span className="ml-2 text-xs text-muted line-through">₹{Math.round(d.original_price)}</span>
                  )}
                  <p className="text-[10px] text-muted">+~₹{Math.round(d.estimated_charges)} est. charges</p>
                </div>
                <Link
                  to={`/food/${d.restaurant_id}#menu`}
                  className="inline-flex items-center gap-1 rounded-xl bg-brand-500 px-3 py-2 text-xs font-bold text-white hover:bg-brand-600"
                >
                  View <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};
