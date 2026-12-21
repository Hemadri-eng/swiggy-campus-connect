import React, { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Bot, Send, Sparkles, X, ArrowRight, CalendarPlus } from 'lucide-react';
import { AnimatePresence, motion } from 'framer-motion';
import { useApp } from '../context/AppContext';
import { apiRequest, getSessionId } from '../services/api';

interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  meta?: {
    intent?: string;
    engine?: string;
    source_mode?: string;
    location_used?: string;
    recommended_restaurants?: Array<{
      id: number;
      name: string;
      area: string;
      category: string;
      reason?: string;
      price_for_two?: number;
    }>;
    event_suggestion?: {
      suggested_title: string;
      category: string;
      expected_participants: number;
      total_budget: number;
      per_person_budget: number;
      veg_requirement: string;
    };
    disclaimer?: string;
  };
}

const QUICK_PROMPTS = [
  'Find good vegetarian food under ₹150 in Udaipur.',
  'Suggest cafes for six friends.',
  'Find a restaurant for a birthday party with a budget of ₹2,000.',
  'Find a quiet cafe for studying.',
  'Compare three restaurants based on price and menu.',
];

function renderSimpleMarkdown(text: string) {
  return text.split('\n').map((line, idx) => {
    const trimmed = line.trim();
    if (!trimmed) return <div key={idx} className="h-1.5" />;
    const parts = trimmed.replace(/^- /, '• ').split(/(\*\*[^*]+\*\*|_[^_]+_)/g);
    return (
      <p key={idx} className="leading-relaxed">
        {parts.map((part, i) => {
          if (part.startsWith('**') && part.endsWith('**')) {
            return <strong key={i} className="font-bold text-charcoal">{part.slice(2, -2)}</strong>;
          }
          if (part.startsWith('_') && part.endsWith('_')) {
            return <em key={i} className="italic text-muted text-[11px]">{part.slice(1, -1)}</em>;
          }
          return <span key={i}>{part}</span>;
        })}
      </p>
    );
  });
}

export const BiteMateDrawer: React.FC = () => {
  const navigate = useNavigate();
  const {
    biteMateOpen,
    biteMatePrefill,
    openBiteMate,
    closeBiteMate,
    discoveryLocationSlug,
    discoveryLocationCity,
  } = useApp();
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'welcome',
      role: 'assistant',
      content: `Hi! I'm **BiteMate**, your AI food & hangout assistant.\n\nCurrently searching **${discoveryLocationCity}** listings. Ask me for budget meals, study cafés, group comparisons, or birthday dinner plans — I only use real database records and flag demo prices honestly.`,
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState<number | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, loading]);

  const sendMessage = async (textToSend?: string) => {
    const query = (textToSend ?? input).trim();
    if (!query || loading) return;
    setInput('');
    setMessages((prev) => [...prev, { id: 'u_' + Date.now(), role: 'user', content: query }]);
    setLoading(true);
    try {
      const res = await apiRequest<any>('/api/assistant/chat', {
        method: 'POST',
        body: JSON.stringify({
          message: query,
          conversation_id: conversationId,
          session_token: getSessionId(),
          location_slug: discoveryLocationSlug,
        }),
      });
      if (res.conversation_id) setConversationId(res.conversation_id);
      setMessages((prev) => [
        ...prev,
        {
          id: 'a_' + Date.now(),
          role: 'assistant',
          content: res.reply,
          meta: {
            intent: res.intent,
            engine: res.engine,
            source_mode: res.source_mode,
            location_used: res.location_used,
            recommended_restaurants: res.recommended_restaurants,
            event_suggestion: res.event_suggestion,
            disclaimer: res.disclaimer,
          },
        },
      ]);
    } catch (err: any) {
      setMessages((prev) => [
        ...prev,
        {
          id: 'e_' + Date.now(),
          role: 'assistant',
          content: `Oops, I couldn't reach the BiteMate backend right now (${err?.message || 'network error'}).`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (biteMateOpen && biteMatePrefill) {
      sendMessage(biteMatePrefill);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [biteMateOpen, biteMatePrefill]);

  return (
    <>
      {/* Floating BiteMate trigger button */}
      {!biteMateOpen && (
        <button
          type="button"
          onClick={() => openBiteMate()}
          aria-label="Open BiteMate AI Assistant"
          className="fixed bottom-24 right-4 md:bottom-6 md:right-6 z-40 flex items-center gap-2 rounded-full bg-charcoal px-4 py-3.5 text-sm font-bold text-white shadow-floating transition hover:scale-105 hover:bg-brand-600"
        >
          <span className="flex h-7 w-7 items-center justify-center rounded-full bg-brand-500 text-white">
            <Sparkles className="w-4 h-4" />
          </span>
          <span>BiteMate</span>
        </button>
      )}

      <AnimatePresence>
        {biteMateOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-[75] flex items-end justify-end md:items-center md:p-6 bg-black/35 backdrop-blur-[2px]"
            onClick={(e) => {
              if (e.target === e.currentTarget) closeBiteMate();
            }}
          >
            <motion.div
              initial={{ y: 40, opacity: 0, scale: 0.98 }}
              animate={{ y: 0, opacity: 1, scale: 1 }}
              exit={{ y: 40, opacity: 0, scale: 0.98 }}
              transition={{ duration: 0.22 }}
              className="flex h-[88vh] md:h-[680px] w-full md:max-w-md flex-col overflow-hidden rounded-t-3xl md:rounded-3xl bg-white shadow-floating border border-black/10"
            >
              {/* Header */}
              <div className="flex items-center justify-between bg-charcoal px-5 py-4 text-white">
                <div className="flex items-center gap-3">
                  <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-brand-500">
                    <Bot className="w-5 h-5" />
                  </div>
                  <div>
                    <h2 className="font-extrabold text-sm leading-tight">BiteMate AI</h2>
                    <p className="text-[11px] text-white/70">
                      Grounded in {discoveryLocationCity} DB · Demo-safe
                    </p>
                  </div>
                </div>
                <button
                  onClick={closeBiteMate}
                  className="rounded-full p-2 text-white/70 hover:bg-white/10 hover:text-white"
                  aria-label="Close BiteMate"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {/* Messages */}
              <div ref={scrollRef} className="flex-1 overflow-y-auto bg-ivory px-4 py-4 space-y-3.5">
                {messages.map((m) => (
                  <div
                    key={m.id}
                    className={`flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}
                  >
                    <div
                      className={`max-w-[90%] rounded-2xl px-4 py-3 text-[13px] shadow-sm ${
                        m.role === 'user'
                          ? 'bg-brand-500 text-white rounded-br-md'
                          : 'bg-white text-charcoal border border-black/[0.06] rounded-bl-md space-y-1'
                      }`}
                    >
                      {m.role === 'user' ? m.content : renderSimpleMarkdown(m.content)}

                      {m.meta?.recommended_restaurants && m.meta.recommended_restaurants.length > 0 && (
                        <div className="mt-3 space-y-2 border-t border-black/5 pt-2.5">
                          {m.meta.recommended_restaurants.slice(0, 3).map((r) => (
                            <Link
                              key={r.id}
                              to={`/food/${r.id}`}
                              onClick={closeBiteMate}
                              className="flex items-center justify-between gap-2 rounded-xl bg-ivory px-3 py-2 hover:bg-brand-50 transition border border-black/[0.05]"
                            >
                              <div className="min-w-0">
                                <p className="text-xs font-bold text-charcoal truncate">{r.name}</p>
                                <p className="text-[11px] text-muted truncate">{r.area} · {r.category}</p>
                              </div>
                              <ArrowRight className="w-3.5 h-3.5 text-brand-500 shrink-0" />
                            </Link>
                          ))}
                        </div>
                      )}

                      {m.meta?.event_suggestion && (
                        <button
                          type="button"
                          onClick={() => {
                            closeBiteMate();
                            navigate('/events', { state: { prefill: m.meta?.event_suggestion } });
                          }}
                          className="mt-3 flex w-full items-center justify-center gap-1.5 rounded-xl bg-charcoal px-3 py-2 text-xs font-bold text-white hover:bg-brand-600 transition"
                        >
                          <CalendarPlus className="w-3.5 h-3.5" /> Start "{m.meta.event_suggestion.suggested_title}"
                        </button>
                      )}
                    </div>
                    {m.meta?.engine && (
                      <span className="mt-1 px-1 text-[10px] text-muted">
                        Intent: {m.meta.intent} · Engine: {m.meta.engine} · Mode: {m.meta.source_mode?.toUpperCase()}
                      </span>
                    )}
                  </div>
                ))}

                {loading && (
                  <div className="flex items-center gap-2 rounded-2xl bg-white border border-black/5 px-4 py-3 text-xs text-muted w-fit shadow-sm">
                    <Sparkles className="w-3.5 h-3.5 text-brand-500 animate-pulse" />
                    Searching verified spots & menus...
                  </div>
                )}

                {messages.length <= 2 && (
                  <div className="pt-2">
                    <p className="text-[11px] font-semibold uppercase tracking-wider text-muted mb-2">
                      Try asking
                    </p>
                    <div className="flex flex-wrap gap-1.5">
                      {QUICK_PROMPTS.map((qp) => (
                        <button
                          key={qp}
                          type="button"
                          onClick={() => sendMessage(qp)}
                          className="rounded-full border border-brand-200 bg-white px-3 py-1.5 text-left text-[11px] font-semibold text-charcoal hover:border-brand-400 hover:bg-brand-50 transition"
                        >
                          {qp}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Input */}
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  sendMessage();
                }}
                className="flex items-center gap-2 border-t border-black/5 bg-white p-3"
              >
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="Ask about budgets, cafes, or parties..."
                  className="flex-1 rounded-2xl bg-cream px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-brand-300"
                />
                <button
                  type="submit"
                  disabled={!input.trim() || loading}
                  className="flex h-10 w-10 items-center justify-center rounded-2xl bg-brand-500 text-white transition hover:bg-brand-600 disabled:opacity-45"
                  aria-label="Send message"
                >
                  <Send className="w-4 h-4" />
                </button>
              </form>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
};
