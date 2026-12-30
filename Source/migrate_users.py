from sqlalchemy import text
from Source import create_app
from Source.extensions import db
from Source.db_models import UserDB

app = create_app()
with app.app_context():
    default_user = UserDB.query.order_by(UserDB.id).first()
    if not default_user:
        raise RuntimeError("Register at least one user account before running migration!")

    uid = default_user.id
    for table in ("transactions", "budgets"):
        db.session.execute(text(f"ALTER TABLE {table} ADD COLUMN user_id INT NULL"))
        db.session.execute(text(f"UPDATE {table} SET user_id = :uid WHERE user_id IS NULL"), {"uid": uid})
        db.session.execute(text(f"ALTER TABLE {table} MODIFY user_id INT NOT NULL"))
        db.session.execute(text(
            f"ALTER TABLE {table} ADD CONSTRAINT fk_{table}_user "
            f"FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE"
        ))
    db.session.commit()
    print(f"Assigned existing records to '{default_user.username}' (id={uid}).")
