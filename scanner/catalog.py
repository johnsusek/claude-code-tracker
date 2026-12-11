"""How the tracker names and groups items: categories by kind, groups within a category, and feature sections."""

from fnmatch import fnmatchcase

CATEGORIES = {
  "tag": "XML tags",
  "tool": "Tools",
  "record": "JSONL record types",
  "attachment": "Attachment types",
  "system": "System subtypes",
  "origin": "Origin kinds",
  "origin-key": "Origin keys",
  "turn-origin": "Turn origins",
  "denial": "Denial kinds",
  "field": "Line fields",
  "control": "Control requests",
  "init": "Initialize fields",
  "task-status": "Task statuses",
  "message": "Message types",
  "hook": "Hook events",
}

TAG_GROUPS = {
  "Agents": ("agent-", "agent_", "agents_", "coordinator-", "subagent_"),
  "Artifacts": ("artifact-", "antArtifact", "cowritten-artifact-"),
  "Editor and selections": ("ide_", "selected-", "selected_", "element_"),
  "Files": ("file_", "message-files-"),
  "Git and code review": ("github-", "github_", "pr-", "pr_", "review-", "review_", "remote-review", "worktree"),
  "MCP resources": ("mcp-",),
  "Memory": ("memory_", "cc-memory", "user-memory-"),
  "Projects": ("project-", "project_"),
  "Sessions": ("session-", "side-sessions-", "cross-session-", "cloud-session-"),
  "Shell and commands": ("bash-", "command-", "local-command-"),
  "System messages": ("system-",),
  "Tasks": ("task-", "task_"),
  "Tool calls": ("tool-", "tool_"),
  "User input": ("user-", "user_"),
}

TOOL_GROUPS = {
  "Claude_Code_iOS_Simulator": "Claude Code iOS Simulator",
  "ccd_connectors": "Connectors",
  "ccd_directory": "Project Folders",
  "ccd_host": "Desktop Host",
  "ccd_pr": "Pull Requests",
  "ccd_session": "Sessions",
  "ccd_session_mgmt": "Session Management",
  "ccd_settings": "Settings",
  "ccd_sidebar": "Sidebar",
  "ccd_turn": "Plans and Turns",
  "ccd_view": "Views",
  "ccd_window": "Windows",
  "claude-in-chrome": "Claude in Chrome",
  "claude_ai": "Claude AI",
  "hearthbot": "Hearth Bot",
  "mcp-registry": "MCP Registry",
  "plugin_claude-science_code": "Claude Science",
  "plugin_documents_Documents": "Documents",
  "session_info": "Session History",
  "slackbot": "Slack Bot",
  "teamsbot": "Teams Bot",
  "terminal": "Integrated Terminal",
  "visualize": "Visualizations",
  "webagent": "Web Agent",
}

INTEGRATIONS = {
  "Claude AI", "Claude Code Android Emulator", "Claude Code Remote", "Claude Device", "Claude in Chrome",
  "Cowork", "Cowork Onboarding", "Hearth Bot", "Remote Devices", "Slack Bot", "Teams Bot", "Web Agent",
}


DIRECTIONS = {"toCLI": "Control requests: host to CLI", "toHost": "Control requests: CLI to host", None: "Control requests: direction unknown"}


def group(prefix, name, direction=None):
  if prefix == "control":
    return DIRECTIONS[direction]

  if prefix == "tag":
    return next((group for group, prefixes in TAG_GROUPS.items() if name.startswith(prefixes)), "Other XML tags")

  if prefix != "tool":
    return CATEGORIES.get(prefix)

  if not name.startswith("mcp__"):
    return "Built-in tools"

  server = name.removeprefix("mcp__").partition("__")[0]
  return TOOL_GROUPS.get(server) or server.replace("-", " ").replace("_", " ").title()

def category(item, direction=None):
  """The item's category and its group inside that category."""
  prefix, name = item.split(":", 1)
  found = group(prefix, name, direction)

  if name.startswith("mcp__"):
    return ("Integrations" if found in INTEGRATIONS else "MCP tools"), found

  return ("Built-in tools" if prefix == "tool" else CATEGORIES[prefix]), found


# The first section with a matching pattern wins.
SECTIONS = {
  "Sessions": (
    "tool:mcp__ccd_session_mgmt__*", "tool:mcp__session_info__*", "tool:mcp__ccd_window__*", "tool:mcp__ccd_session__mark_chapter",
    "control:rename_session", "control:generate_session_title", "control:claim_session", "control:rewind_files",
    "system:session_*", "record:ai-title", "record:custom-title", "record:last-prompt", "record:derived-from",
    "field:customTitle", "field:lastPrompt", "message:conversation_reset", "tag:fork-*",
    "control:end_session", "control:export_conversation", "control:get_status", "control:terminated", "tag:previous-conversation", "tag:earlier_message", "tag:read_divider", "system:read_divider", "control:comparison_fork",
    "tool:TimeMachine",
  ),
  "Sidebar": ("tool:mcp__ccd_sidebar__*",),
  "Composer": (
    "attachment:queued_command", "attachment:file", "attachment:pdf_reference", "attachment:directory", "attachment:unknown_command_fallback",
    "control:file_suggestions", "control:prompt_draft_activity", "control:update_queued_message", "control:cancel_async_message",
    "control:set_prompt_suggestions_paused", "control:interrupt", "message:prompt_suggestion", "init:promptSuggestions",
    "init:rapidFollowupPreempt", "system:turn_preempted", "tag:pasted_content", "origin:composer", "origin:suggestion",
    "control:dictate", "tag:piped_input", "tag:voice-call-talk", "tag:user-message", "tag:user-prompt-submit-hook", "tag:user-instruction", "tag:non-user-message", "tag:uploaded_files", "system:file_attachments_missing", "tag:message-files-*", "tag:page_question", "tag:selected_text", "tag:terminal-selection",
    "control:set_proactive",
  ),
  "Models and usage": (
    "control:set_model", "control:list_models", "control:set_max_thinking_tokens", "control:get_usage", "control:get_context_usage",
    "control:get_session_cost", "message:rate_limit_event", "message:auth_status", "system:model_*", "system:per_turn_effort_changed",
    "system:thinking_tokens", "system:api_*", "system:compact_boundary", "field:compactMetadata", "field:isCompactSummary",
    "control:*spend_tags",
  ),
  "Approvals, plans and questions": (
    "control:can_use_tool", "control:set_permission_mode", "control:list_permission_rules", "control:elicitation", "control:request_user_dialog",
    "denial:*", "tool:EnterPlanMode", "tool:ExitPlanMode", "tool:AskUserQuestion", "tool:mcp__ccd_turn__update_plan", "tool:mcp__secrets__*",
    "record:mode", "record:permission-mode", "system:permission_*", "system:late_allow_not_run", "system:elicitation_complete",
    "init:workspaceTrust", "init:supportedDialogKinds", "tag:sandbox_violations", "field:toolDenialKind",
    "attachment:plan_mode*", "attachment:auto_mode*", "attachment:command_permissions", "tag:cc_automode*", "control:get_sandbox_dialog", "control:set_mcp_permission_mode_override", "control:get_plan", "tag:user_allow_rules_to_replace", "tag:untrusted_*", "tool:mcp__elicit__*", "tag:ultraplan",
    "tool:MultipleChoiceQuestion",
    "init:askWhen*",
  ),
  "Tool calls": (
    "tool:Bash", "tool:Read", "tool:Edit", "tool:MultiEdit", "tool:Write", "tool:NotebookEdit", "tool:Glob", "tool:Grep", "tool:WebFetch",
    "tool:WebSearch", "tool:ToolSearch", "tool:StructuredOutput", "tool:TodoWrite", "tool:ReportFindings", "tool:SendUserFile",
    "tool:mcp__ccd_turn__wrap_up", "tag:bash-*", "tag:output", "tag:persisted-output", "tag:truncated-output", "tag:interrupted-output",
    "tag:tool_use_error", "field:toolUseResult",
    "tool:bash", "tag:tool-call", "tag:tool-result", "tag:tool-use-id", "tag:tool_uses", "tag:exit_code", "tag:repl-output", "tag:partial-response", "tag:fetched-web-content", "tag:output-file", "system:files_persisted", "system:file_snapshot", "tag:file_content", "tag:file_path", "tag:file_uuid", "tag:new_lines", "tag:inPlace", "tag:previous-body", "tag:cell_type", "tag:search_tree", "attachment:edited_text_file", "attachment:read_truncation_notice", "attachment:compact_file_reference",
    "tool:FileMultiEdit", "tool:REPL",
    "tag:new-body", "tag:path_as_json_string", "tag:tool_result_safety",
  ),
  "Slash commands": ("tag:command-*", "tag:local-command-*", "system:local_command*", "system:commands_changed"),
  "Subagents and tasks": (
    "tool:Agent", "tool:Task*", "tool:SubagentHandback", "tool:Monitor", "tool:Workflow", "tool:mcp__ccd_session__dismiss_task",
    "control:background_tasks", "control:stop_task", "control:get_task_output", "control:start_shell_task", "task-status:*",
    "system:task_*", "system:background_tasks_changed", "system:agents_killed", "tag:task-*", "tag:task_id", "tag:result", "tag:summary",
    "tag:status", "tag:usage", "tag:duration_ms", "tag:tools-used-before-summary", "origin-key:handback*", "init:perTaskStopAffordance",
    "init:agentProgressSummaries", "field:isSidechain", "origin:task-notification", "turn-origin:task_notification",
    "tag:agent_count", "tag:agents_*", "tag:subagent_*", "tag:coordinator-*", "tag:run-summary", "attachment:task_*", "tag:failures", "tag:reason", "tag:note",
    "tag:retrieval_status",
    "tool:AgentOutput", "tool:BashOutput", "tool:KillShell", "tool:*Polling",
  ),
  "Coordinating sessions": (
    "tool:SendMessage", "tool:ListAgents", "tool:mcp__ccd_session__*", "tag:agent-message", "tag:cross-session-message",
    "tag:session-*", "tag:side-sessions-event", "origin:peer", "turn-origin:peer", "origin-key:senderTaskId",
    "control:decide_held_peer_message", "control:set_peer_delivery", "control:set_has_subscribers", "control:set_message_waiting", "control:side_question", "system:peer_message_hold", "system:inherited_asks_settled", "tag:teammate-message", "tag:side_chat_history", "tag:aside_instructions", "tag:forwarded_*",
    "tag:reply-to",
  ),
  "Scheduling and notifications": (
    "tool:Cron*", "tool:ScheduleWakeup", "tool:PushNotification", "tool:ReadNotifications", "tag:scheduled-task", "tag:tick", "tag:wake",
    "tag:event", "system:scheduled_task_fire", "system:notification", "system:away_summary", "system:post_turn_summary",
    "turn-origin:scheduled", "origin:auto-continuation", "turn-origin:auto_continuation",
    "tool:mcp__scheduled-tasks__*", "tag:routine*", "tool:RemoteTrigger",
  ),
  "Browser": ("tool:mcp__Claude_Browser__*", "tool:mcp__Claude_Preview__*", "tool:mcp__claude-in-chrome__*", "control:*chrome*", "tool:OfferChromeSetup", "tag:browser_surfaces", "tag:credential_autofill"),
  "Computer use": ("tool:mcp__computer-use__*", "tool:mcp__claude-device__*", "tag:cu_window_hints", "tag:installed-apps", "tag:ax-summary", "tag:watch-record-demonstration"),
  "Terminal and panes": ("tool:mcp__terminal__*", "tool:mcp__ccd_view__*", "tool:mcp__ccd_host__*"),
  "Git and worktrees": (
    "tool:EnterWorktree", "tool:ExitWorktree", "tag:worktree*", "record:worktree-state", "record:pr-link", "field:gitBranch",
    "system:vcs_state_changed", "init:additionalDirectories",
    "tool:mcp__ccd_pr__*", "tag:pr-*", "tag:pr_*", "tag:review-*", "tag:review_*", "tag:remote-review*", "tag:claudeai_review_comments", "tag:github_issue", "tag:github-webhook-activity", "tag:ci-monitor-event", "tag:commit_analysis", "tag:function_analysis", "tag:code-stats", "system:code_change_published", "control:get_workspace_diff", "control:register_repo_root", "tag:comment-anchor-context", "tag:new-diagnostics", "tag:diagnostics",
  ),
  "MCP and connectors": (
    "control:mcp_*", "control:reload_connectors", "control:channel_enable", "tool:ListMcpResourcesTool", "tool:ReadMcpResource*",
    "tool:RefreshMcpTools", "tool:mcp__ccd_connectors__*", "tag:mcp-resource", "init:sdkMcpServer*", "field:mcpMeta",
    "tool:mcp__mcp-registry__*", "tool:mcp__plugins__search_connectors", "tag:mcp-*", "attachment:mcp_instructions_delta", "tag:x-connector", "tag:connected_office_files", "tag:sync_sources", "tag:knowledge_source",
    "tool:*McpResource",
  ),
  "Skills, hooks and plugins": (
    "tool:Skill", "tag:forked-skill-launch", "control:reload_skills", "control:reload_plugins", "control:reload_output_styles",
    "control:hook_callback", "control:get_hooks_listing", "init:hooks", "hook:*", "system:hook_*", "system:stop_hook_summary",
    "system:plugin_install", "attachment:hook_*", "origin:plugin",
    "tool:mcp__plugins__*", "tool:mcp__skills__*", "tool:ProposeSkills", "tag:available_skills", "tag:skill-format", "attachment:invoked_skills", "attachment:skill_listing", "control:get_skills_dialog", "tag:post-tool-use-hook", "control:register_device_hooks", "control:upload_device_hook_template", "tool:mcp__plugin_*",
  ),
  "Memory and settings": (
    "attachment:nested_memory", "system:memory_*", "control:get_memory_dialog", "system:instruction_size_warning", "init:appendSystemPrompt",
    "control:apply_flag_settings", "control:get_settings", "control:update_settings", "tag:system-reminder",
    "tool:mcp__memory__*", "tool:mcp__ccd_settings__*", "tag:memory_*", "tag:cc-memory", "tag:user-memory-input", "tag:user_memory_snapshot", "tag:claude_md", "tag:project_instructions", "tag:custom_instructions", "tag:user_preferences", "tag:user_role", "tag:guidance-loaded", "control:set_color", "attachment:output_style*", "attachment:model", "attachment:ultra_effort_*", "attachment:instructions",
    "tool:Config",
  ),
  "Artifacts and widgets": ("tool:Artifact", "tool:ArtifactData", "tool:mcp__visualize__*", "tool:ArtifactComments", "tool:ClaudeDesign", "tool:mcp__claude-artifacts__*", "tool:mcp__cowork__*", "tool:mcp__cowork-onboarding__*", "tool:ShowOnboardingRolePicker", "tag:artifact-*", "tag:antArtifact", "tag:cowritten-artifact-*", "tag:widget_context_hint", "tag:x-*", "tag:dc-import", "tag:sc-helmet", "tag:column"),
  "Mods": ("control:ui_*", "system:ui_*"),
  "Projects and folders": (
    "tool:mcp__ccd_directory__*", "tool:Projects", "tag:project_*", "tag:project-activity", "tag:recent-project-folders",
    "tag:user-selected-folders", "tag:scratch_directory_path", "control:set_cwd", "control:list_directory", "control:read_file",
    "control:seed_read_state", "system:shell_cwd", "tag:owner_message_attachments", "tag:standing_owner_message",
  ),
  "Simulators and previews": (
    "tool:mcp__Claude_Code_Android_Emulator__*", "tool:mcp__Claude_Code_iOS_Simulator__*", "tag:simulator_tools", "tag:mobile-simulator-selected-element",
    "tag:preview-annotation-context", "tag:responsive-mode", "tag:launch-selected-element", "tag:element_*", "tag:selected-*", "tag:no-element",
    "tag:surrounding_context", "tag:ide_*", "tag:ide-*",
  ),
  "Remote, cloud and sign-in": (
    "control:remote_*", "control:*cloud*", "system:cloud_*", "tool:mcp__remote-devices__*", "tool:mcp__claude-code-remote__*", "tool:mcp__workspace__*",
    "tag:remote-*", "tag:cloud-*", "control:*auth*", "control:get_binary_version", "control:turn_handoff", "system:turn_handoff_available",
    "system:upgrade_relay_marker", "system:mirror_error", "system:worker_shutting_down", "system:dev_intent", "control:log_host_events",
    "control:set_host_prompt_open", "attachment:remote_session_change", "attachment:credential_org", "control:ultrareview_launch",
    "system:bridge_metadata",
  ),
  "Bots and channels": (
    "tool:mcp__hearthbot__*", "tool:mcp__slackbot__*", "tool:mcp__teamsbot__*", "tool:mcp__webagent__*", "tool:mcp__conversation__*",
    "tag:slack-*", "tag:slack_*", "tag:thread_activity", "tag:channel*", "tag:webhook-payload", "tag:fabled-glacier-event",
  ),
  "Feedback and onboarding": (
    "control:message_rated", "control:submit_*", "system:feedback_draft_queued", "tag:survey_results*", "tool:SendFeedback", "tool:ProposeGoal",
    "tag:claude_restart_nudge", "tag:medical_guidance", "tool:mcp__claude_ai__*", "tag:application_details", "tag:request_evaluation_checklist",
    "tag:when_to_verify", "tag:invoke_with", "tag:recovery", "tag:system-note",
  ),
  "Model context": (
    "attachment:*", "tag:ctx_window", "tag:claude_behavior", "tag:turn_so_far", "tag:total_tokens", "tag:subagent_tokens", "system:thinking",
  ),
  "Protocol": (
    "field:*", "record:*", "message:*", "origin-key:*", "origin:*", "turn-origin:*", "init:*", "control:initialize", "system:init",
    "system:informational", "system:status", "system:turn_duration",
    "system:control_request_progress",
  ),
}


def section(item):
  return next((name for name, patterns in SECTIONS.items() if any(fnmatchcase(item, pattern) for pattern in patterns)), "Unsorted")
