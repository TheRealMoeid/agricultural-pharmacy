"""Safety checks for the opt-in performance fixture command."""

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError


def test_performance_fixture_command_refuses_normal_development_settings():
    with pytest.raises(CommandError, match="only with config.settings.e2e"):
        call_command("prepare_performance_e2e")
