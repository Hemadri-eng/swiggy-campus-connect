import React, { useState } from 'react';
import { X, ShoppingBag, Trash2, AlertTriangle, CheckCircle2, Tag } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest, getSessionId } from '../services/api';

export const CartDrawer: React.FC = () => {
  const { cart, cartOpen, setCartOpen, clearCart, refreshCart, mcpStatus, showToast } = useApp();
  const [explicitConfirm, setExplicitConfirm] = useState(false);
  const [busy, setBusy] = useState(false);
  const [confirmationMsg, setConfirmationMsg] = useState('');

  if (!cartOpen) return null;

  const applyCoupon = async (code: string) => {
    setBusy(true);
    try {
      await apiRequest(`/api/mcp/cart/apply-demo-coupon?code=${encodeURIComponent(code)}&session_id=${encodeURIComponent(getSessionId())}`, {
        method: 'POST',
      });
      await refreshCart();
      showToast(`Applied demo coupon ${code}`, 'success');
    } catch (e: any) {
      showToast(e.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  const handleConfirm = async () => {
    if (!explicitConfirm) {
      showToast('Please tick the explicit confirmation checkbox first.', 'error');
      return;
    }
    setBusy(true);
    setConfirmationMsg('');
    try {
      const res = await apiRequest(`/api/mcp/cart/confirm-order?session_id=${encodeURIComponent(getSessionId())}`, {
        method: 'POST',
        body: JSON.stringify({
          explicit_confirmation: true,
          payment_method: 'COD',
        }),
      });
      setConfirmationMsg(res.message || 'Order summary processed.');
      setExplicitConfirm(false);
      showToast(res.is_live ? 'Submitted to Swiggy MCP!' : 'Demo preview saved (no real order placed).', 'info');
    } catch (e: any) {
      showToast(e.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-[85] flex justify-end bg-black/40 backdrop-blur-sm">
      <div className="flex h-full w-full max-w-md flex-col bg-white shadow-floating">
        <div className="flex items-center justify-between border-b border-black/5 px-5 py-4">
          <div className="flex items-center gap-2.5">
            <div className="rounded-xl bg-brand-50 p-2 text-brand-600">
              <ShoppingBag className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-extrabold text-charcoal">Order Cart</h2>
              <p className="text-[11px] font-semibold text-muted">
                {mcpStatus?.is_live ? 'LIVE SWIGGY MCP MODE' : 'DEMO MODE · Simulated Cart'}
              </p>
            </div>
          </div>
          <button
            onClick={() => setCartOpen(false)}
            className="rounded-full p-2 text-muted hover:bg-cream"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Source mode warning */}
        <div className={`mx-4 mt-4 flex items-start gap-2.5 rounded-2xl p-3 text-xs ${
          mcpStatus?.is_live
            ? 'bg-emerald-50 text-emerald-900 border border-emerald-200'
            : 'bg-amber-50 text-amber-900 border border-amber-200'
        }`}>
          {mcpStatus?.is_live ? (
            <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5 text-emerald-600" />
          ) : (
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-amber-600" />
          )}
          <p>
            {mcpStatus?.is_live
              ? 'Connected via Swiggy Food MCP OAuth 2.1. Explicit confirmation is required before submitting.'
              : 'DEMO MODE: This cart uses simulated sample pricing. No real Swiggy order or payment is executed.'}
          </p>
        </div>

        <div className="flex-1 overflow-y-auto px-5 py-4 space-y-4">
          {!cart || cart.items.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-16 text-center">
              <div className="rounded-3xl bg-cream p-5 text-muted">
                <ShoppingBag className="w-8 h-8" />
              </div>
              <p className="mt-4 font-bold text-charcoal">Your cart is empty</p>
              <p className="mt-1 text-xs text-muted max-w-xs">
                Browse Udaipur eateries and add dishes from any restaurant menu to preview pricing & charges.
              </p>
            </div>
          ) : (
            <>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs font-semibold text-muted">Ordering from</p>
                  <p className="font-bold text-charcoal">{cart.restaurant_name}</p>
                </div>
                <button
                  onClick={() => clearCart()}
                  className="inline-flex items-center gap-1 rounded-xl px-2.5 py-1.5 text-xs font-semibold text-red-600 hover:bg-red-50"
                >
                  <Trash2 className="w-3.5 h-3.5" /> Clear
                </button>
              </div>

              <div className="divide-y divide-black/5 rounded-2xl border border-black/5 bg-ivory/70">
                {cart.items.map((item) => (
                  <div key={item.item_id} className="flex items-center justify-between px-4 py-3 text-sm">
                    <div className="flex items-center gap-2.5">
                      <span
                        className={`h-2.5 w-2.5 rounded-full ${
                          item.is_veg ? 'bg-emerald-600' : 'bg-red-600'
                        }`}
                      />
                      <div>
                        <p className="font-semibold text-charcoal">{item.item_name}</p>
                        <p className="text-[11px] text-muted">Qty: {item.quantity}</p>
                      </div>
                    </div>
                    <span className="font-bold text-charcoal">₹{Math.round(item.price * item.quantity)}</span>
                  </div>
                ))}
              </div>

              {cart.available_demo_coupons?.length > 0 && (
                <div className="rounded-2xl border border-dashed border-brand-300 bg-brand-50/50 p-3">
                  <p className="flex items-center gap-1.5 text-xs font-bold text-brand-700">
                    <Tag className="w-3.5 h-3.5" /> Proposed Demo Coupon
                  </p>
                  {cart.available_demo_coupons.map((cp) => (
                    <div key={cp.code} className="mt-2 flex items-center justify-between gap-2 text-xs">
                      <span className="text-charcoal/80">{cp.label}</span>
                      <button
                        disabled={!cp.eligible || busy || cart.coupon_applied === cp.code}
                        onClick={() => applyCoupon(cp.code)}
                        className="rounded-lg bg-brand-500 px-2.5 py-1 font-bold text-white disabled:opacity-40"
                      >
                        {cart.coupon_applied === cp.code ? 'Applied' : 'Apply'}
                      </button>
                    </div>
                  ))}
                </div>
              )}

              {/* Separate item price vs charges breakdown */}
              <div className="space-y-2 rounded-2xl border border-black/5 bg-white p-4 text-xs">
                <div className="flex justify-between">
                  <span className="text-muted">Item Subtotal</span>
                  <span className="font-semibold text-charcoal">₹{cart.subtotal.toFixed(2)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted">Est. GST & Packaging (5%)</span>
                  <span className="font-semibold text-charcoal">₹{cart.taxes_and_packaging_estimate.toFixed(2)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted">Est. Delivery Fee</span>
                  <span className="font-semibold text-charcoal">₹{cart.delivery_fee_estimate.toFixed(2)}</span>
                </div>
                {cart.discount > 0 && (
                  <div className="flex justify-between text-emerald-700 font-semibold">
                    <span>Demo Coupon Savings</span>
                    <span>-₹{cart.discount.toFixed(2)}</span>
                  </div>
                )}
                <div className="border-t border-black/10 pt-2 flex justify-between text-sm font-extrabold text-charcoal">
                  <span>Estimated Total</span>
                  <span>₹{cart.total_estimate.toFixed(2)}</span>
                </div>
              </div>

              {confirmationMsg && (
                <div className="rounded-2xl bg-emerald-50 border border-emerald-200 p-3 text-xs text-emerald-900">
                  {confirmationMsg}
                </div>
              )}
            </>
          )}
        </div>

        {cart && cart.items.length > 0 && (
          <div className="border-t border-black/5 p-5 space-y-3 bg-ivory">
            <label className="flex items-start gap-2.5 text-xs text-charcoal cursor-pointer">
              <input
                type="checkbox"
                checked={explicitConfirm}
                onChange={(e) => setExplicitConfirm(e.target.checked)}
                className="mt-0.5 h-4 w-4 accent-brand-500"
              />
              <span>
                I have reviewed the final order summary and explicitly confirm{' '}
                {mcpStatus?.is_live ? 'placing this order via Swiggy Food MCP.' : 'saving this DEMO preview (no real order).'}
              </span>
            </label>
            <button
              onClick={handleConfirm}
              disabled={!explicitConfirm || busy}
              className="w-full rounded-2xl bg-brand-500 py-3 text-sm font-bold text-white shadow-sm transition hover:bg-brand-600 disabled:opacity-45"
            >
              {busy
                ? 'Processing...'
                : mcpStatus?.is_live
                ? 'Confirm & Place Swiggy Order'
                : 'Confirm Demo Order Preview'}
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
