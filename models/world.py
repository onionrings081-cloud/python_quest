from . import db


class World(db.Model):
    __tablename__ = "worlds"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    topic = db.Column(db.String(50), nullable=False)  # e.g. "variables", "loops"
    order_index = db.Column(db.Integer, default=0)
    icon = db.Column(db.String(50), default="map")
    boss_name = db.Column(db.String(100))
    boss_description = db.Column(db.Text)
    boss_xp_reward = db.Column(db.Integer, default=500)
    boss_coin_reward = db.Column(db.Integer, default=200)
    is_published = db.Column(db.Boolean, default=True)

    # When True, this world is presented as a linear sequence of Missions
    # (read a lesson -> take that lesson's quiz -> unlock the next mission)
    # instead of the legacy flat lists of lessons/quizzes/challenges.
    # Coding challenges / the final boss stay hidden until the world's
    # missions are finished.
    mission_mode = db.Column(db.Boolean, default=False)

    lessons = db.relationship(
        "Lesson", backref="world", cascade="all, delete-orphan",
        order_by="Lesson.order_index",
    )
    quizzes = db.relationship("Quiz", backref="world", cascade="all, delete-orphan")
    challenges = db.relationship(
        "Challenge", backref="world", cascade="all, delete-orphan",
        order_by="Challenge.order_index",
    )

    def __repr__(self):
        return f"<World {self.name}>"
