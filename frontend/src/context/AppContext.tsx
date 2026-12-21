import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { apiRequest, getSessionId, getStoredToken, setStoredToken } from '../services/api';
import { CartDTO, CollegeItem, LocationItem, MCPStatusDTO, User } from '../types';

interface Toast {
  id: number;
  message: string;
  tone: 'success' | 'info' | 'error';
}

interface AppContextValue {
  user: User | null;
  authLoading: boolean;
  locations: LocationItem[];
  colleges: CollegeItem[];
  discoveryLocationSlug: string;
  discoveryLocationCity: string;
  campusName: string;
  campusCity: string;
  mcpStatus: MCPStatusDTO | null;
  cart: CartDTO | null;
  cartOpen: boolean;
  setCartOpen: (open: boolean) => void;
  biteMateOpen: boolean;
  biteMatePrefill: string;
  openBiteMate: (prefill?: string) => void;
  closeBiteMate: () => void;
  authModalOpen: boolean;
  setAuthModalOpen: (open: boolean) => void;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: {
    email: string;
    password: string;
    full_name: string;
    course?: string;
    year?: string;
    dietary_preference?: string;
  }) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
  switchLocation: (slug: string) => Promise<void>;
  refreshMCPStatus: () => Promise<void>;
  refreshCart: () => Promise<void>;
  addToCart: (item: {
    restaurant_id: number;
    restaurant_name: string;
    item_id: string;
    item_name: string;
    price: number;
    quantity?: number;
    is_veg: boolean;
  }) => Promise<void>;
  clearCart: () => Promise<void>;
  showToast: (message: string, tone?: 'success' | 'info' | 'error') => void;
}

const AppContext = createContext<AppContextValue | null>(null);

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [locations, setLocations] = useState<LocationItem[]>([]);
  const [colleges, setColleges] = useState<CollegeItem[]>([]);
  const [discoveryLocationSlug, setDiscoveryLocationSlug] = useState<string>(
    localStorage.getItem('scc_discovery_loc') || 'udaipur'
  );
  const [mcpStatus, setMcpStatus] = useState<MCPStatusDTO | null>(null);
  const [cart, setCart] = useState<CartDTO | null>(null);
  const [cartOpen, setCartOpen] = useState(false);
  const [biteMateOpen, setBiteMateOpen] = useState(false);
  const [biteMatePrefill, setBiteMatePrefill] = useState('');
  const [authModalOpen, setAuthModalOpen] = useState(false);
  const [toasts, setToasts] = useState<Toast[]>([]);

  const showToast = useCallback((message: string, tone: 'success' | 'info' | 'error' = 'info') => {
    const id = Date.now() + Math.random();
    setToasts((prev) => [...prev.slice(-2), { id, message, tone }]);
    setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id));
    }, 3600);
  }, []);

  const refreshMCPStatus = useCallback(async () => {
    try {
      const s = await apiRequest<MCPStatusDTO>('/api/mcp/status');
      setMcpStatus(s);
    } catch {
      // ignore if backend temporarily unreachable
    }
  }, []);

  const refreshCart = useCallback(async () => {
    try {
      const c = await apiRequest<CartDTO>(`/api/mcp/cart?session_id=${encodeURIComponent(getSessionId())}`);
      setCart(c);
    } catch {
      // ignore
    }
  }, []);

  const refreshUser = useCallback(async () => {
    const token = getStoredToken();
    if (!token) {
      setUser(null);
      setAuthLoading(false);
      return;
    }
    try {
      const me = await apiRequest<User>('/api/auth/me');
      setUser(me);
      if (me.profile?.discovery_location_slug) {
        setDiscoveryLocationSlug(me.profile.discovery_location_slug);
        localStorage.setItem('scc_discovery_loc', me.profile.discovery_location_slug);
      }
    } catch {
      setStoredToken(null);
      setUser(null);
    } finally {
      setAuthLoading(false);
    }
  }, []);

  useEffect(() => {
    (async () => {
      try {
        const [locs, cols] = await Promise.all([
          apiRequest<LocationItem[]>('/api/locations'),
          apiRequest<CollegeItem[]>('/api/colleges'),
        ]);
        setLocations(locs);
        setColleges(cols);
      } catch {
        // ignore initial fetch failure
      }
      await Promise.all([refreshUser(), refreshMCPStatus(), refreshCart()]);
    })();
  }, [refreshUser, refreshMCPStatus, refreshCart]);

  const login = async (email: string, password: string) => {
    const res = await apiRequest<{ access_token: string; user: User }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    setStoredToken(res.access_token);
    setUser(res.user);
    setAuthModalOpen(false);
    showToast(`Welcome back, ${res.user.profile?.full_name || 'Student'}!`, 'success');
    refreshCart();
  };

  const register = async (payload: {
    email: string;
    password: string;
    full_name: string;
    course?: string;
    year?: string;
    dietary_preference?: string;
  }) => {
    const res = await apiRequest<{ access_token: string; user: User }>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    setStoredToken(res.access_token);
    setUser(res.user);
    setAuthModalOpen(false);
    showToast('Account created! Welcome to Swiggy Campus Connect.', 'success');
    refreshCart();
  };

  const logout = () => {
    setStoredToken(null);
    setUser(null);
    showToast('Signed out successfully.', 'info');
    refreshCart();
  };

  const switchLocation = async (slug: string) => {
    setDiscoveryLocationSlug(slug);
    localStorage.setItem('scc_discovery_loc', slug);
    try {
      const res = await apiRequest('/api/locations/switch', {
        method: 'POST',
        body: JSON.stringify({ location_slug: slug }),
      });
      showToast(`Food discovery set to ${res.location.city}. Campus stays ${campusName}.`, 'info');
    } catch {
      showToast('Switched food discovery location.', 'info');
    }
  };

  const addToCart = async (item: {
    restaurant_id: number;
    restaurant_name: string;
    item_id: string;
    item_name: string;
    price: number;
    quantity?: number;
    is_veg: boolean;
  }) => {
    const updated = await apiRequest<CartDTO>(`/api/mcp/cart/items?session_id=${encodeURIComponent(getSessionId())}`, {
      method: 'POST',
      body: JSON.stringify({ ...item, quantity: item.quantity || 1 }),
    });
    setCart(updated);
    showToast(`Added ${item.item_name} to ${updated.is_live ? 'Swiggy' : 'Demo'} cart`, 'success');
  };

  const clearCart = async () => {
    const updated = await apiRequest<CartDTO>(`/api/mcp/cart?session_id=${encodeURIComponent(getSessionId())}`, {
      method: 'DELETE',
    });
    setCart(updated);
  };

  const openBiteMate = (prefill = '') => {
    setBiteMatePrefill(prefill);
    setBiteMateOpen(true);
  };

  const closeBiteMate = () => {
    setBiteMateOpen(false);
    setBiteMatePrefill('');
  };

  const currentLoc = locations.find((l) => l.slug === discoveryLocationSlug);
  const discoveryLocationCity = currentLoc?.city || (discoveryLocationSlug === 'indore' ? 'Indore' : 'Udaipur');
  const defaultCollege = colleges.find((c) => c.is_default) || colleges[0];
  const campusName = user?.profile?.college_name || defaultCollege?.short_name || 'NMIMS MPSTME, Indore';
  const campusCity = user?.profile?.college_city || defaultCollege?.city || 'Indore';

  return (
    <AppContext.Provider
      value={{
        user,
        authLoading,
        locations,
        colleges,
        discoveryLocationSlug,
        discoveryLocationCity,
        campusName,
        campusCity,
        mcpStatus,
        cart,
        cartOpen,
        setCartOpen,
        biteMateOpen,
        biteMatePrefill,
        openBiteMate,
        closeBiteMate,
        authModalOpen,
        setAuthModalOpen,
        login,
        register,
        logout,
        refreshUser,
        switchLocation,
        refreshMCPStatus,
        refreshCart,
        addToCart,
        clearCart,
        showToast,
      }}
    >
      {children}
      {/* Toast stack */}
      <div className="fixed top-20 right-4 z-[90] flex flex-col gap-2 pointer-events-none max-w-sm">
        {toasts.map((t) => (
          <div
            key={t.id}
            className={`pointer-events-auto rounded-2xl px-4 py-3 text-sm font-medium shadow-floating border transition-all ${
              t.tone === 'success'
                ? 'bg-emerald-950 text-white border-emerald-800'
                : t.tone === 'error'
                ? 'bg-red-950 text-white border-red-800'
                : 'bg-charcoal text-white border-neutral-800'
            }`}
          >
            {t.message}
          </div>
        ))}
      </div>
    </AppContext.Provider>
  );
};

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}
