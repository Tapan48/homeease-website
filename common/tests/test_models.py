from common.models import TimeStampedModel


def test_timestamped_model_is_abstract_with_auto_timestamps():
    meta = TimeStampedModel._meta

    assert meta.abstract
    assert meta.get_field("created_at").auto_now_add
    assert meta.get_field("updated_at").auto_now
