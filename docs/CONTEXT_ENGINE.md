# Context Engine

The context engine compiles source-linked evidence and assertions under tenant and access-label scope.
Records distinguish valid time from recorded time and preserve source evidence spans. Retrieval uses
bounded, deterministic ranking and a token budget in the current implementation.

Applications must apply policy decisions for sensitive evidence. OrgWeft's access-label filtering is
not a substitute for a complete authorization system.
