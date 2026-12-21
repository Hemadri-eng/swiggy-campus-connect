import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Users,
  GraduationCap,
  Heart,
  MessageSquare,
  Bookmark,
  Share2,
  Flag,
  Send,
  Plus,
  X,
  Ban,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { apiRequest } from '../services/api';
import { CommunityDTO, PostDTO, RestaurantDTO } from '../types';

export const CommunityPage: React.FC = () => {
  const { user, campusName, campusCity, discoveryLocationSlug, setAuthModalOpen, showToast } = useApp();

  const [communities, setCommunities] = useState<CommunityDTO[]>([]);
  const [posts, setPosts] = useState<PostDTO[]>([]);
  const [restaurants, setRestaurants] = useState<RestaurantDTO[]>([]);
  const [activeSlug, setActiveSlug] = useState('all');
  const [composeOpen, setComposeOpen] = useState(false);

  // Composer state
  const [postCommunityId, setPostCommunityId] = useState<number>(0);
  const [postType, setPostType] = useState('discussion');
  const [postTitle, setPostTitle] = useState('');
  const [postContent, setPostContent] = useState('');
  const [taggedRestId, setTaggedRestId] = useState('');
  const [submitting, setSubmitting] = useState(false);

  // Inline comment box
  const [commentText, setCommentText] = useState<Record<number, string>>({});
  const [expandedComments, setExpandedComments] = useState<Record<number, boolean>>({});

  // Report modal
  const [reportPostId, setReportPostId] = useState<number | null>(null);
  const [reportReason, setReportReason] = useState('Spam or misleading content');

  const loadData = async () => {
    try {
      const [comms, postRes] = await Promise.all([
        apiRequest<CommunityDTO[]>('/api/community/communities'),
        apiRequest<{ posts: PostDTO[] }>(`/api/community/posts?community_slug=${activeSlug}&limit=30`),
      ]);
      setCommunities(comms);
      if (comms.length > 0 && !postCommunityId) setPostCommunityId(comms[0].id);
      setPosts(postRes.posts || []);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeSlug, user]);

  useEffect(() => {
    apiRequest<{ results: RestaurantDTO[] }>(`/api/restaurants?location=${discoveryLocationSlug}&limit=30`)
      .then((r) => setRestaurants(r.results || []))
      .catch(() => {});
  }, [discoveryLocationSlug]);

  // Real-time WebSocket feed updates
  useEffect(() => {
    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const wsUrl = `${protocol}://${window.location.host}/ws/community`;
    let ws: WebSocket | null = null;
    try {
      ws = new WebSocket(wsUrl);
      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data);
          if (msg.type === 'community_post') {
            setPosts((prev) => (prev.some((p) => p.id === msg.payload.id) ? prev : [msg.payload, ...prev]));
          } else if (msg.type === 'post_liked') {
            setPosts((prev) =>
              prev.map((p) => (p.id === msg.payload.post_id ? { ...p, like_count: msg.payload.like_count } : p))
            );
          } else if (msg.type === 'post_commented') {
            setPosts((prev) =>
              prev.map((p) =>
                p.id === msg.payload.post_id && !p.comments.some((c) => c.id === msg.payload.comment.id)
                  ? { ...p, comments: [...p.comments, msg.payload.comment], comment_count: p.comment_count + 1 }
                  : p
              )
            );
          }
        } catch {
          // ignore malformed ws message
        }
      };
    } catch {
      // ignore if ws blocked
    }
    return () => {
      ws?.close();
    };
  }, []);

  const handleJoinToggle = async (id: number) => {
    if (!user) {
      setAuthModalOpen(true);
      return;
    }
    const res = await apiRequest<{ joined: boolean; message: string }>(`/api/community/communities/${id}/join`, {
      method: 'POST',
    });
    setCommunities((prev) =>
      prev.map((c) =>
        c.id === id ? { ...c, is_joined: res.joined, member_count: c.member_count + (res.joined ? 1 : -1) } : c
      )
    );
    showToast(res.message, 'success');
  };

  const handleCreatePost = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user) {
      setAuthModalOpen(true);
      return;
    }
    setSubmitting(true);
    try {
      const created = await apiRequest<PostDTO>('/api/community/posts', {
        method: 'POST',
        body: JSON.stringify({
          community_id: postCommunityId || communities[0]?.id,
          post_type: postType,
          title: postTitle || null,
          content: postContent,
          restaurant_id: taggedRestId ? Number(taggedRestId) : null,
        }),
      });
      setPosts((prev) => (prev.some((p) => p.id === created.id) ? prev : [created, ...prev]));
      setPostTitle('');
      setPostContent('');
      setTaggedRestId('');
      setComposeOpen(false);
      showToast('Post shared with the campus community!', 'success');
    } catch (err: any) {
      showToast(err.message, 'error');
    } finally {
      setSubmitting(false);
    }
  };

  const handleLike = async (postId: number) => {
    if (!user) {
      setAuthModalOpen(true);
      return;
    }
    const res = await apiRequest<{ liked: boolean; like_count: number }>(`/api/community/posts/${postId}/like`, {
      method: 'POST',
    });
    setPosts((prev) => prev.map((p) => (p.id === postId ? { ...p, is_liked: res.liked, like_count: res.like_count } : p)));
  };

  const handleSave = async (postId: number) => {
    if (!user) {
      setAuthModalOpen(true);
      return;
    }
    const res = await apiRequest<{ saved: boolean }>(`/api/community/posts/${postId}/save`, { method: 'POST' });
    setPosts((prev) => prev.map((p) => (p.id === postId ? { ...p, is_saved: res.saved } : p)));
    showToast(res.saved ? 'Post saved!' : 'Removed from saved posts.', 'info');
  };

  const handleComment = async (postId: number) => {
    if (!user) {
      setAuthModalOpen(true);
      return;
    }
    const content = (commentText[postId] || '').trim();
    if (!content) return;
    const cm = await apiRequest(`/api/community/posts/${postId}/comments`, {
      method: 'POST',
      body: JSON.stringify({ content }),
    });
    setPosts((prev) =>
      prev.map((p) =>
        p.id === postId && !p.comments.some((c) => c.id === cm.id)
          ? { ...p, comments: [...p.comments, cm], comment_count: p.comment_count + 1 }
          : p
      )
    );
    setCommentText((prev) => ({ ...prev, [postId]: '' }));
    setExpandedComments((prev) => ({ ...prev, [postId]: true }));
  };

  const handleReport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user || !reportPostId) {
      setAuthModalOpen(true);
      return;
    }
    const res = await apiRequest<{ message: string }>('/api/community/report', {
      method: 'POST',
      body: JSON.stringify({ post_id: reportPostId, reason: reportReason }),
    });
    setReportPostId(null);
    showToast(res.message, 'success');
  };

  const handleBlock = async (targetUserId: number, name: string) => {
    if (!user) {
      setAuthModalOpen(true);
      return;
    }
    const res = await apiRequest<{ blocked: boolean; message: string }>(`/api/community/users/${targetUserId}/block`, {
      method: 'POST',
    });
    showToast(res.message || `Updated block status for ${name}`, 'info');
    loadData();
  };

  return (
    <div className="mx-auto max-w-7xl px-4 md:px-6 py-6 space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 rounded-[2rem] bg-gradient-to-br from-brand-50 via-white to-amber-50/50 border border-brand-100 p-6 shadow-card">
        <div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-white px-3 py-1 text-xs font-bold text-brand-700 border border-brand-100">
            <GraduationCap className="w-3.5 h-3.5" /> {campusName} · {campusCity}
          </span>
          <h1 className="mt-2.5 text-3xl font-extrabold text-charcoal">Campus Community</h1>
          <p className="mt-1 text-sm text-muted max-w-xl">
            Honest food finds, cafe reviews, and student meetup announcements. Your campus community stays anchored at {campusName} regardless of which city you're exploring.
          </p>
        </div>

        <button
          onClick={() => {
            if (!user) {
              setAuthModalOpen(true);
              showToast('Sign in to share a post with your campus.', 'info');
              return;
            }
            setComposeOpen(true);
          }}
          className="inline-flex items-center justify-center gap-2 rounded-2xl bg-brand-500 px-5 py-3 text-sm font-bold text-white shadow-sm hover:bg-brand-600 transition shrink-0"
        >
          <Plus className="w-4 h-4" /> New Post
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left Sidebar — Communities */}
        <aside className="lg:col-span-4 space-y-3">
          <h2 className="text-sm font-extrabold uppercase tracking-wider text-muted px-1">Communities</h2>
          <button
            onClick={() => setActiveSlug('all')}
            className={`w-full text-left rounded-2xl px-4 py-3 text-sm font-bold border transition ${
              activeSlug === 'all' ? 'bg-charcoal text-white border-charcoal' : 'bg-white text-charcoal border-black/[0.06]'
            }`}
          >
            All Campus Discussions
          </button>
          {communities.map((c) => (
            <div
              key={c.id}
              className={`rounded-2xl border p-4 transition ${
                activeSlug === c.slug ? 'bg-brand-50/70 border-brand-300' : 'bg-white border-black/[0.06]'
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <button onClick={() => setActiveSlug(c.slug)} className="text-left min-w-0">
                  <p className="font-bold text-sm text-charcoal hover:text-brand-600">{c.name}</p>
                  <p className="mt-0.5 text-[11px] text-muted line-clamp-2">{c.description}</p>
                </button>
                <button
                  onClick={() => handleJoinToggle(c.id)}
                  className={`shrink-0 rounded-full px-3 py-1 text-[11px] font-bold transition ${
                    c.is_joined
                      ? 'bg-cream text-charcoal hover:bg-black/10'
                      : 'bg-brand-500 text-white hover:bg-brand-600'
                  }`}
                >
                  {c.is_joined ? 'Joined' : 'Join'}
                </button>
              </div>
              <div className="mt-2.5 flex items-center gap-3 text-[10px] font-semibold text-muted">
                <span className="inline-flex items-center gap-1"><Users className="w-3 h-3" /> {c.member_count} members</span>
                <span>{c.post_count} posts</span>
              </div>
            </div>
          ))}
        </aside>

        {/* Right Feed */}
        <section className="lg:col-span-8 space-y-4">
          {posts.length === 0 ? (
            <div className="rounded-3xl bg-white border border-black/5 p-12 text-center shadow-card">
              <p className="font-bold text-charcoal">No posts in this community yet</p>
              <p className="mt-1 text-xs text-muted">Start a conversation or recommend your favourite affordable spot!</p>
            </div>
          ) : (
            posts.map((p) => (
              <article key={p.id} className="rounded-3xl bg-white border border-black/[0.06] p-5 shadow-card space-y-3">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-brand-100 text-brand-700 font-extrabold text-xs">
                      {p.author.full_name.slice(0, 2).toUpperCase()}
                    </div>
                    <div>
                      <p className="text-sm font-bold text-charcoal">
                        {p.author.full_name}
                        {p.author.year && (
                          <span className="ml-1.5 text-[11px] font-normal text-muted">· {p.author.year}</span>
                        )}
                      </p>
                      <p className="text-[11px] text-muted">
                        {p.community_name} · <span className="capitalize">{p.post_type.replace('_', ' ')}</span>
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-1">
                    {user && user.id !== p.author.id && (
                      <button
                        onClick={() => handleBlock(p.author.id, p.author.full_name)}
                        title="Block user"
                        className="rounded-full p-1.5 text-muted hover:bg-cream hover:text-charcoal"
                      >
                        <Ban className="w-3.5 h-3.5" />
                      </button>
                    )}
                    <button
                      onClick={() => {
                        if (!user) {
                          setAuthModalOpen(true);
                          return;
                        }
                        setReportPostId(p.id);
                      }}
                      title="Report post"
                      className="rounded-full p-1.5 text-muted hover:bg-red-50 hover:text-red-600"
                    >
                      <Flag className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>

                {p.title && <h3 className="font-extrabold text-base text-charcoal">{p.title}</h3>}
                <p className="text-sm text-charcoal/85 leading-relaxed whitespace-pre-wrap">{p.content}</p>

                {p.restaurant && (
                  <Link
                    to={`/food/${p.restaurant.id}`}
                    className="inline-flex items-center gap-2 rounded-xl bg-ivory border border-black/5 px-3 py-2 text-xs font-semibold text-charcoal hover:border-brand-300 transition"
                  >
                    <span className="text-brand-500">📍</span> {p.restaurant.name} · <span className="text-muted font-normal">{p.restaurant.area}</span>
                  </Link>
                )}

                {p.event && (
                  <Link
                    to={`/events/${p.event.id}`}
                    className="inline-flex items-center gap-2 rounded-xl bg-brand-50 border border-brand-100 px-3 py-2 text-xs font-semibold text-brand-700 hover:bg-brand-100 transition"
                  >
                    🎉 Meetup: {p.event.title} ({p.event.event_date})
                  </Link>
                )}

                <div className="flex items-center gap-5 pt-2 border-t border-black/5 text-xs font-semibold text-muted">
                  <button
                    onClick={() => handleLike(p.id)}
                    className={`inline-flex items-center gap-1.5 transition ${p.is_liked ? 'text-brand-600' : 'hover:text-charcoal'}`}
                  >
                    <Heart className={`w-4 h-4 ${p.is_liked ? 'fill-brand-500 text-brand-500' : ''}`} /> {p.like_count}
                  </button>
                  <button
                    onClick={() => setExpandedComments((prev) => ({ ...prev, [p.id]: !prev[p.id] }))}
                    className="inline-flex items-center gap-1.5 hover:text-charcoal"
                  >
                    <MessageSquare className="w-4 h-4" /> {p.comment_count}
                  </button>
                  <button
                    onClick={() => handleSave(p.id)}
                    className={`inline-flex items-center gap-1.5 transition ${p.is_saved ? 'text-brand-600' : 'hover:text-charcoal'}`}
                  >
                    <Bookmark className={`w-4 h-4 ${p.is_saved ? 'fill-brand-500 text-brand-500' : ''}`} /> Save
                  </button>
                  <button
                    onClick={() => {
                      navigator.clipboard?.writeText(window.location.href).catch(() => {});
                      showToast('Community link copied!', 'success');
                    }}
                    className="inline-flex items-center gap-1.5 hover:text-charcoal"
                  >
                    <Share2 className="w-4 h-4" /> Share
                  </button>
                </div>

                {/* Comments */}
                {(expandedComments[p.id] || p.comments.length > 0) && (
                  <div className="pt-2 space-y-2 border-t border-black/[0.04]">
                    {p.comments.map((cm) => (
                      <div key={cm.id} className="rounded-xl bg-ivory px-3 py-2 text-xs">
                        <span className="font-bold text-charcoal">{cm.author.full_name}: </span>
                        <span className="text-charcoal/85">{cm.content}</span>
                      </div>
                    ))}
                    <div className="flex gap-2 pt-1">
                      <input
                        type="text"
                        value={commentText[p.id] || ''}
                        onChange={(e) => setCommentText((prev) => ({ ...prev, [p.id]: e.target.value }))}
                        onKeyDown={(e) => {
                          if (e.key === 'Enter') handleComment(p.id);
                        }}
                        placeholder={user ? 'Write a comment...' : 'Sign in to comment...'}
                        className="flex-1 rounded-xl border border-black/10 px-3 py-1.5 text-xs outline-none focus:border-brand-500"
                      />
                      <button
                        onClick={() => handleComment(p.id)}
                        className="rounded-xl bg-charcoal px-3 py-1.5 text-white hover:bg-brand-600"
                        aria-label="Post comment"
                      >
                        <Send className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                )}
              </article>
            ))
          )}
        </section>
      </div>

      {/* Compose Post Modal */}
      {composeOpen && (
        <div className="fixed inset-0 z-[80] flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm">
          <div className="relative w-full max-w-lg rounded-3xl bg-white p-6 shadow-floating">
            <button onClick={() => setComposeOpen(false)} className="absolute right-4 top-4 rounded-full p-2 text-muted hover:bg-cream">
              <X className="w-5 h-5" />
            </button>
            <h2 className="text-xl font-extrabold text-charcoal mb-4">Share with {campusName}</h2>
            <form onSubmit={handleCreatePost} className="space-y-3">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-xs font-bold text-charcoal">Community</label>
                  <select
                    value={postCommunityId}
                    onChange={(e) => setPostCommunityId(Number(e.target.value))}
                    className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2 text-xs outline-none"
                  >
                    {communities.map((c) => (
                      <option key={c.id} value={c.id}>{c.name}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="text-xs font-bold text-charcoal">Post Type</label>
                  <select
                    value={postType}
                    onChange={(e) => setPostType(e.target.value)}
                    className="mt-1 w-full rounded-xl border border-black/10 px-3 py-2 text-xs outline-none"
                  >
                    <option value="discussion">Discussion</option>
                    <option value="recommendation">Restaurant Recommendation</option>
                    <option value="cafe_experience">Cafe Experience</option>
                    <option value="announcement">Event Announcement</option>
                    <option value="meetup">Meetup Call</option>
                  </select>
                </div>
              </div>
              <input
                type="text"
                value={postTitle}
                onChange={(e) => setPostTitle(e.target.value)}
                placeholder="Headline (optional)"
                className="w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none focus:border-brand-500"
              />
              <textarea
                rows={4}
                required
                value={postContent}
                onChange={(e) => setPostContent(e.target.value)}
                placeholder="Share a food tip, budget combo, cafe review, or meetup idea..."
                className="w-full rounded-xl border border-black/10 px-3.5 py-2.5 text-sm outline-none focus:border-brand-500"
              />
              <select
                value={taggedRestId}
                onChange={(e) => setTaggedRestId(e.target.value)}
                className="w-full rounded-xl border border-black/10 px-3 py-2 text-xs outline-none"
              >
                <option value="">Tag a restaurant or cafe (optional)</option>
                {restaurants.map((r) => (
                  <option key={r.id} value={r.id}>{r.name} ({r.area})</option>
                ))}
              </select>
              <button
                type="submit"
                disabled={submitting}
                className="w-full rounded-2xl bg-brand-500 py-3 text-sm font-bold text-white hover:bg-brand-600 disabled:opacity-50"
              >
                {submitting ? 'Posting...' : 'Publish Post'}
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Report Modal */}
      {reportPostId && (
        <div className="fixed inset-0 z-[80] flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm">
          <div className="relative w-full max-w-sm rounded-3xl bg-white p-6 shadow-floating">
            <button onClick={() => setReportPostId(null)} className="absolute right-4 top-4 rounded-full p-2 text-muted hover:bg-cream">
              <X className="w-4 h-4" />
            </button>
            <h3 className="text-lg font-extrabold text-charcoal">Report Post</h3>
            <p className="mt-1 text-xs text-muted">Reports are reviewed privately by campus moderators.</p>
            <form onSubmit={handleReport} className="mt-4 space-y-3">
              <select
                value={reportReason}
                onChange={(e) => setReportReason(e.target.value)}
                className="w-full rounded-xl border border-black/10 px-3 py-2.5 text-xs outline-none"
              >
                <option>Spam or misleading content</option>
                <option>Harassment or inappropriate language</option>
                <option>Fake restaurant pricing or promotion</option>
                <option>Privacy concern</option>
              </select>
              <button type="submit" className="w-full rounded-xl bg-red-600 py-2.5 text-xs font-bold text-white hover:bg-red-700">
                Submit Report
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
