-- AutoBoros.ai Database Initialization Script

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";

-- Create schemas
CREATE SCHEMA IF NOT EXISTS autoboros;
CREATE SCHEMA IF NOT EXISTS analytics;
CREATE SCHEMA IF NOT EXISTS monitoring;

-- Set default schema
SET search_path TO autoboros, public;

-- Agents table
CREATE TABLE IF NOT EXISTS agents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    role VARCHAR(100) NOT NULL DEFAULT 'main',
    department VARCHAR(100) NOT NULL DEFAULT 'general',
    description TEXT,
    capabilities JSONB NOT NULL DEFAULT '[]',
    tools JSONB NOT NULL DEFAULT '[]',
    system_prompt TEXT,
    personality_traits JSONB NOT NULL DEFAULT '[]',
    collaboration_style VARCHAR(255) DEFAULT 'Standard',
    output_format VARCHAR(100) DEFAULT 'JSON',
    parent_agent_id UUID REFERENCES agents(id),
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    performance_metrics JSONB NOT NULL DEFAULT '{}',
    config JSONB NOT NULL DEFAULT '{}',
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_activity TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Workflows table
CREATE TABLE IF NOT EXISTS workflows (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    template_name VARCHAR(255),
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    execution_plan JSONB,
    context JSONB NOT NULL DEFAULT '{}',
    metadata JSONB NOT NULL DEFAULT '{}',
    results JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_by UUID REFERENCES agents(id)
);

-- Tasks table
CREATE TABLE IF NOT EXISTS tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    workflow_id UUID NOT NULL REFERENCES workflows(id) ON DELETE CASCADE,
    agent_id UUID REFERENCES agents(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    task_type VARCHAR(100) NOT NULL DEFAULT 'general',
    priority INTEGER NOT NULL DEFAULT 5,
    dependencies JSONB NOT NULL DEFAULT '[]',
    context JSONB NOT NULL DEFAULT '{}',
    constraints JSONB NOT NULL DEFAULT '{}',
    expected_output JSONB NOT NULL DEFAULT '{}',
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    result JSONB,
    error_message TEXT,
    execution_time_seconds DECIMAL(10,3),
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- Messages table for audit trail
CREATE TABLE IF NOT EXISTS messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    message_type VARCHAR(50) NOT NULL,
    from_agent_id UUID REFERENCES agents(id),
    to_agent_id UUID REFERENCES agents(id),
    workflow_id UUID REFERENCES workflows(id),
    priority INTEGER NOT NULL DEFAULT 5,
    routing_strategy VARCHAR(50) NOT NULL DEFAULT 'direct',
    content JSONB NOT NULL DEFAULT '{}',
    correlation_id UUID,
    trace_id UUID,
    status VARCHAR(50) NOT NULL DEFAULT 'sent',
    error_message TEXT,
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    processed_at TIMESTAMP WITH TIME ZONE,
    ttl_expires_at TIMESTAMP WITH TIME ZONE
);

-- Campaigns table
CREATE TABLE IF NOT EXISTS campaigns (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(50) NOT NULL DEFAULT 'planning',
    timeline JSONB NOT NULL DEFAULT '{}',
    budget DECIMAL(12,2),
    success_metrics JSONB NOT NULL DEFAULT '{}',
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Content requests table
CREATE TABLE IF NOT EXISTS content_requests (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    campaign_id UUID REFERENCES campaigns(id) ON DELETE CASCADE,
    topic VARCHAR(500) NOT NULL,
    content_type VARCHAR(100) NOT NULL,
    target_platforms JSONB NOT NULL DEFAULT '[]',
    tone VARCHAR(100) NOT NULL,
    target_audience TEXT,
    key_messages JSONB NOT NULL DEFAULT '[]',
    keywords JSONB NOT NULL DEFAULT '[]',
    length_requirements JSONB NOT NULL DEFAULT '{}',
    brand_guidelines JSONB NOT NULL DEFAULT '{}',
    deadline TIMESTAMP WITH TIME ZONE,
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Generated content table
CREATE TABLE IF NOT EXISTS generated_content (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    request_id UUID NOT NULL REFERENCES content_requests(id) ON DELETE CASCADE,
    content_type VARCHAR(100) NOT NULL,
    platform VARCHAR(100) NOT NULL,
    title VARCHAR(500),
    content TEXT NOT NULL,
    summary TEXT,
    tags JSONB NOT NULL DEFAULT '[]',
    seo_keywords JSONB NOT NULL DEFAULT '[]',
    media_suggestions JSONB NOT NULL DEFAULT '[]',
    cta TEXT,
    estimated_engagement JSONB NOT NULL DEFAULT '{}',
    optimization_score DECIMAL(5,2) DEFAULT 0,
    status VARCHAR(50) NOT NULL DEFAULT 'draft',
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    published_at TIMESTAMP WITH TIME ZONE
);

-- Products table
CREATE TABLE IF NOT EXISTS products (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100) NOT NULL,
    revenue_stream VARCHAR(100) NOT NULL,
    pricing_strategy VARCHAR(100) NOT NULL,
    base_price DECIMAL(12,2) NOT NULL,
    cost DECIMAL(12,2) DEFAULT 0,
    target_segments JSONB NOT NULL DEFAULT '[]',
    features JSONB NOT NULL DEFAULT '[]',
    pricing_tiers JSONB NOT NULL DEFAULT '{}',
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    performance_metrics JSONB NOT NULL DEFAULT '{}',
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Revenue opportunities table
CREATE TABLE IF NOT EXISTS revenue_opportunities (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(500) NOT NULL,
    description TEXT,
    opportunity_type VARCHAR(100) NOT NULL,
    estimated_value DECIMAL(12,2) NOT NULL,
    probability DECIMAL(3,2) CHECK (probability >= 0 AND probability <= 1),
    timeline VARCHAR(100),
    effort_required VARCHAR(50),
    prerequisites JSONB NOT NULL DEFAULT '[]',
    risks JSONB NOT NULL DEFAULT '[]',
    success_metrics JSONB NOT NULL DEFAULT '{}',
    priority_score DECIMAL(10,3),
    status VARCHAR(50) NOT NULL DEFAULT 'identified',
    metadata JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Performance metrics table
CREATE TABLE IF NOT EXISTS performance_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type VARCHAR(50) NOT NULL, -- 'agent', 'workflow', 'product', 'campaign'
    entity_id UUID NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15,6) NOT NULL,
    metric_unit VARCHAR(50),
    dimensions JSONB NOT NULL DEFAULT '{}',
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(entity_type, entity_id, metric_name, recorded_at)
);

-- System events table for monitoring
CREATE TABLE IF NOT EXISTS system_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type VARCHAR(100) NOT NULL,
    severity VARCHAR(20) NOT NULL DEFAULT 'info',
    source VARCHAR(100),
    title VARCHAR(500),
    description TEXT,
    details JSONB NOT NULL DEFAULT '{}',
    user_id UUID,
    session_id UUID,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status);
CREATE INDEX IF NOT EXISTS idx_agents_department ON agents(department);
CREATE INDEX IF NOT EXISTS idx_agents_parent ON agents(parent_agent_id);
CREATE INDEX IF NOT EXISTS idx_agents_activity ON agents(last_activity);

CREATE INDEX IF NOT EXISTS idx_workflows_status ON workflows(status);
CREATE INDEX IF NOT EXISTS idx_workflows_template ON workflows(template_name);
CREATE INDEX IF NOT EXISTS idx_workflows_created ON workflows(created_at);

CREATE INDEX IF NOT EXISTS idx_tasks_workflow ON tasks(workflow_id);
CREATE INDEX IF NOT EXISTS idx_tasks_agent ON tasks(agent_id);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_type ON tasks(task_type);

CREATE INDEX IF NOT EXISTS idx_messages_type ON messages(message_type);
CREATE INDEX IF NOT EXISTS idx_messages_from ON messages(from_agent_id);
CREATE INDEX IF NOT EXISTS idx_messages_to ON messages(to_agent_id);
CREATE INDEX IF NOT EXISTS idx_messages_workflow ON messages(workflow_id);
CREATE INDEX IF NOT EXISTS idx_messages_created ON messages(created_at);
CREATE INDEX IF NOT EXISTS idx_messages_correlation ON messages(correlation_id);

CREATE INDEX IF NOT EXISTS idx_campaigns_status ON campaigns(status);
CREATE INDEX IF NOT EXISTS idx_campaigns_created ON campaigns(created_at);

CREATE INDEX IF NOT EXISTS idx_content_requests_campaign ON content_requests(campaign_id);
CREATE INDEX IF NOT EXISTS idx_content_requests_status ON content_requests(status);
CREATE INDEX IF NOT EXISTS idx_content_requests_type ON content_requests(content_type);

CREATE INDEX IF NOT EXISTS idx_generated_content_request ON generated_content(request_id);
CREATE INDEX IF NOT EXISTS idx_generated_content_platform ON generated_content(platform);
CREATE INDEX IF NOT EXISTS idx_generated_content_status ON generated_content(status);

CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
CREATE INDEX IF NOT EXISTS idx_products_stream ON products(revenue_stream);
CREATE INDEX IF NOT EXISTS idx_products_status ON products(status);

CREATE INDEX IF NOT EXISTS idx_revenue_opportunities_type ON revenue_opportunities(opportunity_type);
CREATE INDEX IF NOT EXISTS idx_revenue_opportunities_priority ON revenue_opportunities(priority_score);
CREATE INDEX IF NOT EXISTS idx_revenue_opportunities_status ON revenue_opportunities(status);

CREATE INDEX IF NOT EXISTS idx_performance_metrics_entity ON performance_metrics(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_performance_metrics_name ON performance_metrics(metric_name);
CREATE INDEX IF NOT EXISTS idx_performance_metrics_recorded ON performance_metrics(recorded_at);

CREATE INDEX IF NOT EXISTS idx_system_events_type ON system_events(event_type);
CREATE INDEX IF NOT EXISTS idx_system_events_severity ON system_events(severity);
CREATE INDEX IF NOT EXISTS idx_system_events_created ON system_events(created_at);

-- Create GIN indexes for JSONB columns
CREATE INDEX IF NOT EXISTS idx_agents_capabilities_gin ON agents USING GIN(capabilities);
CREATE INDEX IF NOT EXISTS idx_agents_config_gin ON agents USING GIN(config);
CREATE INDEX IF NOT EXISTS idx_tasks_context_gin ON tasks USING GIN(context);
CREATE INDEX IF NOT EXISTS idx_messages_content_gin ON messages USING GIN(content);
CREATE INDEX IF NOT EXISTS idx_products_features_gin ON products USING GIN(features);

-- Create functions for automatic timestamp updates
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for automatic timestamp updates
CREATE TRIGGER update_agents_updated_at BEFORE UPDATE ON agents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_campaigns_updated_at BEFORE UPDATE ON campaigns
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_products_updated_at BEFORE UPDATE ON products
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create function for automatic activity timestamp updates
CREATE OR REPLACE FUNCTION update_agent_activity()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE agents SET last_activity = NOW() WHERE id = NEW.agent_id;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for agent activity updates
CREATE TRIGGER update_agent_activity_on_task AFTER INSERT OR UPDATE ON tasks
    FOR EACH ROW WHEN (NEW.agent_id IS NOT NULL)
    EXECUTE FUNCTION update_agent_activity();

-- Create views for common queries
CREATE OR REPLACE VIEW active_workflows AS
SELECT 
    w.*,
    COUNT(t.id) as total_tasks,
    COUNT(CASE WHEN t.status = 'completed' THEN 1 END) as completed_tasks,
    COUNT(CASE WHEN t.status = 'failed' THEN 1 END) as failed_tasks,
    ROUND(
        (COUNT(CASE WHEN t.status = 'completed' THEN 1 END)::DECIMAL / COUNT(t.id)) * 100, 
        2
    ) as progress_percentage
FROM workflows w
LEFT JOIN tasks t ON w.id = t.workflow_id
WHERE w.status IN ('pending', 'running')
GROUP BY w.id;

CREATE OR REPLACE VIEW agent_performance_summary AS
SELECT 
    a.id,
    a.name,
    a.department,
    a.status,
    COUNT(t.id) as total_tasks,
    COUNT(CASE WHEN t.status = 'completed' THEN 1 END) as completed_tasks,
    COUNT(CASE WHEN t.status = 'failed' THEN 1 END) as failed_tasks,
    ROUND(
        AVG(CASE WHEN t.execution_time_seconds IS NOT NULL THEN t.execution_time_seconds END), 
        3
    ) as avg_execution_time,
    MAX(a.last_activity) as last_activity
FROM agents a
LEFT JOIN tasks t ON a.id = t.agent_id
GROUP BY a.id, a.name, a.department, a.status;

-- Insert default system agent
INSERT INTO agents (
    name, role, department, description, capabilities, tools, system_prompt
) VALUES (
    'system-orchestrator',
    'orchestrator',
    'system',
    'Core system orchestration agent',
    '["orchestration", "system_management", "monitoring"]',
    '["message_bus", "database", "monitoring"]',
    'You are the core system orchestration agent responsible for managing the AutoBoros.ai platform.'
) ON CONFLICT DO NOTHING;

-- Grant permissions
GRANT USAGE ON SCHEMA autoboros TO autoboros;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA autoboros TO autoboros;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA autoboros TO autoboros;

-- Set up row-level security (optional)
-- ALTER TABLE agents ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE workflows ENABLE ROW LEVEL SECURITY;

-- Create monitoring views
CREATE OR REPLACE VIEW system_health AS
SELECT 
    'agents' as component,
    COUNT(*) as total,
    COUNT(CASE WHEN status = 'active' THEN 1 END) as active,
    COUNT(CASE WHEN last_activity > NOW() - INTERVAL '5 minutes' THEN 1 END) as recently_active
FROM agents
UNION ALL
SELECT 
    'workflows',
    COUNT(*),
    COUNT(CASE WHEN status = 'running' THEN 1 END),
    COUNT(CASE WHEN created_at > NOW() - INTERVAL '1 hour' THEN 1 END)
FROM workflows
UNION ALL
SELECT 
    'tasks',
    COUNT(*),
    COUNT(CASE WHEN status = 'completed' THEN 1 END),
    COUNT(CASE WHEN created_at > NOW() - INTERVAL '1 hour' THEN 1 END)
FROM tasks;

COMMENT ON DATABASE autoboros IS 'AutoBoros.ai main database';
COMMENT ON SCHEMA autoboros IS 'Main application schema';
COMMENT ON TABLE agents IS 'AI agents registry and management';
COMMENT ON TABLE workflows IS 'Workflow definitions and execution history';
COMMENT ON TABLE tasks IS 'Individual tasks within workflows';
COMMENT ON TABLE messages IS 'Message bus audit trail';
COMMENT ON TABLE campaigns IS 'Content marketing campaigns';
COMMENT ON TABLE products IS 'Revenue products and services';
COMMENT ON TABLE performance_metrics IS 'System and business performance metrics';