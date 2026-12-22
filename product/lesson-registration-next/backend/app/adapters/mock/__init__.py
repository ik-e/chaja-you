"""R05 mock adapters: in-memory, deterministic, no network. Chosen explicitly by composition, never implicitly."""
from app.adapters.mock.external import (FakeListing, FakePlatform, FakePlatformWorld, MockAccessProbe,
                                        MockExternalCommands, MockProfileStore, MockRemoteViewer,
                                        operations_claim_verifier)
from app.adapters.mock.services import MockGoogleProofVerifier, MockModelProvider, MockObjectStorage

__all__ = ["FakeListing", "FakePlatform", "FakePlatformWorld", "MockAccessProbe", "MockExternalCommands",
           "MockGoogleProofVerifier", "MockModelProvider", "MockObjectStorage", "MockProfileStore", "MockRemoteViewer",
           "operations_claim_verifier"]
