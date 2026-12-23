import pytest

from rpt_common.models import Entity


def test_trusted_creation_approval_is_only_for_new_entities():
    entity = Entity(name="Club", entity_type="club")
    entity.approve_for_trusted_creation()
    assert entity.approval_status == "approved"
    entity.id = 1
    with pytest.raises(ValueError):
        entity.approve_for_trusted_creation()
