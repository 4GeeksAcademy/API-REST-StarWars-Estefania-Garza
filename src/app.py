"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, People, Planet, Favorite
#from models import Person

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)
CURRENT_USER_ID = 1

# Handle/serialize errors like a JSON object
@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints
@app.route('/')
def sitemap():
    return generate_sitemap(app)

@app.route('/people', methods=['GET'])
def get_all_people():
    people = db.session.execute(
        db.select(People).order_by(People.id)
    ).scalars().all()

    return jsonify([person.serialize() for person in people]), 200


@app.route('/people/<int:people_id>', methods=['GET'])
def get_one_person(people_id):
    person = db.session.get(People, people_id)

    if person is None:
        return jsonify({
            "message": "Personaje no encontrado"
        }), 404

    return jsonify(person.serialize()), 200


@app.route('/planets', methods=['GET'])
def get_all_planets():
    planets = db.session.execute(
        db.select(Planet).order_by(Planet.id)
    ).scalars().all()

    return jsonify([planet.serialize() for planet in planets]), 200


@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_one_planet(planet_id):
    planet = db.session.get(Planet, planet_id)

    if planet is None:
        return jsonify({
            "message": "Planeta no encontrado"
        }), 404

    return jsonify(planet.serialize()), 200

@app.route('/users', methods=['GET'])
def get_all_users():
    users = db.session.execute(
        db.select(User).order_by(User.id)
    ).scalars().all()

    return jsonify([user.serialize() for user in users]), 200


@app.route('/users/favorites', methods=['GET'])
def get_current_user_favorites():
    user = db.session.get(User, CURRENT_USER_ID)

    if user is None:
        return jsonify({
            "message": "Usuario actual no encontrado"
        }), 404

    return jsonify({
        "user_id": user.id,
        "favorites": [
            favorite.serialize()
            for favorite in user.favorites
        ]
    }), 200

@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    user = db.session.get(User, CURRENT_USER_ID)

    if user is None:
        return jsonify({
            "message": "Usuario actual no encontrado"
        }), 404

    planet = db.session.get(Planet, planet_id)

    if planet is None:
        return jsonify({
            "message": "Planeta no encontrado"
        }), 404

    existing_favorite = db.session.execute(
        db.select(Favorite).where(
            Favorite.user_id == CURRENT_USER_ID,
            Favorite.planet_id == planet_id
        )
    ).scalar_one_or_none()

    if existing_favorite is not None:
        return jsonify({
            "message": "El planeta ya está en favoritos"
        }), 409

    favorite = Favorite(
        user_id=CURRENT_USER_ID,
        planet_id=planet_id
    )

    db.session.add(favorite)
    db.session.commit()

    return jsonify({
        "message": "Planeta añadido a favoritos",
        "favorite": favorite.serialize()
    }), 201


@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_people(people_id):
    user = db.session.get(User, CURRENT_USER_ID)

    if user is None:
        return jsonify({
            "message": "Usuario actual no encontrado"
        }), 404

    person = db.session.get(People, people_id)

    if person is None:
        return jsonify({
            "message": "Personaje no encontrado"
        }), 404

    existing_favorite = db.session.execute(
        db.select(Favorite).where(
            Favorite.user_id == CURRENT_USER_ID,
            Favorite.people_id == people_id
        )
    ).scalar_one_or_none()

    if existing_favorite is not None:
        return jsonify({
            "message": "El personaje ya está en favoritos"
        }), 409

    favorite = Favorite(
        user_id=CURRENT_USER_ID,
        people_id=people_id
    )

    db.session.add(favorite)
    db.session.commit()

    return jsonify({
        "message": "Personaje añadido a favoritos",
        "favorite": favorite.serialize()
    }), 201

@app.route(
    '/favorite/planet/<int:planet_id>',
    methods=['DELETE']
)
def delete_favorite_planet(planet_id):
    favorite = db.session.execute(
        db.select(Favorite).where(
            Favorite.user_id == CURRENT_USER_ID,
            Favorite.planet_id == planet_id
        )
    ).scalar_one_or_none()

    if favorite is None:
        return jsonify({
            "message": "El planeta no está en favoritos"
        }), 404

    db.session.delete(favorite)
    db.session.commit()

    return jsonify({
        "message": "Planeta eliminado de favoritos"
    }), 200


@app.route(
    '/favorite/people/<int:people_id>',
    methods=['DELETE']
)
def delete_favorite_people(people_id):
    favorite = db.session.execute(
        db.select(Favorite).where(
            Favorite.user_id == CURRENT_USER_ID,
            Favorite.people_id == people_id
        )
    ).scalar_one_or_none()

    if favorite is None:
        return jsonify({
            "message": "El personaje no está en favoritos"
        }), 404

    db.session.delete(favorite)
    db.session.commit()

    return jsonify({
        "message": "Personaje eliminado de favoritos"
    }), 200

# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
