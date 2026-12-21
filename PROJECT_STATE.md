# PolicyLens — AI-Powered Enterprise HR Policy Assistant

Read [instructions](AGENTS.md) and [tasks](TASKS.md). Follow section 39 for progress summaries. The owner approved Phases 0–2 for progression. Phase 3 extraction is verified and awaits approval before Phase 4.

The [library](README.md#fictional-asteron-library) contains ten synthetic policies and 40 pages. Frozen evaluation v1.0.0 (9767123) remains unchanged. Verify semantic independence independently before optimization. Keep held-out content closed. See [evaluation rules](EVALUATION.md).

The first implemented backend module is the Asteron PDF extractor (df79e1c). The [experiment](EXPERIMENT_LOG.md) compares native detection with row bands. Four unit and six integration tests passed. Recreate the ignored snapshot with the [Windows commands](README.md). The remaining architecture is proposed. No chunking, embedding, indexing, retrieval, generation or remote push. No Git remote configured. See [issues](KNOWN_ISSUES.md) and [decisions](DECISIONS.md).
