
"""Explicit local native engine access.

This interface resolves existing engines rather than
creating duplicate implementations.
"""

from .native_bindings import (
    resolve_native_module,
    resolve_native_definition,
)


class UCRNativeEngines:

    def reasoning(self, name):
        return resolve_native_module(
            "brody.reasoning." + name
        )

    def cognition(self, name):
        return resolve_native_module(
            "brody.cognition." + name
        )

    def memory(self, name):
        return resolve_native_module(
            "brody.memory." + name
        )

    def trees(self, name):
        return resolve_native_module(
            "brody.cognition.trees." + name
        )

    def context(self, name):
        return resolve_native_module(
            "brody.context." + name
        )

    def ir(self, name):
        return resolve_native_module(
            "brody.ir." + name
        )
