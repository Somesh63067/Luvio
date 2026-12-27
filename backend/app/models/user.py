from datetime import date
from app.extensions import db
from .base import new_uuid, utcnow, iso


def calculate_age(dob: date | None) -> int | None:
    if not dob:
        return None
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


class Profile(db.Model):
    __tablename__ = "profiles"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=True)
    full_name = db.Column(db.String(120), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(32), nullable=False)
    connection_preference = db.Column(db.String(40), nullable=False, default="friendship", index=True)
    headline = db.Column(db.String(120), default="")
    bio = db.Column(db.Text, default="")
    city = db.Column(db.String(100), default="", index=True)
    state = db.Column(db.String(100), default="")
    country = db.Column(db.String(100), default="")
    education = db.Column(db.String(150), default="")
    profession = db.Column(db.String(150), default="")
    hobbies = db.Column(db.String(300), default="")
    role = db.Column(db.String(16), nullable=False, default="user")
    account_status = db.Column(db.String(20), nullable=False, default="active", index=True)
    suspension_reason = db.Column(db.String(300), nullable=True)
    is_verified = db.Column(db.Boolean, nullable=False, default=False)
    email_verified = db.Column(db.Boolean, nullable=False, default=False)
    onboarding_completed = db.Column(db.Boolean, nullable=False, default=False)
    onboarding_step = db.Column(db.Integer, nullable=False, default=1)
    profile_visibility = db.Column(db.String(20), nullable=False, default="public", index=True)
    is_online = db.Column(db.Boolean, nullable=False, default=False)
    last_seen_at = db.Column(db.DateTime(timezone=True), default=utcnow, index=True)
    boosted_until = db.Column(db.DateTime(timezone=True), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    photos = db.relationship(
        "ProfilePhoto",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="ProfilePhoto.display_order.asc()",
    )
    preferences = db.relationship(
        "UserPreference",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    interest_links = db.relationship(
        "UserInterest",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    @property
    def age(self) -> int | None:
        return calculate_age(self.date_of_birth)

    @property
    def primary_photo_url(self) -> str | None:
        approved = [p for p in self.photos if p.moderation_status != "rejected"]
        for p in approved:
            if p.is_primary:
                return p.photo_url
        return approved[0].photo_url if approved else None

    @property
    def interest_names(self) -> list[str]:
        return [link.interest.name for link in self.interest_links if link.interest]

    def completion_percentage(self) -> int:
        checks = [
            bool(self.full_name and self.full_name.strip()),
            bool(self.date_of_birth),
            bool(self.city and self.city.strip()),
            bool(self.headline and self.headline.strip()),
            bool(self.bio and len(self.bio.strip()) >= 20),
            bool(self.education or self.profession),
            len(self.interest_links) >= 2,
            any(p.moderation_status != "rejected" for p in self.photos),
            bool(self.connection_preference),
            bool(self.country and self.country.strip()),
        ]
        return int(round((sum(checks) / len(checks)) * 100))

    def to_public_dict(self, include_private: bool = False, viewer_is_admin: bool = False) -> dict:
        prefs = self.preferences
        show_online = True if (include_private or viewer_is_admin or not prefs) else prefs.show_online_status
        show_last_seen = True if (include_private or viewer_is_admin or not prefs) else prefs.show_last_seen

        visible_photos = (
            self.photos
            if (include_private or viewer_is_admin)
            else [p for p in self.photos if p.moderation_status == "approved"]
        )

        data = {
            "id": self.id,
            "full_name": self.full_name,
            "age": self.age,
            "gender": self.gender,
            "connection_preference": self.connection_preference,
            "headline": self.headline or "",
            "bio": self.bio or "",
            "city": self.city or "",
            "state": self.state or "",
            "country": self.country or "",
            "education": self.education or "",
            "profession": self.profession or "",
            "hobbies": self.hobbies or "",
            "is_verified": self.is_verified,
            "profile_visibility": self.profile_visibility,
            "is_online": self.is_online if show_online else None,
            "last_seen_at": iso(self.last_seen_at) if show_last_seen else None,
            "primary_photo_url": visible_photos[0].photo_url if visible_photos else None,
            "photos": [p.to_dict() for p in visible_photos],
            "interests": [
                {"id": l.interest.id, "name": l.interest.name, "icon": l.interest.icon}
                for l in self.interest_links
                if l.interest
            ],
            "completion_percentage": self.completion_percentage(),
            "is_boosted": bool(self.boosted_until and self.boosted_until.replace(tzinfo=None) > utcnow().replace(tzinfo=None)),
        }
        # Pick explicit primary photo if set
        for p in visible_photos:
            if p.is_primary:
                data["primary_photo_url"] = p.photo_url
                break

        if include_private or viewer_is_admin:
            data.update(
                {
                    "email": self.email,
                    "date_of_birth": self.date_of_birth.isoformat() if self.date_of_birth else None,
                    "role": self.role,
                    "account_status": self.account_status,
                    "suspension_reason": self.suspension_reason,
                    "email_verified": self.email_verified,
                    "onboarding_completed": self.onboarding_completed,
                    "onboarding_step": self.onboarding_step,
                    "created_at": iso(self.created_at),
                    "updated_at": iso(self.updated_at),
                    "preferences": prefs.to_dict() if prefs else None,
                }
            )
        return data


class ProfilePhoto(db.Model):
    __tablename__ = "profile_photos"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    user_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    storage_path = db.Column(db.String(500), nullable=False)
    photo_url = db.Column(db.String(600), nullable=False)
    is_primary = db.Column(db.Boolean, nullable=False, default=False)
    display_order = db.Column(db.Integer, nullable=False, default=0)
    moderation_status = db.Column(db.String(20), nullable=False, default="approved")
    moderation_note = db.Column(db.String(300), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("Profile", back_populates="photos")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "photo_url": self.photo_url,
            "is_primary": self.is_primary,
            "display_order": self.display_order,
            "moderation_status": self.moderation_status,
            "moderation_note": self.moderation_note,
            "created_at": iso(self.created_at),
        }


class UserPreference(db.Model):
    __tablename__ = "user_preferences"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    user_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), unique=True, nullable=False)
    min_age = db.Column(db.Integer, nullable=False, default=18)
    max_age = db.Column(db.Integer, nullable=False, default=60)
    preferred_genders = db.Column(db.JSON, nullable=False, default=lambda: ["woman", "man", "non_binary", "other"])
    preferred_goals = db.Column(
        db.JSON,
        nullable=False,
        default=lambda: ["friendship", "serious_relationship", "casual_dating", "long_term_relationship"],
    )
    preferred_city = db.Column(db.String(100), default="")
    show_online_status = db.Column(db.Boolean, nullable=False, default=True)
    show_last_seen = db.Column(db.Boolean, nullable=False, default=True)
    who_can_message = db.Column(db.String(30), nullable=False, default="matches_only")
    hide_profile = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("Profile", back_populates="preferences")

    def to_dict(self) -> dict:
        return {
            "min_age": self.min_age,
            "max_age": self.max_age,
            "preferred_genders": self.preferred_genders or [],
            "preferred_goals": self.preferred_goals or [],
            "preferred_city": self.preferred_city or "",
            "show_online_status": self.show_online_status,
            "show_last_seen": self.show_last_seen,
            "who_can_message": self.who_can_message,
            "hide_profile": self.hide_profile,
        }


class Interest(db.Model):
    __tablename__ = "interests"

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    name = db.Column(db.String(60), unique=True, nullable=False)
    category = db.Column(db.String(40), nullable=False, default="lifestyle")
    icon = db.Column(db.String(50), default="bi-stars")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    def to_dict(self) -> dict:
        return {"id": self.id, "name": self.name, "category": self.category, "icon": self.icon}


class UserInterest(db.Model):
    __tablename__ = "user_interests"
    __table_args__ = (db.UniqueConstraint("user_id", "interest_id", name="uq_user_interest"),)

    id = db.Column(db.String(36), primary_key=True, default=new_uuid)
    user_id = db.Column(db.String(36), db.ForeignKey("profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    interest_id = db.Column(db.String(36), db.ForeignKey("interests.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("Profile", back_populates="interest_links")
    interest = db.relationship("Interest")
