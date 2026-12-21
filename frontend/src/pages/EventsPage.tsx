import React, { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import { CalendarPlus, Users, MapPin, Lock, Globe, X, Sparkles, ArrowRight } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';
import { EventDTO, RestaurantDTO } from '../types';

interface EventCategory {
  id: number;
  slug: string;
  name: string;
  description?: string;
}

export const EventsPage: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [searchParams] = useSearchParams();
  const { user, discoveryLocationSlug, setAuthModalOpen, showToast } = useApp();

  const [categories, setCategories] = useState<EventCategory[]>([]);
  const [events, setEvents] = useState<EventDTO[]>([]);
  const [restaurants, setRestaurants] = useState<RestaurantDTO[]>([]);
  const [filterCat, setFilterCat] = useState('all');
  const [wizardOpen, setWizardOpen] = useState(searchParams.get('create') === '1');
  const [step, setStep] = useState(1);

  // Wizard state
  const [title, setTitle] = useState('');
  const [category, setCategory] = useState('birthday');
  const [eventDate, setEventDate] = useState('2026-12-28');
  const [eventTime, setEventTime] = useState('19:30');
  const [locationText, setLocationText] = useState('');
  const [expectedParticipants, setExpectedParticipants] = useState(6);
  const [totalBudget, setTotalBudget] = useState(1800);
  const [vegRequirement, setVegRequirement] = useState('veg_only');
  const [foodPreferences, setFoodPreferences] = useState('North Indian, Desserts');
  const [selectedRestaurantId, setSelectedRestaurantId] = useState<string>('');
  const [description, setDescription] = useState('');
  const [visibility, setVisibility] = useState<'public' | 'private'>('public');
  const [creating, setCreating] = useState(false);

  const loadEvents = () => {
    const q = filterCat !== 'all' ? `?category=${filterCat}` : '';
    apiRequest<EventDTO[]>(`/api/events${q}`).then(setEvents).catch(() => {});
  };

  useEffect(() => {
    apiRequest<EventCategory[]>('/api/events/categories').then(setCategories).catch(() => {});
    apiRequest<{ results: RestaurantDTO[] }>(`/api/restaurants?location=${discoveryLocationSlug}&limit=30`)
      .then((r) => setRestaurants(r.results || []))
      .catch(() => {});
  }, [discoveryLocationSlug]);

  useEffect(() => {
    loadEvents();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filterCat, user]);

  // Handle BiteMate event planning prefill
  useEffect(() => {
    const prefill = (location.state as any)?.prefill;
    if (prefill) {
      setTitle(prefill.suggested_title || 'Group Celebration');
      setCategory(prefill.category || 'birthday');
      setExpectedParticipants(prefill.expected_participants || 6);
      setTotalBudget(prefill.total_budget || 1800);
      setVegRequirement(prefill.veg_requirement || 'mixed');
      setWizardOpen(true);
      setStep(1);
    }
  }, [location.state]);

  const handleOpenWizard = () => {
    if (!user) {
      setAuthModalOpen(true);
      showToast('Please sign in to organise an event.', 'info');
      return;
    }
    setStep(1);
    setWizardOpen(true);
  };

  const handleCreateEvent = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) {
      setAuthModalOpen(true);
      return;
    }
    setCreating(true);
    try {
      const selectedRest = restaurants.find((r) => String(r.id) === selectedRestaurantId);
      const created = await apiRequest<EventDTO>('/api/events', {
        method: 'POST',
        body: JSON.stringify({
          title,
          category,
          description,
          event_date: eventDate,
          event_time: eventTime,
          location_text: locationText || selectedRest?.address || 'Udaipur City Centre',
          selected_restaurant_id: selectedRest ? selectedRest.id : null,
          expected_participants: Number(expectedParticipants),
          total_budget: Number(totalBudget),
          per_person_budget: Math.round(Number(totalBudget) / Math.max(1, Number(expectedParticipants))),
          veg_requirement: vegRequirement,
          food_preferences: foodPreferences.split(',').map((s) => s.trim()).filter(Boolean),
          restaurant_preference: selectedRest?.name || null,
          visibility,
        }),
      });
      setWizardOpen(false);
      showToast(`Event created! Invite code: ${created.invite_code}`, 'success');
      navigate(`/events/${created.id}`);
    } catch (err: any) {
      showToast(err.message || 'Could not create event.', 'error');
    } finally {
      setCreating(false);
    }
  };

  return (
    <div className="mx-auto max-w-7xl px-4 md:px-6 py-6 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-brand-600">
            <Sparkles className="w-3.5 h-3.5" /> Plan With Friends
          </span>
          <h1 className="mt-1 text-3xl font-extrabold text-charcoal">
            Food events, parties & meetups
          </h1>
          <p className="mt-1 text-sm text-muted">
            Organise birthdays, hostel dinners, cafe meetups, and farewells with shared budgets & food voting.
          </p>
        </div>

        <button
          onClick={handleOpenWizard}
          className="inline-flex items-center justify-center gap-2 rounded-2xl bg-brand-500 px-5 py-3 text-sm font-bold text-white shadow-sm hover:bg-brand-600 transition shrink-0"
        >
          <CalendarPlus className="w-4 h-4" /> Organise Something
        </button>
      </div>

      {/* Category Filter Pills */}
      <div className="flex gap-2 overflow-x-auto no-scrollbar pb-1">
        <button
          onClick={() => setFilterCat('all')}
          className={`shrink-0 rounded-full px-4 py-1.5 text-xs font-bold border transition ${
            filterCat === 'all' ? 'bg-charcoal text-white border-charcoal' : 'bg-white text-charcoal border-black/10'
          }`}
        >
          All Events
        </button>
        {categories.map((c) => (
          <button
            key={c.slug}
            onClick={() => setFilterCat(c.slug)}
            className={`shrink-0 rounded-full px-4 py-1.5 text-xs font-semibold border transition ${
              filterCat === c.slug ? 'bg-charcoal text-white border-charcoal' : 'bg-white text-charcoal/80 border-black/10 hover:border-brand-300'
            }`}
          >
            {c.name}
          </button>
        ))}
      </div>

      {/* Event Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {events.map((ev) => (
          <Link
            key={ev.id}
            to={`/events/${ev.id}`}
            className="group flex flex-col rounded-3xl bg-white border border-black/[0.06] p-5 shadow-card hover:shadow-cardHover hover:-translate-y-0.5 transition"
          >
            <div className="flex items-center justify-between gap-2 text-[11px] font-semibold">
              <span className="rounded-full bg-brand-50 px-2.5 py-1 text-brand-700 capitalize">
                {ev.category.replace('_', ' ')}
              </span>
              <span className="inline-flex items-center gap-1 text-muted">
                {ev.visibility === 'private' ? <Lock className="w-3 h-3" /> : <Globe className="w-3 h-3" />}
                {ev.visibility === 'private' ? 'Private' : 'Public'}
              </span>
            </div>

            <h3 className="mt-3 text-lg font-extrabold text-charcoal group-hover:text-brand-600 transition">
              {ev.title}
            </h3>
            <p className="mt-1 text-xs text-muted line-clamp-2">{ev.description || 'Group food outing & RSVP plan.'}</p>

            <div className="mt-4 space-y-1.5 text-xs text-charcoal/85">
              <p className="font-semibold">{ev.event_date} · {ev.event_time}</p>
              <p className="flex items-center gap-1.5 text-muted">
                <MapPin className="w-3.5 h-3.5 text-brand-500 shrink-0" />
                <span className="line-clamp-1">{ev.location_text}</span>
              </p>
            </div>

            <div className="mt-auto pt-4 border-t border-black/5 flex items-center justify-between text-xs">
              <span className="inline-flex items-center gap-1.5 font-semibold text-charcoal">
                <Users className="w-3.5 h-3.5 text-brand-500" />
                {ev.participants_count}/{ev.expected_participants} joined
              </span>
              {ev.per_person_budget && (
                <span className="rounded-lg bg-cream px-2.5 py-1 font-bold text-charcoal">
                  ~₹{Math.round(ev.per_person_budget)}/person
                </span>
              )}
            </div>

            <div className="mt-3 flex items-center justify-between text-[11px] font-bold text-brand-600">
              <span>{ev.my_rsvp === 'going' ? '✓ You are going' : ev.my_rsvp === 'maybe' ? 'Marked Maybe' : 'View details & RSVP'}</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </div>
          </Link>
        ))}
      </div>

      {/* Event Creation Wizard Modal */}
      {wizardOpen && (
        <div className="fixed inset-0 z-[80] flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm">
          <div className="relative w-full max-w-xl rounded-3xl bg-white p-6 shadow-floating max-h-[90vh] overflow-y-auto">
            <button
              onClick={() => setWizardOpen(false)}
              className="absolute right-4 top-4 rounded-full p-2 text-muted hover:bg-cream"
            >
              <X className="w-5 h-5" />
            </button>

            <div className="mb-5">
              <p className="text-[11px] font-bold uppercase tracking-wider text-brand-600">
                Step {step} of 3 · Plan With Friends Wizard
              </p>
              <h2 className="mt-1 text-2xl font-extrabold text-charcoal">Organise an event</h2>
              <div className="mt-3 flex gap-1.5">
                {[1, 2, 3].map((s) => (
                  <div key={s} className={`h-1.5 flex-1 rounded-full ${s <= step ? 'bg-brand-500' : 'bg-cream'}`} />
                ))}
              </div>
            </div>

            <form onSubmit={handleCreateEvent} className="space-y-4">
              {step === 1 && (
                <>
                  <div>
                    <label className="text-xs font-bold text-charcoal">Event Name</label>
                    <input
                      type="text"
                      required
                      value={title}
                      onChange={(e) => setTitle(e.target.value)}
                      placeholder="e.g. Riya's Birthday Dinner"
                      className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none focus:border-brand-500"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="text-xs font-bold text-charcoal">Category</label>
                      <select
                        value={category}
                        onChange={(e) => setCategory(e.target.value)}
                        className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none"
                      >
                        {categories.map((c) => (
                          <option key={c.slug} value={c.slug}>{c.name}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="text-xs font-bold text-charcoal">Visibility</label>
                      <select
                        value={visibility}
                        onChange={(e) => setVisibility(e.target.value as 'public' | 'private')}
                        className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none"
                      >
                        <option value="public">Public (open campus meetup)</option>
                        <option value="private">Private (invite only)</option>
                      </select>
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="text-xs font-bold text-charcoal">Date</label>
                      <input
                        type="date"
                        required
                        value={eventDate}
                        onChange={(e) => setEventDate(e.target.value)}
                        className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none"
                      />
                    </div>
                    <div>
                      <label className="text-xs font-bold text-charcoal">Time</label>
                      <input
                        type="time"
                        required
                        value={eventTime}
                        onChange={(e) => setEventTime(e.target.value)}
                        className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none"
                      />
                    </div>
                  </div>
                </>
              )}

              {step === 2 && (
                <>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="text-xs font-bold text-charcoal">Expected People</label>
                      <input
                        type="number"
                        min={2}
                        max={200}
                        value={expectedParticipants}
                        onChange={(e) => setExpectedParticipants(Number(e.target.value))}
                        className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none"
                      />
                    </div>
                    <div>
                      <label className="text-xs font-bold text-charcoal">Total Budget (₹)</label>
                      <input
                        type="number"
                        min={100}
                        value={totalBudget}
                        onChange={(e) => setTotalBudget(Number(e.target.value))}
                        className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none"
                      />
                    </div>
                  </div>
                  <div className="rounded-xl bg-brand-50 border border-brand-100 px-3.5 py-2.5 text-xs font-semibold text-brand-800">
                    Calculated per-person budget: <strong>₹{Math.round(totalBudget / Math.max(1, expectedParticipants))}</strong>
                  </div>
                  <div>
                    <label className="text-xs font-bold text-charcoal">Dietary Requirement</label>
                    <select
                      value={vegRequirement}
                      onChange={(e) => setVegRequirement(e.target.value)}
                      className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none"
                    >
                      <option value="veg_only">Vegetarian Only</option>
                      <option value="mixed">Mixed (Veg + Non-Veg)</option>
                      <option value="non_veg_preferred">Non-Veg Preferred</option>
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-bold text-charcoal">Food Preferences (comma-separated)</label>
                    <input
                      type="text"
                      value={foodPreferences}
                      onChange={(e) => setFoodPreferences(e.target.value)}
                      placeholder="Rajasthani, Cafe, Cake, South Indian"
                      className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none"
                    />
                  </div>
                </>
              )}

              {step === 3 && (
                <>
                  <div>
                    <label className="text-xs font-bold text-charcoal">Preferred Restaurant (optional)</label>
                    <select
                      value={selectedRestaurantId}
                      onChange={(e) => {
                        setSelectedRestaurantId(e.target.value);
                        const match = restaurants.find((r) => String(r.id) === e.target.value);
                        if (match && !locationText) setLocationText(match.address);
                      }}
                      className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none"
                    >
                      <option value="">Decide later with friends</option>
                      {restaurants.map((r) => (
                        <option key={r.id} value={r.id}>{r.name} ({r.area})</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="text-xs font-bold text-charcoal">Location / Meeting Point</label>
                    <input
                      type="text"
                      required
                      value={locationText}
                      onChange={(e) => setLocationText(e.target.value)}
                      placeholder="e.g. Aosa Bakehouse, Near UIT Circle, Udaipur"
                      className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none"
                    />
                  </div>
                  <div>
                    <label className="text-xs font-bold text-charcoal">Description</label>
                    <textarea
                      rows={3}
                      value={description}
                      onChange={(e) => setDescription(e.target.value)}
                      placeholder="Share vibe, dress code, or cake-splitting plan..."
                      className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none"
                    />
                  </div>
                </>
              )}

              <div className="flex items-center justify-between pt-3 border-t border-black/5">
                {step > 1 ? (
                  <button
                    type="button"
                    onClick={() => setStep(step - 1)}
                    className="rounded-xl border border-black/10 px-4 py-2.5 text-xs font-bold text-charcoal hover:bg-cream"
                  >
                    Back
                  </button>
                ) : (
                  <div />
                )}

                {step < 3 ? (
                  <button
                    type="button"
                    onClick={() => setStep(step + 1)}
                    className="rounded-xl bg-charcoal px-5 py-2.5 text-xs font-bold text-white hover:bg-brand-600 transition"
                  >
                    Next Step
                  </button>
                ) : (
                  <button
                    type="submit"
                    disabled={creating}
                    className="rounded-xl bg-brand-500 px-6 py-2.5 text-xs font-bold text-white hover:bg-brand-600 transition disabled:opacity-50"
                  >
                    {creating ? 'Creating...' : 'Create Event & Generate Invite'}
                  </button>
                )}
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
