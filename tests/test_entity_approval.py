import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from rpt_common.migrate import upgrade
from rpt_common.models import Entity


def test_trusted_creation_approval_is_only_for_new_entities():
    entity = Entity(name="Club", entity_type="club")
    entity.approve_for_trusted_creation()
    assert entity.approval_status == "approved"
    entity.id = 1
    with pytest.raises(ValueError):
        entity.approve_for_trusted_creation()


def test_existing_entity_is_pending_after_migration(tmp_path):
    url = f"sqlite:///{tmp_path / 'upgrade.db'}"
    upgrade(url, "0002_shared_entities")
    engine = create_engine(url)
    with engine.begin() as connection:
        connection.execute(
            text("INSERT INTO entities (name, entity_type) VALUES ('Existing club', 'club')")
        )
    upgrade(url)
    with Session(engine) as session:
        assert session.get(Entity, 1).approval_status == "pending"
    engine.dispose()


def test_approval_status_persists_and_database_rejects_invalid_status(tmp_path):
    url = f"sqlite:///{tmp_path / 'approval.db'}"
    upgrade(url)
    engine = create_engine(url)
    normal = Entity(name="Normal club", entity_type="club")
    trusted = Entity(name="Trusted club", entity_type="club")
    trusted.approve_for_trusted_creation()
    with Session(engine) as session, session.begin():
        session.add_all([normal, trusted])
        session.flush()
        normal_id, trusted_id = normal.id, trusted.id
    with Session(engine) as session:
        assert session.get(Entity, normal_id).approval_status == "pending"
        assert session.get(Entity, trusted_id).approval_status == "approved"
    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.execute(
            text("UPDATE entities SET approval_status = 'invalid' WHERE id = :id"),
            {"id": normal_id},
        )
    engine.dispose()
