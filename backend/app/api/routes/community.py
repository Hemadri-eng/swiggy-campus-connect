"""Campus Community module (NMIMS MPSTME, Indore) — communities, feed, likes, comments, save, report, block."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_user, get_optional_user
from app.database.session import get_db
from app.models.models import (
    Comment,
    Community,
    CommunityMembership,
    ContentReport,
    Like,
    Post,
    SavedPost,
    User,
    UserBlock,
)
from app.schemas.schemas import CommentCreateRequest, PostCreateRequest, ReportCreateRequest
from app.services.serializers import serialize_comment, serialize_community, serialize_post
from app.services.ws_manager import ws_manager

router = APIRouter(prefix="/community", tags=["Campus Community"])


@router.get("/communities")
def list_communities(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    rows = (
        db.query(Community)
        .options(joinedload(Community.college), joinedload(Community.memberships), joinedload(Community.posts))
        .all()
    )
    joined_ids: set[int] = set()
    if current_user:
        joined_ids = {
            m.community_id
            for m in db.query(CommunityMembership).filter(CommunityMembership.user_id == current_user.id).all()
        }
    return [serialize_community(c, joined_ids=joined_ids) for c in rows]


@router.post("/communities/{community_id}/join")
def toggle_join_community(
    community_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    c = db.query(Community).filter(Community.id == community_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Community not found.")
    existing = db.query(CommunityMembership).filter(
        CommunityMembership.community_id == community_id,
        CommunityMembership.user_id == current_user.id,
    ).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"joined": False, "message": f"Left {c.name}."}
    db.add(CommunityMembership(community_id=community_id, user_id=current_user.id))
    db.commit()
    return {"joined": True, "message": f"Joined {c.name}!"}


@router.get("/posts")
def list_posts(
    community_slug: Optional[str] = Query(default=None),
    post_type: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    q = (
        db.query(Post)
        .options(
            joinedload(Post.community),
            joinedload(Post.author).joinedload(User.profile),
            joinedload(Post.restaurant),
            joinedload(Post.event),
            joinedload(Post.likes),
            joinedload(Post.comments).joinedload(Comment.author).joinedload(User.profile),
        )
        .filter(Post.is_hidden == False)  # noqa: E712
    )
    if community_slug and community_slug != "all":
        comm = db.query(Community).filter(Community.slug == community_slug).first()
        if comm:
            q = q.filter(Post.community_id == comm.id)
        else:
            return {"total": 0, "posts": []}
    if post_type and post_type != "all":
        q = q.filter(Post.post_type == post_type)

    blocked_ids: set[int] = set()
    saved_ids: set[int] = set()
    if current_user:
        blocked_ids = {
            b.blocked_user_id for b in db.query(UserBlock).filter(UserBlock.blocker_id == current_user.id).all()
        }
        saved_ids = {
            s.post_id for s in db.query(SavedPost).filter(SavedPost.user_id == current_user.id).all()
        }
    if blocked_ids:
        q = q.filter(~Post.author_id.in_(blocked_ids))

    total = q.count()
    rows = q.order_by(Post.created_at.desc()).offset((page - 1) * limit).limit(limit).all()
    uid = current_user.id if current_user else None
    return {
        "total": total,
        "page": page,
        "posts": [serialize_post(p, current_user_id=uid, saved_post_ids=saved_ids) for p in rows],
    }


@router.post("/posts", status_code=status.HTTP_201_CREATED)
async def create_post(
    payload: PostCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    comm = db.query(Community).filter(Community.id == payload.community_id).first()
    if not comm:
        raise HTTPException(status_code=404, detail="Community not found.")

    post = Post(
        community_id=payload.community_id,
        author_id=current_user.id,
        restaurant_id=payload.restaurant_id,
        event_id=payload.event_id,
        post_type=payload.post_type,
        title=payload.title.strip() if payload.title else None,
        content=payload.content.strip(),
        image_url=payload.image_url,
        tags=payload.tags,
    )
    db.add(post)
    db.commit()

    loaded = (
        db.query(Post)
        .options(
            joinedload(Post.community),
            joinedload(Post.author).joinedload(User.profile),
            joinedload(Post.restaurant),
            joinedload(Post.event),
            joinedload(Post.likes),
            joinedload(Post.comments),
        )
        .filter(Post.id == post.id)
        .first()
    )
    data = serialize_post(loaded, current_user_id=current_user.id, saved_post_ids=set())
    await ws_manager.broadcast("community_post", data)
    return data


@router.post("/posts/{post_id}/like")
async def toggle_like(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    existing = db.query(Like).filter(Like.post_id == post_id, Like.user_id == current_user.id).first()
    if existing:
        db.delete(existing)
        liked = False
    else:
        db.add(Like(post_id=post_id, user_id=current_user.id))
        liked = True
    db.commit()
    count = db.query(Like).filter(Like.post_id == post_id).count()
    await ws_manager.broadcast("post_liked", {"post_id": post_id, "like_count": count})
    return {"liked": liked, "like_count": count}


@router.post("/posts/{post_id}/save")
def toggle_save_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = db.query(SavedPost).filter(SavedPost.post_id == post_id, SavedPost.user_id == current_user.id).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"saved": False}
    db.add(SavedPost(post_id=post_id, user_id=current_user.id))
    db.commit()
    return {"saved": True}


@router.post("/posts/{post_id}/comments", status_code=status.HTTP_201_CREATED)
async def add_comment(
    post_id: int,
    payload: CommentCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    post = db.query(Post).filter(Post.id == post_id, Post.is_hidden == False).first()  # noqa: E712
    if not post:
        raise HTTPException(status_code=404, detail="Post not found.")
    cm = Comment(post_id=post_id, author_id=current_user.id, content=payload.content.strip())
    db.add(cm)
    db.commit()
    loaded = db.query(Comment).options(joinedload(Comment.author).joinedload(User.profile)).filter(Comment.id == cm.id).first()
    data = serialize_comment(loaded)
    await ws_manager.broadcast("post_commented", {"post_id": post_id, "comment": data})
    return data


@router.post("/report", status_code=status.HTTP_201_CREATED)
def submit_report(
    payload: ReportCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not payload.post_id and not payload.comment_id:
        raise HTTPException(status_code=400, detail="Report must target a post or comment.")
    rep = ContentReport(
        reporter_id=current_user.id,
        post_id=payload.post_id,
        comment_id=payload.comment_id,
        reason=payload.reason,
        details=payload.details,
        status="open",
    )
    db.add(rep)
    db.commit()
    return {"message": "Report submitted for moderator review. Thank you for keeping the campus community safe.", "report_id": rep.id}


@router.post("/users/{target_user_id}/block")
def block_user(
    target_user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if target_user_id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot block yourself.")
    existing = db.query(UserBlock).filter(
        UserBlock.blocker_id == current_user.id,
        UserBlock.blocked_user_id == target_user_id,
    ).first()
    if existing:
        db.delete(existing)
        db.commit()
        return {"blocked": False, "message": "User unblocked."}
    db.add(UserBlock(blocker_id=current_user.id, blocked_user_id=target_user_id))
    db.commit()
    return {"blocked": True, "message": "User blocked. Their posts are now hidden from your feed."}
