/* ─────────────────────────────────────────────────────────────────────
   TypeScript interfaces matching the backend API schemas exactly.
   Every field mirrors a Pydantic model in ai_agent/api/schemas/.
   ───────────────────────────────────────────────────────────────────── */

/* ── Users ───────────────────────────────────────────────────────── */

export interface User {
    id: number;
    email: string;
    full_name: string;
    is_active: boolean;
    is_superuser: boolean;
    created_at: string;
    updated_at: string;
}

export interface LoginResponse {
    token: string;
    user: User;
}

export interface RegisterRequest {
    email: string;
    password: string;
    full_name: string;
}

export interface LoginRequest {
    email: string;
    password: string;
}

/* ── Agents ──────────────────────────────────────────────────────── */

export interface Agent {
    id: string;
    name: string;
    description: string;
    owner_id: number;
    is_active: boolean;
    vector_store_name: string;
    created_at: string;
    updated_at: string;
}

export interface AgentSettings {
    id: number | null;
    agent_id: string;
    llm_provider: string;
    llm_model: string;
    llm_temperature: number;
    llm_max_tokens: number;
    llm_system_prompt: string;
    llm_json_prompt: boolean;
    preserve_memory: boolean;
    allow_websearch: boolean;
    vector_db_type: string;
    vector_chunk_size: number;
    vector_chunk_overlap: number;
    vector_embedding_model: string;
    vector_max_chunks: number;
    vector_similarity_threshold: number;
    has_data_store: boolean;
    created_at: string;
    updated_at: string;
}

export interface AgentWithSettings {
    agent: Agent;
    settings: AgentSettings;
}

export interface CreateAgentRequest {
    name: string;
    description?: string;
    create_data_store?: boolean;
    llm_provider?: string;
    llm_model?: string;
    system_prompt?: string;
}

export interface UpdateAgentRequest {
    name?: string;
    description?: string;
}

export interface UpdateAgentSettingsRequest {
    llm_provider?: string;
    llm_model?: string;
    llm_temperature?: number;
    llm_max_tokens?: number;
    llm_system_prompt?: string;
    llm_json_prompt?: boolean;
    preserve_memory?: boolean;
    allow_websearch?: boolean;
    vector_chunk_size?: number;
    vector_chunk_overlap?: number;
    vector_max_chunks?: number;
    vector_similarity_threshold?: number;
}

export interface LLMProviderInfo {
    provider: string;
    models: string[];
}

export interface LLMProvidersResponse {
    providers: LLMProviderInfo[];
}

/* ── Sessions ────────────────────────────────────────────────────── */

export interface Session {
    id: number;
    user_id: number;
    agent_id: string;
    session_id: string;
    title: string;
    status: string;
    created_at: string;
    updated_at: string;
}

export interface SessionListResponse {
    sessions: Session[];
    next_cursor: string | null;
}

export interface CreateSessionRequest {
    agent_id: string;
    title?: string;
}

/* ── Messages ────────────────────────────────────────────────────── */

export interface Message {
    id: number;
    session_id: number;
    agent_id: string | null;
    conversation_id: string;
    role: "user" | "assistant" | "system";
    prompt: string | null;
    content: string;
    counter: number;
    created_at: string;
    rag_used?: boolean;
    rag_sources?: RagSource[];
}

export interface RagSource {
    document_id: number | null;
    source: string | null;
    chunk_index: number | null;
    score: number | null;
    snippet: string | null;
}

export interface ConversationResponse {
    messages: Message[];
    next_cursor: string | null;
}

export interface SendMessageRequest {
    session_id: string;
    conversation_id: string;
    message: string;
}

export interface SubmitFeedbackRequest {
    message_id: number;
    is_positive: boolean;
}

export interface Feedback {
    id: number;
    user_id: number;
    message_id: number;
    is_positive: boolean;
    created_at: string;
}

/* ── Documents ───────────────────────────────────────────────────── */

export interface Document {
    id: number;
    user_id: number;
    agent_id: string;
    file_name: string;
    description: string;
    file_path: string;
    file_size: number;
    mime_type: string;
    vectorization_status?: string;
    created_at: string;
    updated_at: string;
}

export interface DocumentListResponse {
    documents: Document[];
}

/* ── Stats ────────────────────────────────────────────────────────── */

export interface DashboardStats {
    total_agents: number;
    total_sessions: number;
    total_messages: number;
    total_documents: number;
    active_agents: number;
    active_sessions: number;
}

export interface RecentActivity {
    activity_type: string;
    description: string;
    entity_id: string;
    created_at: string;
}

export interface RecentActivitiesResponse {
    activities: RecentActivity[];
}

/* ── API Error ────────────────────────────────────────────────────── */

export interface ApiError {
    code: string;
    message: string;
}

export interface ApiErrorResponse {
    error: ApiError;
}

/* ── MCP (Model Context Protocol) ────────────────────────────────── */

export interface MCPConnectRequest {
    server_url: string;
    tenant_id?: string | null;
    headers?: Record<string, string> | null;
}

export interface MCPConnectResponse {
    success: boolean;
    message: string;
    server_url: string;
}

export interface MCPConnectionStatusResponse {
    connected: boolean;
    message: string;
}

export interface MCPDisconnectResponse {
    success: boolean;
    message: string;
}

export interface MCPTool {
    name: string;
    description: string;
    input_schema: {
        type: string;
        properties: Record<string, any>;
        required?: string[];
    };
}

export interface MCPListToolsResponse {
    tools: MCPTool[];
    count: number;
}

export interface MCPExecuteToolRequest {
    tool_name: string;
    arguments: Record<string, any>;
}

export interface MCPExecuteToolResponse {
    success: boolean;
    result: any;
    error?: string | null;
    metadata: Record<string, any>;
}
