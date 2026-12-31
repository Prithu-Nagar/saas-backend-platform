"""Organization and membership service."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.organization import Membership, Organization
from app.models.user import User


def create_organization(db: Session, owner: User, name: str, slug: str) -> Organization:
    org = Organization(name=name, slug=slug)
    db.add(org)
    db.flush()
    membership = Membership(user_id=owner.id, organization_id=org.id, role="owner")
    db.add(membership)
    db.commit()
    db.refresh(org)
    return org


def get_user_orgs(db: Session, user_id: int) -> list[Organization]:
    memberships = db.scalars(
        select(Membership).where(Membership.user_id == user_id)
    ).all()
    org_ids = [m.organization_id for m in memberships]
    return (
        list(db.scalars(select(Organization).where(Organization.id.in_(org_ids))))
        if org_ids
        else []
    )


def get_membership(db: Session, user_id: int, org_id: int) -> Membership | None:
    return db.scalar(
        select(Membership).where(
            Membership.user_id == user_id, Membership.organization_id == org_id
        )
    )


def has_permission(membership: Membership | None, required_roles: set[str]) -> bool:
    if membership is None:
        return False
    return membership.role in required_roles
