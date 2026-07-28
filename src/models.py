from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(
        String(120),
        unique=True,
        nullable=False,
    )
    password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    favorites: Mapped[list["Favorite"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )

    def serialize(self):
        return {
            "id": self.id,
            "email": self.email,
            "is_active": self.is_active,
        }


class People(db.Model):
    __tablename__ = "people"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    gender: Mapped[str | None] = mapped_column(String(50))
    birth_year: Mapped[str | None] = mapped_column(String(50))
    height: Mapped[str | None] = mapped_column(String(50))
    mass: Mapped[str | None] = mapped_column(String(50))
    hair_color: Mapped[str | None] = mapped_column(String(50))
    skin_color: Mapped[str | None] = mapped_column(String(50))
    eye_color: Mapped[str | None] = mapped_column(String(50))

    favorites: Mapped[list["Favorite"]] = relationship(
        back_populates="people",
    )

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "gender": self.gender,
            "birth_year": self.birth_year,
            "height": self.height,
            "mass": self.mass,
            "hair_color": self.hair_color,
            "skin_color": self.skin_color,
            "eye_color": self.eye_color,
        }


class Planet(db.Model):
    __tablename__ = "planet"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    climate: Mapped[str | None] = mapped_column(String(120))
    terrain: Mapped[str | None] = mapped_column(String(120))
    population: Mapped[str | None] = mapped_column(String(50))
    diameter: Mapped[str | None] = mapped_column(String(50))
    gravity: Mapped[str | None] = mapped_column(String(50))
    orbital_period: Mapped[str | None] = mapped_column(String(50))
    rotation_period: Mapped[str | None] = mapped_column(String(50))
    surface_water: Mapped[str | None] = mapped_column(String(50))

    favorites: Mapped[list["Favorite"]] = relationship(
        back_populates="planet",
    )

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "climate": self.climate,
            "terrain": self.terrain,
            "population": self.population,
            "diameter": self.diameter,
            "gravity": self.gravity,
            "orbital_period": self.orbital_period,
            "rotation_period": self.rotation_period,
            "surface_water": self.surface_water,
        }


class Favorite(db.Model):
    __tablename__ = "favorite"

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id"),
        nullable=False,
    )
    people_id: Mapped[int | None] = mapped_column(
        ForeignKey("people.id"),
        nullable=True,
    )
    planet_id: Mapped[int | None] = mapped_column(
        ForeignKey("planet.id"),
        nullable=True,
    )

    user: Mapped["User"] = relationship(back_populates="favorites")
    people: Mapped["People | None"] = relationship(
        back_populates="favorites",
    )
    planet: Mapped["Planet | None"] = relationship(
        back_populates="favorites",
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "people_id",
            name="unique_user_people_favorite",
        ),
        UniqueConstraint(
            "user_id",
            "planet_id",
            name="unique_user_planet_favorite",
        ),
        CheckConstraint(
            """
            (people_id IS NOT NULL AND planet_id IS NULL)
            OR
            (people_id IS NULL AND planet_id IS NOT NULL)
            """,
            name="favorite_has_one_target",
        ),
    )

    def serialize(self):
        if self.people is not None:
            return {
                "id": self.id,
                "type": "people",
                "item": self.people.serialize(),
            }

        return {
            "id": self.id,
            "type": "planet",
            "item": self.planet.serialize(),
        }