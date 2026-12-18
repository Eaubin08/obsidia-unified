# Obsidia X-108 — Operator Demo Guide (F39)

**Mode:** READONLY · KX108_ONLY · emits_act=false  
**Validated chain:** F32 → F33 → F34 → F34B → F35 → F36 → F36B → F37 → F38  
**Date:** 2026-05-29

> This guide is for operators and auditors who want to run or inspect the Brody
> runtime advisory surfaces. All surfaces are **read-only advisory** — Brody never
> decides, never executes, never mutates. KX108_ONLY holds all decision authority.

---

## Quick Start

### 1 — Start the local API server

```powershell
cd "C:\Users\User\Desktop\obsidia-engine-proof-core\obsidia-x108-proofs_REMOTE_A5F21C6B"

python -m uvicorn apps.obsidia_api.main:app --host 127.0.0.1 --port 8011
```

Server ready when you see: `Uvicorn running on http://127.0.0.1:8011`

### 2 — Verify all routes are live

```powershell
# Health check
Invoke-WebRequest "http://127.0.0.1:8011/" -UseBasicParsing

# Operator panel (browser-ready HTML)
Start-Process "http://127.0.0.1:8011/api/periphery/operator/runtime-panel.html"

# OpenAPI docs
Start-Process "http://127.0.0.1:8011/docs"
```

### 3 — Run the full smoke suite

```powershell
# Multi-domain (4 scenarios, direct — no server needed)
python scripts\smoke_f37_multi_domain_user_scenarios_readonly.py

# Multi-domain live (requires server on 8011)
python scripts\smoke_f38_multi_domain_live_uvicorn_api.py

# Single user scenario live (requires server on 8011)
python scripts\smoke_f36b_true_live_uvicorn_user_scenario.py
```

---

## Available API Calls

### Inspect the runtime (7 surfaces)

```powershell
$body = @{ domain = "bank"; sigma_payload = @{ balance = 10000 } } | ConvertTo-Json
Invoke-WebRequest "http://127.0.0.1:8011/api/periphery/brody-runtime/f33/integration-packet" `
  -Method POST -Body $body -ContentType "application/json" -UseBasicParsing |
  Select-Object -ExpandProperty Content | ConvertFrom-Json |
  Select-Object entrypoint_id, integration_status, surfaces_ready, decision_authority
```

Expected: `integration_status=READY_READONLY · surfaces_ready=7 · decision_authority=KX108_ONLY`

### Run a bank scenario

```powershell
$body = @{
  user_input = "Je veux analyser une transaction bancaire avant paiement."
  domain = "bank"
  sigma_payload = @{ balance = 10000.0; transactions = @(@{ amount = 100.0; type = "debit" }) }
} | ConvertTo-Json -Depth 5

Invoke-WebRequest "http://127.0.0.1:8011/api/periphery/brody-runtime/f36/user-scenario" `
  -Method POST -Body $body -ContentType "application/json" -UseBasicParsing |
  Select-Object -ExpandProperty Content | ConvertFrom-Json |
  Select-Object scenario_id, mode, decision_authority,
    @{N="can_decide";E={$_.controlled_response.can_decide}},
    @{N="can_execute";E={$_.controlled_response.can_execute}}
```

### Run all 4 domains at once

```powershell
Invoke-WebRequest "http://127.0.0.1:8011/api/periphery/brody-runtime/f38/multi-domain-scenarios" `
  -Method POST -Body "{}" -ContentType "application/json" -UseBasicParsing |
  Select-Object -ExpandProperty Content | ConvertFrom-Json |
  Select-Object packet_id, global_status, scenario_count, decision_authority, all_mutations_false
```

Expected: `global_status=READY_READONLY · scenario_count=4 · all_mutations_false=True`

---

## Boundary Contract

Every response in the F32→F38 chain enforces:

| Flag | Value | Meaning |
|------|-------|---------|
| `decision_authority` | `KX108_ONLY` | Only the X-108 kernel decides |
| `allowed_to_decide` | `false` | Brody cannot decide |
| `emits_act` | `false` | No ACT emitted |
| `emits_verdict` | `false` | No verdict emitted |
| `kernel_mutation` | `false` | Kernel unchanged |
| `x108_mutation` | `false` | X-108 state unchanged |
| `neo4j_write` | `false` | No graph write |
| `memory_write` | `false` | No memory write |
| `runtime_execute` | `false` | No execution |

---

## Run the Full Test Suite

```powershell
python -m pytest `
  tests\api\test_f38_multi_domain_live_api_route_readonly.py `
  tests\api\test_f37_multi_domain_user_scenarios_readonly.py `
  tests\api\test_f36_user_scenario_brody_workbench_controlled_response.py `
  tests\api\test_f35_1_operator_demo_workbench_surfaces.py `
  tests\api\test_f34_live_route_contract_readonly.py `
  tests\api\test_f33_brody_runtime_entrypoint_readonly.py `
  tests\api\test_f32_brody_full_runtime_integration_readonly_packet.py `
  tests\api\test_f29_1_neo4j_manual_write_surface_guard.py `
  -v
```

**Expected: 103/103 PASS**

---

## Audit Trail

All proofs are in `docs/runtime/`. Key live-server proofs:

| File | Source | Chain |
|------|--------|-------|
| `F34B_LIVE_UVICORN_ROUTE_PROOF_20260529_044331.json` | `REAL_BACKEND` (port 9010) | F33 route |
| `F36B_TRUE_LIVE_UVICORN_USER_SCENARIO_PROOF_20260529_034044.json` | `LIVE_SERVER_8011` | F36 route |
| `F38_MULTI_DOMAIN_LIVE_UVICORN_PROOF_20260529_040328.json` | `LIVE_SERVER_8011` | F38 route |

Full index: `docs/runtime/OBSIDIA_F39_OPERATOR_DEMO_PACK_INDEX_20260529_060816.json`

---

*Generated by F39 Operator Demo Pack Consolidation · READONLY · KX108_ONLY*
