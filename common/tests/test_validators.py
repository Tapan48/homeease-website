import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile

from common.validators import MaxFileSizeValidator


def test_accepts_file_within_limit():
    MaxFileSizeValidator(1)(SimpleUploadedFile("ok.txt", b"x" * 1024))


def test_rejects_file_over_limit():
    big = SimpleUploadedFile("big.txt", b"x" * (1024 * 1024 + 1))

    with pytest.raises(ValidationError, match="under 1 MB"):
        MaxFileSizeValidator(1)(big)


def test_validators_with_same_limit_are_equal():
    assert MaxFileSizeValidator(5) == MaxFileSizeValidator(5)
    assert MaxFileSizeValidator(5) != MaxFileSizeValidator(10)
