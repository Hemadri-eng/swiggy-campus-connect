import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  UserCircle,
  LogOut,
  Shield,
  GraduationCap,
  MapPin,
  Heart,
  CalendarHeart,
  Plug,
  Save,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';
import { EventDTO, RestaurantDTO } from '../types';

export const ProfilePage: React.FC = () => {
  const { user, locations, colleges, mcpStatus, setAuthModalOpen, logout, refreshUser, showToast } = useApp();

  const [fullName, setFullName] = useState('');
  const [course, setCourse] = useState('');
  const [year, setYear] = useState('');
  const [bio, setBio] = useState('');
  const [diet, setDiet] = useState('any');
  const [budget, setBudget] = useState(150);
  const [locId, setLocId] = useState<number | ''>('');
  const [colId, setColId] = useState<number | ''>('');
  const [showCollegePublicly, setShowCollegePublicly] = useState(true);
  const [saving, setSaving] = useState(false);

  const [savedRestaurants, setSavedRestaurants] = useState<RestaurantDTO[]>([]);
  const [myEvents, setMyEvents] = useState<EventDTO[]>([]);

  useEffect(() => {
    if (!user?.profile) return;
    setFullName(user.profile.full_name || '');
    setCourse(user.profile.course || '');
    setYear(user.profile.year || '');
    setBio(user.profile.bio || '');
    setDiet(user.profile.dietary_preference || 'any');
    setBudget(user.profile.budget_preference || 150);
    setLocId(user.profile.discovery_location_id || '');
    setColId(user.profile.college_id || '');
    setShowCollegePublicly(user.profile.show_college_publicly);

    Promise.all([
      apiRequest<RestaurantDTO[]>('/api/profile/saved-restaurants'),
      apiRequest<EventDTO[]>('/api/profile/my-events'),
    ])
      .then(([sr, ev]) => {
        setSavedRestaurants(sr);
        setMyEvents(ev);
      })
      .catch(() => {});
  }, [user]);

  if (!user) {
    return (
      <div className="mx-auto max-w-2xl px-4 py-16 text-center space-y-4">
        <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-3xl bg-brand-50 text-brand-500">
          <UserCircle className="w-8 h-8" />
        </div>
        <h1 className="text-2xl font-extrabold text-charcoal">Sign in to manage your student profile</h1>
        <p className="text-sm text-muted">
          Save favourite Udaipur spots, track event RSVPs, and personalise your budget & dietary preferences.
        </p>
        <div className="flex flex-wrap justify-center gap-3 pt-2">
          <button
            onClick={() => setAuthModalOpen(true)}
            className="rounded-2xl bg-brand-500 px-6 py-3 text-sm font-bold text-white hover:bg-brand-600 transition"
          >
            Sign In / Register
          </button>
          <Link
            to="/integrations"
            className="rounded-2xl border border-black/10 bg-white px-5 py-3 text-sm font-semibold text-charcoal hover:bg-cream"
          >
            Swiggy MCP Settings
          </Link>
        </div>
      </div>
    );
  }

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await apiRequest('/api/profile', {
        method: 'PUT',
        body: JSON.stringify({
          full_name: fullName,
          course,
          year,
          bio,
          dietary_preference: diet,
          budget_preference: Number(budget),
          discovery_location_id: locId || null,
          college_id: colId || null,
          show_college_publicly: showCollegePublicly,
        }),
      });
      await refreshUser();
      showToast('Profile saved!', 'success');
    } catch (err: any) {
      showToast(err.message, 'error');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-5xl px-4 md:px-6 py-6 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-[2rem] bg-white border border-black/[0.06] p-6 shadow-card">
        <div className="flex items-center gap-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-3xl bg-brand-500 text-white text-xl font-extrabold shadow-sm">
            {(user.profile?.full_name || user.email).slice(0, 2).toUpperCase()}
          </div>
          <div>
            <h1 className="text-2xl font-extrabold text-charcoal">{user.profile?.full_name}</h1>
            <p className="text-xs text-muted">{user.email} · <span className="uppercase font-bold">{user.role}</span></p>
            <div className="mt-1.5 flex flex-wrap gap-2 text-[11px] font-semibold">
              <span className="inline-flex items-center gap-1 rounded-full bg-brand-50 px-2.5 py-0.5 text-brand-700">
                <GraduationCap className="w-3 h-3" /> {user.profile?.college_name || 'NMIMS MPSTME, Indore'}
              </span>
              <span className="inline-flex items-center gap-1 rounded-full bg-cream px-2.5 py-0.5 text-charcoal">
                <MapPin className="w-3 h-3 text-brand-500" /> Exploring {user.profile?.discovery_location_city}
              </span>
            </div>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          {user.role === 'admin' && (
            <Link to="/admin" className="inline-flex items-center gap-1.5 rounded-xl bg-charcoal px-4 py-2 text-xs font-bold text-white hover:bg-brand-600">
              <Shield className="w-3.5 h-3.5" /> Admin Panel
            </Link>
          )}
          <Link to="/integrations" className="inline-flex items-center gap-1.5 rounded-xl border border-black/10 bg-white px-4 py-2 text-xs font-bold text-charcoal hover:bg-cream">
            <Plug className="w-3.5 h-3.5 text-brand-500" /> Swiggy MCP ({mcpStatus?.is_live ? 'LIVE' : 'DEMO'})
          </Link>
          <button onClick={logout} className="inline-flex items-center gap-1.5 rounded-xl border border-red-200 bg-red-50 px-4 py-2 text-xs font-bold text-red-700 hover:bg-red-100">
            <LogOut className="w-3.5 h-3.5" /> Sign Out
          </button>
        </div>
      </div>

      {/* Edit Profile Form */}
      <form onSubmit={handleSave} className="rounded-3xl bg-white border border-black/[0.06] p-6 shadow-card space-y-4">
        <h2 className="text-lg font-extrabold text-charcoal">Edit Student Profile & Preferences</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="text-xs font-bold text-charcoal">Full Name</label>
            <input value={fullName} onChange={(e) => setFullName(e.target.value)} className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none focus:border-brand-500" />
          </div>
          <div>
            <label className="text-xs font-bold text-charcoal">Dietary Preference</label>
            <select value={diet} onChange={(e) => setDiet(e.target.value)} className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none">
              <option value="veg">Vegetarian</option>
              <option value="any">No Restriction / Any</option>
              <option value="eggetarian">Eggetarian</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-bold text-charcoal">Course</label>
            <input value={course} onChange={(e) => setCourse(e.target.value)} className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none focus:border-brand-500" />
          </div>
          <div>
            <label className="text-xs font-bold text-charcoal">Year & Default Meal Budget (₹)</label>
            <div className="mt-1 flex gap-2">
              <input value={year} onChange={(e) => setYear(e.target.value)} placeholder="3rd Year" className="w-1/2 rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none" />
              <input type="number" min={50} value={budget} onChange={(e) => setBudget(Number(e.target.value))} className="w-1/2 rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none" />
            </div>
          </div>
          <div>
            <label className="text-xs font-bold text-charcoal">Food Discovery Location (separate)</label>
            <select value={locId} onChange={(e) => setLocId(Number(e.target.value))} className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none">
              {locations.map((l) => (
                <option key={l.id} value={l.id}>{l.city}, {l.state}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="text-xs font-bold text-charcoal">Campus Community (separate)</label>
            <select value={colId} onChange={(e) => setColId(Number(e.target.value))} className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2.5 text-sm outline-none">
              {colleges.map((c) => (
                <option key={c.id} value={c.id}>{c.name}</option>
              ))}
            </select>
          </div>
        </div>
        <div>
          <label className="text-xs font-bold text-charcoal">Short Bio</label>
          <textarea rows={2} value={bio} onChange={(e) => setBio(e.target.value)} className="mt-1 w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none focus:border-brand-500" />
        </div>
        <label className="flex items-center gap-2 text-xs text-charcoal cursor-pointer">
          <input type="checkbox" checked={showCollegePublicly} onChange={(e) => setShowCollegePublicly(e.target.checked)} className="accent-brand-500" />
          Show my college name publicly on community posts & events (email is always kept private)
        </label>
        <button type="submit" disabled={saving} className="inline-flex items-center gap-2 rounded-2xl bg-brand-500 px-5 py-2.5 text-sm font-bold text-white hover:bg-brand-600 transition">
          <Save className="w-4 h-4" /> {saving ? 'Saving...' : 'Save Changes'}
        </button>
      </form>

      {/* Saved Spots + My Events */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="rounded-3xl bg-white border border-black/[0.06] p-6 shadow-card">
          <h3 className="flex items-center gap-2 text-base font-extrabold text-charcoal mb-3">
            <Heart className="w-4 h-4 text-brand-500" /> Saved Restaurants ({savedRestaurants.length})
          </h3>
          {savedRestaurants.length === 0 ? (
            <p className="text-xs text-muted">Tap the heart icon on any place to save it here.</p>
          ) : (
            <div className="space-y-2">
              {savedRestaurants.map((r) => (
                <Link key={r.id} to={`/food/${r.id}`} className="block rounded-2xl bg-ivory px-4 py-3 hover:bg-brand-50 transition">
                  <p className="font-bold text-sm text-charcoal">{r.name}</p>
                  <p className="text-[11px] text-muted">{r.category} · {r.area}</p>
                </Link>
              ))}
            </div>
          )}
        </div>

        <div className="rounded-3xl bg-white border border-black/[0.06] p-6 shadow-card">
          <h3 className="flex items-center gap-2 text-base font-extrabold text-charcoal mb-3">
            <CalendarHeart className="w-4 h-4 text-brand-500" /> My Events ({myEvents.length})
          </h3>
          {myEvents.length === 0 ? (
            <p className="text-xs text-muted">Create or RSVP to an event in Plan With Friends.</p>
          ) : (
            <div className="space-y-2">
              {myEvents.map((ev) => (
                <Link key={ev.id} to={`/events/${ev.id}`} className="block rounded-2xl bg-ivory px-4 py-3 hover:bg-brand-50 transition">
                  <p className="font-bold text-sm text-charcoal">{ev.title}</p>
                  <p className="text-[11px] text-muted">{ev.event_date} · RSVP: {ev.my_rsvp || 'Organiser'}</p>
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
