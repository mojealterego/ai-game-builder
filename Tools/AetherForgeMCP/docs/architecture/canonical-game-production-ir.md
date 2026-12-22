# Canonical Game Production IR 1.0.0

## Purpose and boundary

Canonical Game Production IR (IR) is the authoritative, engine-neutral representation of a game project. It is data, not generated Unity C#, Unreal C++, Godot GDScript, executable scripts, or a scene file copied from one engine. Engine-specific paths, class names, object handles, and serialized editor internals must stay inside the corresponding adapter.

The root document contains these collections:

| IR record | Responsibility |
|---|---|
| Project | Stable project identity, name, tags and project metadata |
| World | World partition, settings, scene membership and optional sector budget |
| Scene | Scene identity, world ownership, entity and graph membership |
| Entity | Gameplay object identity and component/asset membership |
| Component | Typed parameters, component schema version and asset dependencies |
| AssetRef | Engine-neutral URI, media type, content SHA-256 and license |
| Graph | Typed graph kind, nodes, typed ports, edges and start state |
| BuildProfile | Target engine/platform plus engine-neutral build settings |
| AgentTask | Required idempotency key, state, inputs, outputs and dependency graph |
| Provenance | Source, license, author, tool history and matching content digest |

All IDs are explicit and globally unique in a document. Relationship lists are reciprocal: a World lists its Scenes, a Scene lists its Entities and Graphs, and an Entity lists its Components. Asset and Provenance references must resolve. Provenance content SHA-256 must equal the referenced AssetRef digest.

## Narrative IR separation

A graph whose kind is `narrative` is a declarative narrative model. It consists of nodes, ports, edges, references and JSON configuration. Narrative decisions, dialogue, choice topology, conditions and state transitions are authored as IR records. The narrative model does not embed Unity MonoBehaviour source, Unreal Blueprint bytecode, Godot scripts, editor object references or engine-specific serialization.

An adapter may compile or materialize a validated narrative graph into its target engine, but that conversion is a separate operation with an explicit versioned mapping contract. Importing or validating IR never executes graph content. The runtime validates structural properties (unique start, reachable states, endings, typed connections, required ports and cycle policy); it does not claim SMT-level semantic proof of arbitrary condition expressions. State graphs require an explicit initial state; logic/data graphs without a designated start use all zero-indegree nodes as reachability roots. The graph field `cycle_policy` accepts `forbidden` or `allowed`; absent values default to `allowed` for `state` graphs and `forbidden` otherwise. This makes finite-state machines capable of representing loops while retaining an explicit acyclic default for narrative, logic and data graphs. A cyclic graph can be admitted only by a policy that explicitly allows it.

Canonical AssetRef URIs use lowercase `asset://`, `https://` or `ipfs://` with a non-empty ASCII authority. User credentials, query strings, fragments, whitespace/control characters and non-ASCII URI text are rejected. Store stable asset identifiers rather than signed URLs or embedded access tokens.

## Versioning and migrations

- Current project schema: `1.0.0`.
- Supported legacy input: `0.9.0`.
- New fields require a schema version change and an explicit migration.
- Unknown fields are rejected in the current schema to avoid silently discarding authored data.
- Migration is deterministic and idempotent. It upgrades the legacy `assets` and `narrative_graphs` collections, legacy scene `graph_id`, and graph edge endpoints/ports. It derives a stable `migrated:<sha256>` idempotency key for legacy AgentTask records that do not yet have one.
- Unsupported versions and ambiguous old/new field combinations fail closed.

The machine-readable contract is `schemas/game-production-ir-1.0.0.schema.json`. The runtime validator adds referential, reciprocal-membership, type, port, reachability, cycle, provenance and dependency invariants which a JSON Schema alone cannot establish.

## Canonical serialization

Canonical JSON is UTF-8, NFC-normalized, sorted by object key, compact, and rejects non-finite numbers, duplicate JSON keys, excessive nesting and oversized documents. Record array order is preserved as authored; the SHA-256 content hash therefore represents the exact ordered project model, while insertion order of object keys does not affect the hash.

```python
from aether_forge.production_ir import (
    canonical_sha256,
    deserialize_document,
    serialize_document,
    validate_document,
)

result = validate_document(document)
if not result["valid"]:
    raise ValueError(result["errors"])

canonical_text = serialize_document(document)
digest = canonical_sha256(document)
restored = deserialize_document(canonical_text)
assert canonical_sha256(restored) == digest
```

Limits in this release are 8 MiB per canonical document, 64 levels of JSON nesting, 200,000 JSON values and 50,000 records/items per collection. Typed Narrative IR configuration has its own 8 MiB, depth-64 and 100,000-value limits; the complete serialized NarrativeGraphIR is also capped at 8 MiB. Config and metadata are deeply immutable after construction.

## AEF-001 interoperability

`export_aef001_validation_payloads` projects canonical IR values into the existing validators' payloads for narrative graph integrity, world-sector budgets, Android performance profiles, asset preflight and provenance. Narrative export preserves both `graph_id` and `scene_id`, enabling a round-trip import without test-only IDs. `validate_aef001_compatibility` runs those validators and returns section-indexed validation errors. It raises `IRValidationError` when the source document itself is not valid canonical IR.

## AEF-001 import contract

`import_aef001_validation_payloads(base_document, payloads)` merges the five legacy validator payload groups into a valid, existing canonical IR skeleton. The base document must already declare target World, Scene, BuildProfile and AssetRef records. An imported Graph may update an existing `graph_id` or create a new Graph only when the payload includes an explicit `scene_id` that resolves to an existing Scene; the Scene's `graph_ids` list is updated in the same import. The narrative payload exports and carries both `graph_id` and `scene_id`; world-sector, Android profile and asset-preflight payloads carry their owning IDs. Provenance IDs are derived from canonical payload content using SHA-256, never randomness.

The importer refuses unknown sections, ambiguous/malformed payloads, unresolved ownership, mismatched asset hashes/licenses and invalid AEF-001 records. It never invents a World, Scene, Graph, BuildProfile or AssetRef to make an import pass. Narrative nodes are converted to declarative typed ports and edges; no engine code is introduced or executed. The importer validates the merged IR and reruns the AEF-001 validators before returning it.

## Engine mapping contracts

Mapping manifests are available for Unity, Unreal and Godot. They map canonical concepts to target concepts without changing the source IR:

- Unity: Entity → GameObject, Component → Component/MonoBehaviour, Scene → Scene.
- Unreal: Entity → Actor, Component → ActorComponent, Scene → Level/Map.
- Godot: Entity → Node, Component → Node property/script/Resource, Scene → PackedScene.

`build_engine_export_plan` returns a stable, read-only mapping manifest with `execution: not_performed`. It does not open an editor, modify a project, import assets, compile scripts, or build a game.

## Security and failure behavior

- No arbitrary Python objects, shell commands or engine code are accepted as JSON values.
- No engine-specific URI is accepted as a canonical AssetRef.
- Unsupported media types, hashes, IDs, parameter types, statuses, engine IDs and unresolved references are rejected. Narrative IR configuration rejects non-JSON values, non-finite numbers and Unicode-normalized key collisions.
- Every AgentTask requires a non-empty idempotency key; duplicate keys, task dependency cycles, graph cycles, duplicate ports/edges and incompatible port connections are rejected.
- Malformed structures return structured validation errors or a typed `IRValidationError`; validators must not mutate caller-owned documents.
- JSON input parsing rejects duplicate object keys and non-standard `NaN`/infinity constants.

## Public module API

`aether_forge.production_ir` exposes:

- `validate_document`, `canonical_json`, `canonical_sha256`
- `serialize_document`, `parse_document_json`, `deserialize_document`
- `migrate_document`, `IRValidationError`
- `export_aef001_validation_payloads`, `import_aef001_validation_payloads`, `validate_aef001_compatibility`
- `get_engine_mapping_contract`, `build_engine_export_plan`

The module uses only the Python standard library and the existing pure AEF-001 domain validators.
