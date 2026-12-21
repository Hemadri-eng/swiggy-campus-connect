import React, { useEffect, useState } from 'react';
import { Shield, Plus, Trash2, CheckCircle2, Upload, Flag, Users, Store, Percent, Activity } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';
import { DealDTO, RestaurantDTO } from '../types';

export const AdminPage: React.FC = () => {
  const { user, locations, setAuthModalOpen, showToast } = useApp();
  const [tab, setTab] = useState<'restaurants' | 'deals' | 'reports' | 'users' | 'mcp'>('restaurants');
  const [overview, setOverview] = useState<any | null>(null);
  const [restaurants, setRestaurants] = useState<RestaurantDTO[]>([]);
  const [deals, setDeals] = useState<DealDTO[]>([]);
  const [reports, setReports] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]);
  const [mcpLogs, setMcpLogs] = useState<any[]>([]);

  // Quick Add Restaurant
  const [newName, setNewName] = useState('');
  const [newCategory, setNewCategory] = useState('Cafe');
  const [newArea, setNewArea] = useState('');
  const [newAddress, setNewAddress] = useState('');
  const [newPrice, setNewPrice] = useState(500);

  // Quick Add Deal
  const [dealRestId, setDealRestId] = useState('');
  const [dealTitle, setDealTitle] = useState('');
  const [dealPrice, setDealPrice] = useState(129);

  // Quick Add Menu Item
  const [selectedRestForMenu, setSelectedRestForMenu] = useState<number | null>(null);
  const [menuItemName, setMenuItemName] = useState('');
  const [menuItemPrice, setMenuItemPrice] = useState(119);

  const loadAll = async () => {
    if (user?.role !== 'admin') return;
    try {
      const [ov, rs, ds, reps, us, logs] = await Promise.all([
        apiRequest('/api/admin/overview'),
        apiRequest<RestaurantDTO[]>('/api/admin/restaurants'),
        apiRequest<DealDTO[]>('/api/admin/deals'),
        apiRequest<any[]>('/api/admin/reports'),
        apiRequest<any[]>('/api/admin/users'),
        apiRequest<any[]>('/api/admin/mcp-logs'),
      ]);
      setOverview(ov);
      setRestaurants(rs);
      setDeals(ds);
      setReports(reps);
      setUsers(us);
      setMcpLogs(logs);
      if (rs.length > 0 && !dealRestId) setDealRestId(String(rs[0].id));
    } catch (e: any) {
      showToast(e.message, 'error');
    }
  };

  useEffect(() => {
    loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  if (!user || user.role !== 'admin') {
    return (
      <div className="mx-auto max-w-xl px-4 py-20 text-center space-y-4">
        <Shield className="w-10 h-10 text-brand-500 mx-auto" />
        <h1 className="text-2xl font-extrabold text-charcoal">Protected Administrator Panel</h1>
        <p className="text-sm text-muted">
          Admin metrics, verification tools, and moderation controls are strictly separated from the student experience.
        </p>
        <button
          onClick={() => setAuthModalOpen(true)}
          className="rounded-2xl bg-charcoal px-6 py-3 text-sm font-bold text-white hover:bg-brand-600"
        >
          Sign in as Admin
        </button>
      </div>
    );
  }

  const handleAddRestaurant = async (e: React.FormEvent) => {
    e.preventDefault();
    const locId = locations[0]?.id || 1;
    await apiRequest('/api/admin/restaurants', {
      method: 'POST',
      body: JSON.stringify({
        name: newName,
        location_id: locId,
        category: newCategory,
        cuisines: [newCategory],
        address: newAddress,
        area: newArea,
        price_for_two: Number(newPrice),
        is_verified: true,
        source: 'Admin Verified Entry',
      }),
    });
    setNewName('');
    setNewArea('');
    setNewAddress('');
    showToast('Restaurant added!', 'success');
    loadAll();
  };

  const toggleVerify = async (r: RestaurantDTO) => {
    await apiRequest(`/api/admin/restaurants/${r.id}`, {
      method: 'PUT',
      body: JSON.stringify({ is_verified: !r.is_verified }),
    });
    showToast(`${r.name} verification updated.`, 'info');
    loadAll();
  };

  const deleteRestaurant = async (id: number) => {
    await apiRequest(`/api/admin/restaurants/${id}`, { method: 'DELETE' });
    showToast('Restaurant removed.', 'info');
    loadAll();
  };

  const handleImageUpload = async (restId: number, file: File | null) => {
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    await apiRequest(`/api/admin/restaurants/${restId}/upload-image`, {
      method: 'POST',
      body: fd,
    });
    showToast('Authorised venue photo uploaded!', 'success');
    loadAll();
  };

  const handleAddMenuItem = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedRestForMenu) return;
    await apiRequest(`/api/admin/restaurants/${selectedRestForMenu}/menu-items`, {
      method: 'POST',
      body: JSON.stringify({
        name: menuItemName,
        price: Number(menuItemPrice),
        is_veg: true,
        data_source: 'admin_verified',
      }),
    });
    setMenuItemName('');
    showToast('Menu item added!', 'success');
    loadAll();
  };

  const handleAddDeal = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest('/api/admin/deals', {
      method: 'POST',
      body: JSON.stringify({
        restaurant_id: Number(dealRestId),
        title: dealTitle,
        deal_type: dealPrice <= 99 ? 'under_99' : dealPrice <= 149 ? 'under_149' : 'under_199',
        deal_price: Number(dealPrice),
        is_veg: true,
        is_proposed_partner_offer: true,
      }),
    });
    setDealTitle('');
    showToast('Student deal added!', 'success');
    loadAll();
  };

  const resolveReport = async (id: number, hideContent: boolean) => {
    await apiRequest(`/api/admin/reports/${id}/resolve`, {
      method: 'POST',
      body: JSON.stringify({ status: hideContent ? 'action_taken' : 'dismissed', hide_content: hideContent }),
    });
    showToast('Report resolved.', 'success');
    loadAll();
  };

  return (
    <div className="mx-auto max-w-7xl px-4 md:px-6 py-6 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-brand-600">
            <Shield className="w-3.5 h-3.5" /> Protected Administrator Workspace
          </span>
          <h1 className="mt-1 text-3xl font-extrabold text-charcoal">Operations & Verification Console</h1>
        </div>
      </div>

      {/* Overview Stats (STRICTLY INSIDE /admin!) */}
      {overview && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {[
            { label: 'Restaurants', val: `${overview.restaurants_verified}/${overview.restaurants_total} verified`, icon: Store },
            { label: 'Active Student Deals', val: overview.deals_active, icon: Percent },
            { label: 'Registered Users', val: overview.users_total, icon: Users },
            { label: 'Open Reports', val: overview.open_reports, icon: Flag },
          ].map((stat) => (
            <div key={stat.label} className="rounded-2xl bg-white border border-black/[0.06] p-4 shadow-card">
              <div className="flex items-center justify-between text-xs text-muted">
                <span>{stat.label}</span>
                <stat.icon className="w-4 h-4 text-brand-500" />
              </div>
              <p className="mt-2 text-2xl font-extrabold text-charcoal">{stat.val}</p>
            </div>
          ))}
        </div>
      )}

      {/* Tabs */}
      <div className="flex gap-2 overflow-x-auto no-scrollbar">
        {[
          { key: 'restaurants', label: 'Restaurants & Menus' },
          { key: 'deals', label: 'Student Deals' },
          { key: 'reports', label: `Moderation (${reports.filter((r) => r.status === 'open').length})` },
          { key: 'users', label: 'Users & Access' },
          { key: 'mcp', label: 'MCP Logs' },
        ].map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key as any)}
            className={`shrink-0 rounded-full px-4 py-2 text-xs font-bold border transition ${
              tab === t.key ? 'bg-charcoal text-white border-charcoal' : 'bg-white text-charcoal border-black/10'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Restaurants & Menus Tab */}
      {tab === 'restaurants' && (
        <div className="space-y-5">
          <form onSubmit={handleAddRestaurant} className="rounded-3xl bg-white border border-black/[0.06] p-5 shadow-card grid grid-cols-1 sm:grid-cols-5 gap-3">
            <input required value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="Restaurant Name" className="rounded-xl border border-black/10 px-3 py-2 text-xs outline-none" />
            <input required value={newArea} onChange={(e) => setNewArea(e.target.value)} placeholder="Area (e.g. Fatehpura)" className="rounded-xl border border-black/10 px-3 py-2 text-xs outline-none" />
            <input required value={newAddress} onChange={(e) => setNewAddress(e.target.value)} placeholder="Full Address" className="rounded-xl border border-black/10 px-3 py-2 text-xs outline-none" />
            <div className="flex gap-2">
              <select value={newCategory} onChange={(e) => setNewCategory(e.target.value)} className="w-1/2 rounded-xl border border-black/10 px-2 py-2 text-xs">
                <option>Cafe</option>
                <option>Bakery</option>
                <option>Budget Eatery</option>
                <option>Vegetarian Restaurant</option>
                <option>Dessert Outlet</option>
                <option>Hotel Dining</option>
              </select>
              <input type="number" value={newPrice} onChange={(e) => setNewPrice(Number(e.target.value))} placeholder="₹ for 2" className="w-1/2 rounded-xl border border-black/10 px-2 py-2 text-xs" />
            </div>
            <button type="submit" className="inline-flex items-center justify-center gap-1 rounded-xl bg-brand-500 px-3 py-2 text-xs font-bold text-white hover:bg-brand-600">
              <Plus className="w-3.5 h-3.5" /> Add Venue
            </button>
          </form>

          {selectedRestForMenu && (
            <form onSubmit={handleAddMenuItem} className="rounded-2xl bg-brand-50 border border-brand-200 p-4 flex flex-wrap items-center gap-3">
              <span className="text-xs font-bold text-brand-800">Adding verified menu item for ID #{selectedRestForMenu}:</span>
              <input required value={menuItemName} onChange={(e) => setMenuItemName(e.target.value)} placeholder="Dish Name" className="rounded-xl border border-black/10 bg-white px-3 py-1.5 text-xs" />
              <input type="number" value={menuItemPrice} onChange={(e) => setMenuItemPrice(Number(e.target.value))} className="w-24 rounded-xl border border-black/10 bg-white px-3 py-1.5 text-xs" />
              <button type="submit" className="rounded-xl bg-brand-500 px-3 py-1.5 text-xs font-bold text-white">Save Dish</button>
              <button type="button" onClick={() => setSelectedRestForMenu(null)} className="text-xs text-muted">Cancel</button>
            </form>
          )}

          <div className="rounded-3xl bg-white border border-black/[0.06] overflow-x-auto shadow-card">
            <table className="w-full text-left text-xs">
              <thead className="bg-ivory border-b border-black/5 text-muted uppercase text-[10px]">
                <tr>
                  <th className="px-4 py-3">Venue</th>
                  <th className="px-4 py-3">Area / City</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Photo Upload</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-black/5">
                {restaurants.map((r) => (
                  <tr key={r.id}>
                    <td className="px-4 py-3">
                      <p className="font-bold text-charcoal">{r.name}</p>
                      <p className="text-[11px] text-muted">{r.category} · {r.price_for_two ? `~₹${r.price_for_two} for 2` : 'N/A'}</p>
                    </td>
                    <td className="px-4 py-3 text-muted">{r.area}, {r.city}</td>
                    <td className="px-4 py-3">
                      <button
                        onClick={() => toggleVerify(r)}
                        className={`inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-[10px] font-bold ${
                          r.is_verified ? 'bg-emerald-50 text-emerald-700' : 'bg-amber-50 text-amber-800'
                        }`}
                      >
                        <CheckCircle2 className="w-3 h-3" /> {r.is_verified ? 'Verified' : 'Unverified'}
                      </button>
                    </td>
                    <td className="px-4 py-3">
                      <label className="inline-flex cursor-pointer items-center gap-1 rounded-lg border border-black/10 px-2.5 py-1 text-[11px] font-semibold hover:bg-cream">
                        <Upload className="w-3 h-3 text-brand-500" /> Upload
                        <input
                          type="file"
                          accept=".jpg,.jpeg,.png,.webp"
                          className="hidden"
                          onChange={(e) => handleImageUpload(r.id, e.target.files?.[0] || null)}
                        />
                      </label>
                    </td>
                    <td className="px-4 py-3 text-right space-x-2">
                      <button onClick={() => setSelectedRestForMenu(r.id)} className="text-brand-600 font-bold hover:underline">
                        + Menu Item
                      </button>
                      <button onClick={() => deleteRestaurant(r.id)} className="text-red-600 hover:bg-red-50 rounded-lg p-1" title="Delete">
                        <Trash2 className="w-3.5 h-3.5 inline" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Deals Tab */}
      {tab === 'deals' && (
        <div className="space-y-4">
          <form onSubmit={handleAddDeal} className="rounded-3xl bg-white border border-black/[0.06] p-5 shadow-card flex flex-wrap gap-3">
            <select value={dealRestId} onChange={(e) => setDealRestId(e.target.value)} className="rounded-xl border border-black/10 px-3 py-2 text-xs">
              {restaurants.map((r) => (
                <option key={r.id} value={r.id}>{r.name}</option>
              ))}
            </select>
            <input required value={dealTitle} onChange={(e) => setDealTitle(e.target.value)} placeholder="Deal Title" className="flex-1 min-w-[200px] rounded-xl border border-black/10 px-3 py-2 text-xs" />
            <input type="number" value={dealPrice} onChange={(e) => setDealPrice(Number(e.target.value))} className="w-24 rounded-xl border border-black/10 px-3 py-2 text-xs" placeholder="₹" />
            <button type="submit" className="rounded-xl bg-brand-500 px-4 py-2 text-xs font-bold text-white">Add Proposed Deal</button>
          </form>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {deals.map((d) => (
              <div key={d.id} className="rounded-2xl bg-white border border-black/5 p-4 flex items-center justify-between gap-3">
                <div>
                  <p className="font-bold text-sm text-charcoal">{d.title}</p>
                  <p className="text-xs text-muted">{d.restaurant?.name} · ₹{Math.round(d.deal_price)}</p>
                </div>
                <button
                  onClick={async () => {
                    await apiRequest(`/api/admin/deals/${d.id}`, { method: 'DELETE' });
                    loadAll();
                  }}
                  className="text-red-600 p-2 rounded-lg hover:bg-red-50"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Moderation Reports Tab */}
      {tab === 'reports' && (
        <div className="space-y-3">
          {reports.length === 0 ? (
            <div className="rounded-3xl bg-white p-10 text-center text-xs text-muted border border-black/5">No reports in moderation queue.</div>
          ) : (
            reports.map((rep) => (
              <div key={rep.id} className="rounded-2xl bg-white border border-black/5 p-4 flex flex-wrap items-center justify-between gap-3">
                <div>
                  <span className="rounded-full bg-cream px-2 py-0.5 text-[10px] font-bold uppercase">{rep.status}</span>
                  <p className="mt-1 text-sm font-bold text-charcoal">{rep.reason}</p>
                  {rep.post_excerpt && <p className="text-xs text-muted mt-0.5">"{rep.post_excerpt}"</p>}
                </div>
                {rep.status === 'open' && (
                  <div className="flex gap-2">
                    <button onClick={() => resolveReport(rep.id, true)} className="rounded-xl bg-red-600 px-3 py-1.5 text-xs font-bold text-white">Hide Post</button>
                    <button onClick={() => resolveReport(rep.id, false)} className="rounded-xl border border-black/10 px-3 py-1.5 text-xs font-bold">Dismiss</button>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      )}

      {/* Users Tab */}
      {tab === 'users' && (
        <div className="rounded-3xl bg-white border border-black/5 overflow-x-auto shadow-card">
          <table className="w-full text-left text-xs">
            <thead className="bg-ivory text-muted uppercase text-[10px] border-b border-black/5">
              <tr>
                <th className="px-4 py-3">Name</th>
                <th className="px-4 py-3">Email</th>
                <th className="px-4 py-3">Role</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-black/5">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="px-4 py-3 font-bold text-charcoal">{u.profile?.full_name || 'User'}</td>
                  <td className="px-4 py-3 text-muted">{u.email}</td>
                  <td className="px-4 py-3 uppercase font-semibold">{u.role}</td>
                  <td className="px-4 py-3">{u.is_active ? 'Active' : 'Disabled'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* MCP Logs Tab */}
      {tab === 'mcp' && (
        <div className="rounded-3xl bg-white border border-black/5 p-5 shadow-card space-y-2">
          <h3 className="flex items-center gap-2 text-sm font-bold text-charcoal mb-2">
            <Activity className="w-4 h-4 text-brand-500" /> Swiggy MCP Connection Logs
          </h3>
          {mcpLogs.length === 0 ? (
            <p className="text-xs text-muted">No MCP probe or mode-switch events logged yet.</p>
          ) : (
            mcpLogs.map((lg) => (
              <div key={lg.id} className="rounded-xl bg-ivory px-3 py-2 text-xs flex justify-between gap-3">
                <span><strong>[{lg.mode.toUpperCase()}]</strong> {lg.event} — <span className="text-muted">{lg.detail}</span></span>
                <span className="shrink-0 font-bold text-emerald-700">{lg.status}</span>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
};
