import React, { useEffect, useState } from 'react';
import { Link, NavLink, Outlet } from 'react-router-dom';
import {
  Home,
  UtensilsCrossed,
  CalendarHeart,
  Users,
  UserCircle,
  MapPin,
  GraduationCap,
  Bell,
  ShoppingBag,
  Shield,
  ChevronDown,
  Sparkles,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';
import { AuthModal } from '../components/AuthModal';
import { BiteMateDrawer } from '../components/BiteMateDrawer';
import { CartDrawer } from '../components/CartDrawer';

const NAV_ITEMS = [
  { to: '/', label: 'Home', icon: Home, end: true },
  { to: '/food', label: 'Food', icon: UtensilsCrossed },
  { to: '/events', label: 'Events', icon: CalendarHeart },
  { to: '/community', label: 'Community', icon: Users },
  { to: '/profile', label: 'Profile', icon: UserCircle },
];

export const AppLayout: React.FC = () => {
  const {
    user,
    locations,
    discoveryLocationSlug,
    discoveryLocationCity,
    campusName,
    mcpStatus,
    cart,
    setCartOpen,
    switchLocation,
    setAuthModalOpen,
  } = useApp();

  const [locDropdown, setLocDropdown] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState<any[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    if (!user) {
      setNotifications([]);
      setUnreadCount(0);
      return;
    }
    apiRequest<any>('/api/notifications')
      .then((res) => {
        setNotifications(res.notifications || []);
        setUnreadCount(res.unread_count || 0);
      })
      .catch(() => {});
  }, [user]);

  const markAllRead = async () => {
    if (!user) return;
    await apiRequest('/api/notifications/read-all', { method: 'POST' }).catch(() => {});
    setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
    setUnreadCount(0);
  };

  const cartItemCount = cart?.items?.reduce((sum, i) => sum + i.quantity, 0) || 0;

  return (
    <div className="min-h-screen flex flex-col bg-ivory text-charcoal">
      {/* Top Prototype Notice Bar */}
      <div className="bg-charcoal text-white/85 text-[11px] px-4 py-1.5 flex items-center justify-center gap-2 text-center">
        <Sparkles className="w-3 h-3 text-brand-400 shrink-0" />
        <span>
          <strong>Swiggy Food for Thought 2.0</strong> innovation prototype ·{' '}
          <span className={mcpStatus?.is_live ? 'text-emerald-400 font-semibold' : 'text-brand-300 font-semibold'}>
            {mcpStatus?.is_live ? 'LIVE Swiggy MCP' : 'DEMO MODE (Simulated Menu & Offers)'}
          </span>{' '}
          · Not an officially launched Swiggy product.
        </span>
      </div>

      {/* Desktop & Mobile Header */}
      <header className="sticky top-0 z-30 glass-nav border-b border-black/[0.06]">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-3 px-4 py-3 md:px-6">
          {/* Brand + Location Split */}
          <div className="flex items-center gap-3 min-w-0">
            <Link to="/" className="flex items-center gap-2.5 shrink-0">
              <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-brand-500 text-white shadow-sm font-extrabold text-lg">
                SC
              </div>
              <div className="hidden sm:block leading-tight">
                <p className="font-extrabold text-[15px] tracking-tight text-charcoal">
                  Swiggy <span className="text-brand-500">Campus Connect</span>
                </p>
                <p className="text-[10px] font-medium text-muted">
                  Good food. Better prices. Stronger campus connections.
                </p>
              </div>
            </Link>

            {/* Independent Discovery City Selector */}
            <div className="relative">
              <button
                type="button"
                onClick={() => setLocDropdown((o) => !o)}
                className="flex items-center gap-1.5 rounded-full border border-black/10 bg-white px-3 py-1.5 text-xs font-semibold text-charcoal shadow-sm hover:border-brand-300 transition"
              >
                <MapPin className="w-3.5 h-3.5 text-brand-500 shrink-0" />
                <span className="truncate max-w-[110px]">{discoveryLocationCity}</span>
                <ChevronDown className="w-3.5 h-3.5 text-muted" />
              </button>

              {locDropdown && (
                <div className="absolute left-0 mt-2 w-64 rounded-2xl bg-white p-2 shadow-floating border border-black/10 z-50">
                  <p className="px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-muted">
                    Food Discovery City
                  </p>
                  {locations.map((loc) => (
                    <button
                      key={loc.slug}
                      onClick={() => {
                        switchLocation(loc.slug);
                        setLocDropdown(false);
                      }}
                      className={`flex w-full items-center justify-between rounded-xl px-3 py-2 text-left text-xs transition ${
                        loc.slug === discoveryLocationSlug
                          ? 'bg-brand-50 text-brand-700 font-bold'
                          : 'hover:bg-cream text-charcoal'
                      }`}
                    >
                      <div>
                        <p>{loc.city}, {loc.state}</p>
                        <p className="text-[10px] font-normal text-muted">{loc.default_area}</p>
                      </div>
                      {loc.slug === discoveryLocationSlug && (
                        <span className="h-2 w-2 rounded-full bg-brand-500" />
                      )}
                    </button>
                  ))}
                  <div className="mt-1.5 border-t border-black/5 px-3 pt-2 pb-1 text-[10px] text-muted">
                    <span className="font-semibold text-charcoal">Campus Community:</span> {campusName} (kept separate)
                  </div>
                </div>
              )}
            </div>

            {/* Separate Campus Badge (desktop) */}
            <Link
              to="/community"
              className="hidden lg:inline-flex items-center gap-1.5 rounded-full bg-brand-50 px-3 py-1.5 text-[11px] font-semibold text-brand-700 border border-brand-100"
            >
              <GraduationCap className="w-3.5 h-3.5" />
              <span>{campusName}</span>
            </Link>
          </div>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center gap-1">
            {NAV_ITEMS.map(({ to, label, end }) => (
              <NavLink
                key={to}
                to={to}
                end={end}
                className={({ isActive }) =>
                  `rounded-full px-3.5 py-2 text-sm font-semibold transition ${
                    isActive
                      ? 'bg-charcoal text-white shadow-sm'
                      : 'text-charcoal/75 hover:bg-cream hover:text-charcoal'
                  }`
                }
              >
                {label}
              </NavLink>
            ))}
          </nav>

          {/* Right actions */}
          <div className="flex items-center gap-2">
            {user?.role === 'admin' && (
              <Link
                to="/admin"
                className="hidden sm:inline-flex items-center gap-1.5 rounded-full border border-black/15 bg-white px-3 py-1.5 text-xs font-bold text-charcoal hover:bg-cream"
              >
                <Shield className="w-3.5 h-3.5 text-brand-500" /> Admin
              </Link>
            )}

            <button
              type="button"
              onClick={() => setCartOpen(true)}
              aria-label="Open cart"
              className="relative flex h-9 w-9 items-center justify-center rounded-full border border-black/10 bg-white text-charcoal hover:bg-cream transition"
            >
              <ShoppingBag className="w-4 h-4" />
              {cartItemCount > 0 && (
                <span className="absolute -right-1 -top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-brand-500 px-1 text-[10px] font-bold text-white">
                  {cartItemCount}
                </span>
              )}
            </button>

            <div className="relative">
              <button
                type="button"
                onClick={() => {
                  if (!user) {
                    setAuthModalOpen(true);
                    return;
                  }
                  setNotifOpen((o) => !o);
                }}
                aria-label="Notifications"
                className="relative flex h-9 w-9 items-center justify-center rounded-full border border-black/10 bg-white text-charcoal hover:bg-cream transition"
              >
                <Bell className="w-4 h-4" />
                {unreadCount > 0 && (
                  <span className="absolute right-1.5 top-1.5 h-2 w-2 rounded-full bg-brand-500" />
                )}
              </button>

              {notifOpen && (
                <div className="absolute right-0 mt-2 w-80 rounded-2xl bg-white p-3 shadow-floating border border-black/10 z-50">
                  <div className="flex items-center justify-between pb-2 border-b border-black/5">
                    <p className="text-xs font-bold text-charcoal">Notifications</p>
                    {unreadCount > 0 && (
                      <button onClick={markAllRead} className="text-[11px] font-semibold text-brand-600 hover:underline">
                        Mark all read
                      </button>
                    )}
                  </div>
                  <div className="mt-2 max-h-72 overflow-y-auto space-y-2">
                    {notifications.length === 0 ? (
                      <p className="py-4 text-center text-xs text-muted">You're all caught up!</p>
                    ) : (
                      notifications.map((n) => (
                        <div
                          key={n.id}
                          className={`rounded-xl p-2.5 text-xs ${n.is_read ? 'bg-ivory/60' : 'bg-brand-50 border border-brand-100'}`}
                        >
                          <p className="font-bold text-charcoal">{n.title}</p>
                          <p className="mt-0.5 text-muted">{n.body}</p>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            {user ? (
              <Link
                to="/profile"
                className="flex h-9 w-9 items-center justify-center rounded-full bg-brand-500 text-xs font-extrabold text-white shadow-sm"
                title={user.profile?.full_name || user.email}
              >
                {(user.profile?.full_name || user.email).slice(0, 2).toUpperCase()}
              </Link>
            ) : (
              <button
                type="button"
                onClick={() => setAuthModalOpen(true)}
                className="rounded-full bg-brand-500 px-3.5 py-2 text-xs font-bold text-white shadow-sm hover:bg-brand-600 transition"
              >
                Sign In
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 pb-24 md:pb-12">
        <Outlet />
      </main>

      {/* Clean Footer */}
      <footer className="hidden md:block border-t border-black/5 bg-white py-8 px-6">
        <div className="mx-auto flex max-w-7xl flex-col sm:flex-row items-center justify-between gap-4 text-xs text-muted">
          <div>
            <p className="font-bold text-charcoal">Swiggy Campus Connect — Innovation Prototype</p>
            <p className="mt-0.5">
              Built for Swiggy Food for Thought 2.0 · Discovery: {discoveryLocationCity} · Campus: {campusName}
            </p>
          </div>
          <div className="flex items-center gap-4">
            <Link to="/savers" className="hover:text-brand-600 font-medium">Student Savers</Link>
            <Link to="/integrations" className="hover:text-brand-600 font-medium">Swiggy MCP</Link>
            <Link to="/events" className="hover:text-brand-600 font-medium">Plan With Friends</Link>
            {user?.role === 'admin' && (
              <Link to="/admin" className="hover:text-brand-600 font-medium">Admin Panel</Link>
            )}
          </div>
        </div>
      </footer>

      {/* Mobile Persistent Bottom Navigation */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 z-30 glass-nav border-t border-black/[0.08] px-2 py-2 flex items-center justify-around">
        {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `flex flex-col items-center gap-0.5 rounded-2xl px-3 py-1.5 text-[11px] font-semibold transition ${
                isActive ? 'text-brand-600' : 'text-muted'
              }`
            }
          >
            {({ isActive }) => (
              <>
                <Icon className={`w-5 h-5 ${isActive ? 'stroke-[2.5]' : ''}`} />
                <span>{label}</span>
              </>
            )}
          </NavLink>
        ))}
      </nav>

      {/* Global Overlays */}
      <BiteMateDrawer />
      <CartDrawer />
      <AuthModal />
    </div>
  );
};
