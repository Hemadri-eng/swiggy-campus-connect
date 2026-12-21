import React, { useEffect, useState } from 'react';
import { Plug, ShieldCheck, RefreshCw, ExternalLink, Lock, AlertTriangle, CheckCircle2 } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';

export const MCPIntegrationPage: React.FC = () => {
  const { mcpStatus, refreshMCPStatus, showToast } = useApp();
  const [toolsData, setToolsData] = useState<any | null>(null);
  const [metadata, setMetadata] = useState<any | null>(null);
  const [probeResult, setProbeResult] = useState<any | null>(null);
  const [busy, setBusy] = useState(false);

  const loadAll = async () => {
    try {
      const [t] = await Promise.all([apiRequest('/api/mcp/tools'), refreshMCPStatus()]);
      setToolsData(t);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    loadAll();
    const params = new URLSearchParams(window.location.search);
    const oauthState = params.get('oauth');
    if (oauthState === 'connected') {
      showToast('Swiggy Food MCP connected via OAuth 2.1 PKCE!', 'success');
      window.history.replaceState({}, '', window.location.pathname);
    } else if (oauthState === 'error') {
      showToast(params.get('detail') || 'Swiggy OAuth connection failed.', 'error');
      window.history.replaceState({}, '', window.location.pathname);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const probeServer = async () => {
    setBusy(true);
    try {
      const res = await apiRequest('/api/mcp/probe', { method: 'POST' });
      setProbeResult(res.probe);
      await refreshMCPStatus();
      showToast(res.probe?.reachable ? 'Live Swiggy MCP endpoint reached!' : 'Endpoint unreachable', res.probe?.reachable ? 'success' : 'error');
    } catch (e: any) {
      showToast(e.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  const fetchMetadata = async () => {
    setBusy(true);
    try {
      const meta = await apiRequest('/api/mcp/metadata?force=true');
      setMetadata(meta);
      showToast('Fetched live RFC 8414 & RFC 9728 OAuth metadata!', 'success');
    } catch (e: any) {
      showToast(e.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  const switchMode = async (mode: 'demo' | 'live') => {
    setBusy(true);
    try {
      await apiRequest('/api/mcp/mode', { method: 'POST', body: JSON.stringify({ mode }) });
      await loadAll();
      showToast(`Requested mode switched to ${mode.toUpperCase()}.`, 'info');
    } catch (e: any) {
      showToast(e.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  const startOAuth = async () => {
    setBusy(true);
    try {
      const res = await apiRequest<{ authorization_url: string }>('/api/mcp/auth/start', { method: 'POST' });
      if (res.authorization_url) {
        window.open(res.authorization_url, '_blank', 'noopener,noreferrer');
        showToast('Swiggy OAuth 2.1 PKCE consent opened in a new tab.', 'info');
      }
    } catch (e: any) {
      showToast(e.message, 'error');
    } finally {
      setBusy(false);
    }
  };

  const disconnectOAuth = async () => {
    await apiRequest('/api/mcp/auth/logout', { method: 'POST' });
    await loadAll();
    showToast('Disconnected and returned to DEMO MODE.', 'info');
  };

  return (
    <div className="mx-auto max-w-5xl px-4 md:px-6 py-6 space-y-6">
      <div>
        <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-brand-600">
          <Plug className="w-3.5 h-3.5" /> Official Swiggy Builders Club Architecture
        </span>
        <h1 className="mt-1 text-3xl font-extrabold text-charcoal">Swiggy Food MCP Integration</h1>
        <p className="mt-1 text-sm text-muted">
          Backend-only OAuth 2.1 + PKCE (S256), RFC 7591 Dynamic Client Registration, and Streamable HTTP JSON-RPC 2.0 client connecting to{' '}
          <code className="rounded bg-cream px-1.5 py-0.5 text-xs">https://mcp.swiggy.com/food</code>.
        </p>
      </div>

      {/* Status Card */}
      <div className="rounded-3xl bg-white border border-black/[0.06] p-6 shadow-card space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className={`rounded-2xl p-3 ${mcpStatus?.is_live ? 'bg-emerald-50 text-emerald-600' : 'bg-amber-50 text-amber-600'}`}>
              {mcpStatus?.is_live ? <CheckCircle2 className="w-6 h-6" /> : <AlertTriangle className="w-6 h-6" />}
            </div>
            <div>
              <p className="text-lg font-extrabold text-charcoal">{mcpStatus?.mode_label || 'DEMO MODE'}</p>
              <p className="text-xs text-muted">{mcpStatus?.note}</p>
            </div>
          </div>

          <div className="flex gap-2">
            <button
              onClick={() => switchMode('demo')}
              disabled={busy}
              className={`rounded-xl px-3.5 py-2 text-xs font-bold border transition ${
                mcpStatus?.requested_mode === 'demo' ? 'bg-charcoal text-white border-charcoal' : 'bg-white text-charcoal border-black/10'
              }`}
            >
              Demo Mode
            </button>
            <button
              onClick={() => switchMode('live')}
              disabled={busy}
              className={`rounded-xl px-3.5 py-2 text-xs font-bold border transition ${
                mcpStatus?.requested_mode === 'live' ? 'bg-emerald-600 text-white border-emerald-600' : 'bg-white text-charcoal border-black/10'
              }`}
            >
              Live Mode
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs pt-2">
          <div className="rounded-2xl bg-ivory p-3">
            <p className="text-muted">OAuth Session</p>
            <p className="mt-1 font-bold text-charcoal">{mcpStatus?.oauth?.authenticated ? 'Authenticated' : 'Not Connected'}</p>
          </div>
          <div className="rounded-2xl bg-ivory p-3">
            <p className="text-muted">Token Exposure</p>
            <p className="mt-1 font-bold text-emerald-700 inline-flex items-center gap-1">
              <Lock className="w-3.5 h-3.5" /> Backend-only (secure)
            </p>
          </div>
          <div className="rounded-2xl bg-ivory p-3">
            <p className="text-muted">Dynamic Tools Cached</p>
            <p className="mt-1 font-bold text-charcoal">{mcpStatus?.discovered_tools_count || 0}</p>
          </div>
        </div>

        <div className="flex flex-wrap gap-2 pt-2">
          <button onClick={probeServer} disabled={busy} className="inline-flex items-center gap-1.5 rounded-xl bg-charcoal px-4 py-2 text-xs font-bold text-white hover:bg-brand-600">
            <RefreshCw className={`w-3.5 h-3.5 ${busy ? 'animate-spin' : ''}`} /> Probe Live Endpoint
          </button>
          <button onClick={fetchMetadata} disabled={busy} className="inline-flex items-center gap-1.5 rounded-xl border border-black/10 bg-white px-4 py-2 text-xs font-bold text-charcoal hover:bg-cream">
            <ShieldCheck className="w-3.5 h-3.5 text-brand-500" /> Discover OAuth Metadata
          </button>
          {mcpStatus?.oauth?.authenticated ? (
            <button onClick={disconnectOAuth} className="rounded-xl bg-red-50 border border-red-200 px-4 py-2 text-xs font-bold text-red-700">
              Disconnect Swiggy OAuth
            </button>
          ) : (
            <button onClick={startOAuth} disabled={busy} className="inline-flex items-center gap-1.5 rounded-xl bg-brand-500 px-4 py-2 text-xs font-bold text-white hover:bg-brand-600">
              <ExternalLink className="w-3.5 h-3.5" /> Connect Swiggy Account (OAuth 2.1 PKCE)
            </button>
          )}
        </div>

        {probeResult && (
          <pre className="rounded-2xl bg-charcoal text-emerald-300 p-4 text-[11px] overflow-x-auto">
            {JSON.stringify(probeResult, null, 2)}
          </pre>
        )}

        {metadata && (
          <pre className="rounded-2xl bg-charcoal text-amber-200 p-4 text-[11px] overflow-x-auto max-h-64">
            {JSON.stringify(metadata, null, 2)}
          </pre>
        )}
      </div>

      {/* Tool Discovery Table */}
      <div className="rounded-3xl bg-white border border-black/[0.06] p-6 shadow-card space-y-4">
        <div className="flex items-center justify-between gap-2">
          <div>
            <h2 className="text-lg font-extrabold text-charcoal">
              {toolsData?.is_live ? 'Dynamically Discovered MCP Tools (LIVE)' : 'Documented Swiggy Food MCP Tool Reference'}
            </h2>
            {toolsData?.note && <p className="text-xs text-muted mt-0.5">{toolsData.note}</p>}
          </div>
          <span className="rounded-full bg-cream px-3 py-1 text-xs font-bold text-charcoal">
            {toolsData?.count || 0} tools
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {(toolsData?.tools || []).map((t: any) => (
            <div key={t.name} className="rounded-2xl border border-black/5 bg-ivory p-3.5">
              <div className="flex items-center justify-between gap-2">
                <code className="text-xs font-bold text-brand-700">{t.name}</code>
                {t.category && (
                  <span className="rounded-md bg-white px-2 py-0.5 text-[10px] font-semibold text-muted uppercase">
                    {t.category}
                  </span>
                )}
              </div>
              <p className="mt-1 text-xs text-muted">{t.description}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
