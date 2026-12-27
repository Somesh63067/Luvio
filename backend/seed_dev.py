"""Development-only database seed script for Luvio.

Creates realistic sample adult profiles (with hashed passwords) and an optional
local admin account so you can test discovery, matching, chat, and moderation
immediately in Local Dev Mode. Do NOT run in production.
"""

import os
from datetime import date, datetime, timezone
from werkzeug.security import generate_password_hash
from app import create_app
from app.extensions import db
from app.models import (
    Interest,
    Like,
    Profile,
    Subscription,
    UserInterest,
    UserPreference,
)
from app.services.matching_service import compute_compatibility, get_or_create_match

SAMPLE_PASSWORD = os.getenv("SEED_USER_PASSWORD", "LuvioDemo123!")

SAMPLE_PROFILES = [
    {
        "email": "maya@example.com",
        "full_name": "Maya Sharma",
        "date_of_birth": date(1998, 4, 14),
        "gender": "woman",
        "connection_preference": "serious_relationship",
        "headline": "Product designer who loves chai, indie gigs & weekend hikes",
        "bio": "Curious about people, good design, and finding hidden coffee spots across the city. Looking for someone kind, funny, and ready for real conversations.",
        "city": "Bengaluru",
        "state": "Karnataka",
        "country": "India",
        "education": "B.Des, NID",
        "profession": "Senior Product Designer",
        "hobbies": "Sketching, specialty coffee, trail walking",
        "is_verified": True,
        "interests": ["Music", "Travel", "Food", "Art", "Photography", "Nature"],
    },
    {
        "email": "arjun@example.com",
        "full_name": "Arjun Mehta",
        "date_of_birth": date(1996, 9, 22),
        "gender": "man",
        "connection_preference": "long_term_relationship",
        "headline": "Software engineer, amateur chef & marathon runner",
        "bio": "I spend weekdays building clean web apps and weekends trying out new pasta recipes or running around Cubbon Park. Always down for a book recommendation.",
        "city": "Bengaluru",
        "state": "Karnataka",
        "country": "India",
        "education": "B.Tech Computer Science",
        "profession": "Full-Stack Engineer",
        "hobbies": "Cooking, running, sci-fi novels",
        "is_verified": True,
        "interests": ["Technology", "Food", "Cooking", "Fitness", "Reading", "Movies"],
    },
    {
        "email": "ananya@example.com",
        "full_name": "Ananya Iyer",
        "date_of_birth": date(1999, 1, 9),
        "gender": "woman",
        "connection_preference": "friendship",
        "headline": "Looking for creative friends & concert buddies",
        "bio": "Recently moved cities and excited to meet genuine people for live music, board game nights, and Sunday brunch adventures.",
        "city": "Mumbai",
        "state": "Maharashtra",
        "country": "India",
        "education": "M.A. Media Studies",
        "profession": "Content Strategist",
        "hobbies": "Live concerts, journaling, thrifting",
        "is_verified": False,
        "interests": ["Music", "Movies", "Dancing", "Food", "Travel", "Volunteering"],
    },
    {
        "email": "kabir@example.com",
        "full_name": "Kabir Verma",
        "date_of_birth": date(1995, 11, 30),
        "gender": "man",
        "connection_preference": "casual_dating",
        "headline": "Photographer chasing golden hour & great street food",
        "bio": "Storyteller behind the lens. Equally happy on a spontaneous coastal road trip or debating classic cinema over tacos.",
        "city": "Delhi",
        "state": "Delhi",
        "country": "India",
        "education": "B.A. Fine Arts",
        "profession": "Editorial Photographer",
        "hobbies": "Film photography, cycling, jazz",
        "is_verified": True,
        "interests": ["Photography", "Travel", "Movies", "Food", "Art", "Pets"],
    },
    {
        "email": "elena@example.com",
        "full_name": "Elena Rostova",
        "date_of_birth": date(1997, 7, 18),
        "gender": "woman",
        "connection_preference": "serious_relationship",
        "headline": "Yoga teacher & plant parent who values warmth and humor",
        "bio": "Slow mornings, acoustic playlists, and honest communication mean everything to me. Let's grab matcha and see where conversation takes us.",
        "city": "Bengaluru",
        "state": "Karnataka",
        "country": "India",
        "education": "M.Sc. Psychology",
        "profession": "Wellness Coach",
        "hobbies": "Yoga, baking sourdough, botany",
        "is_verified": True,
        "interests": ["Fitness", "Nature", "Reading", "Cooking", "Pets", "Music"],
    },
    {
        "email": "sam@example.com",
        "full_name": "Sam Rivera",
        "date_of_birth": date(1998, 2, 5),
        "gender": "non_binary",
        "connection_preference": "friendship",
        "headline": "Indie game dev, cat lover & trivia champion",
        "bio": "Building cozy strategy games by day and losing at karaoke by night. Always excited to make authentic friendships with curious minds.",
        "city": "Pune",
        "state": "Maharashtra",
        "country": "India",
        "education": "B.Sc. Digital Media",
        "profession": "Game Designer",
        "hobbies": "Indie games, sketching, karaoke",
        "is_verified": False,
        "interests": ["Gaming", "Technology", "Art", "Pets", "Movies", "Music"],
    },
]


def seed():
    app = create_app()
    with app.app_context():
        interest_map = {i.name: i for i in Interest.query.all()}
        created_users = {}

        # Optional admin account for local moderation testing
        admin_email = os.getenv("ADMIN_BOOTSTRAP_EMAIL", "admin@luvio.local").strip().lower()
        admin_pw = os.getenv("ADMIN_BOOTSTRAP_PASSWORD", "LuvioAdmin123!")
        admin = Profile.query.filter_by(email=admin_email).first()
        if not admin:
            admin = Profile(
                email=admin_email,
                password_hash=generate_password_hash(admin_pw),
                full_name="Luvio Admin",
                date_of_birth=date(1992, 6, 15),
                gender="other",
                connection_preference="friendship",
                headline="Platform Administrator",
                bio="Luvio moderation and safety team account.",
                city="Bengaluru",
                state="Karnataka",
                country="India",
                role="admin",
                account_status="active",
                is_verified=True,
                email_verified=True,
                onboarding_completed=True,
                onboarding_step=5,
                profile_visibility="hidden",
                last_seen_at=datetime.now(timezone.utc),
            )
            db.session.add(admin)
            db.session.flush()
            db.session.add(UserPreference(user_id=admin.id, hide_profile=True))
            db.session.add(Subscription(user_id=admin.id, plan="premium", status="active", payment_mode="test"))
            print(f"[seed] Created admin account: {admin_email}")

        for spec in SAMPLE_PROFILES:
            existing = Profile.query.filter_by(email=spec["email"]).first()
            if existing:
                created_users[spec["email"]] = existing
                continue
            u = Profile(
                email=spec["email"],
                password_hash=generate_password_hash(SAMPLE_PASSWORD),
                full_name=spec["full_name"],
                date_of_birth=spec["date_of_birth"],
                gender=spec["gender"],
                connection_preference=spec["connection_preference"],
                headline=spec["headline"],
                bio=spec["bio"],
                city=spec["city"],
                state=spec["state"],
                country=spec["country"],
                education=spec["education"],
                profession=spec["profession"],
                hobbies=spec["hobbies"],
                role="user",
                account_status="active",
                is_verified=spec["is_verified"],
                email_verified=True,
                onboarding_completed=True,
                onboarding_step=5,
                profile_visibility="public",
                is_online=spec["email"] in ("maya@example.com", "elena@example.com"),
                last_seen_at=datetime.now(timezone.utc),
            )
            db.session.add(u)
            db.session.flush()
            db.session.add(UserPreference(user_id=u.id))
            db.session.add(Subscription(user_id=u.id, plan="free", status="active", payment_mode="test"))
            for name in spec["interests"]:
                intr = interest_map.get(name)
                if intr:
                    db.session.add(UserInterest(user_id=u.id, interest_id=intr.id))
            created_users[spec["email"]] = u
            print(f"[seed] Created sample profile: {spec['email']}")

        # Seed one mutual like/match between Maya and Arjun for immediate demo
        maya = created_users.get("maya@example.com")
        arjun = created_users.get("arjun@example.com")
        if maya and arjun:
            for a, b in ((maya, arjun), (arjun, maya)):
                if not Like.query.filter_by(liker_id=a.id, liked_id=b.id).first():
                    db.session.add(Like(liker_id=a.id, liked_id=b.id, action="like"))
            db.session.flush()
            score = compute_compatibility(maya, arjun)
            get_or_create_match(maya.id, arjun.id, score)

        # Elena also likes Arjun (so Arjun has someone in "Who Liked You")
        elena = created_users.get("elena@example.com")
        if elena and arjun and not Like.query.filter_by(liker_id=elena.id, liked_id=arjun.id).first():
            db.session.add(Like(liker_id=elena.id, liked_id=arjun.id, action="like"))

        db.session.commit()
        print("[seed] Development seed completed.")


if __name__ == "__main__":
    seed()
