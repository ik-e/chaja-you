# Next implementation environment

Preparation only; no product feature, external execution or deployment authorization.
Design authority: [implementation baseline](../../docs/design/api/IMPLEMENTATION-BASELINE.json) at 218650dd6c2242f0d423bac1429d3e5009f2a7ac. Legacy product is optional reference only.
Existing AGENTS, TASK, branch/PR and ENV-01–03 rules remain applicable except obsolete paths, ownership and design references. New environment uses independent locks and CI. R03 owns backend composition and shared dependencies; R05 owns adapters and database; R04 owns frontend and independent verification; R01 owns infrastructure, monitoring, integration and system verification. R02 is not a blocking dependency.

Readiness: independent install, mock backend boot, adapter tests, web build, database initialization, compose isolation, dedicated CI. All initially NOT_RUN. Detailed implementation and tests belong to owner plans. Remote browser process boundary and exact deployment resources remain open.
