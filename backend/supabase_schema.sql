-- AgentForge Database Schema for Supabase
-- Run this in your Supabase SQL editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Teams table
CREATE TABLE IF NOT EXISTS teams (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    owner_id UUID NOT NULL,
    stripe_customer_id VARCHAR(255),
    usage_quota INTEGER DEFAULT 1000,
    usage_current INTEGER DEFAULT 0,
    plan_tier VARCHAR(50) DEFAULT 'free',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Chat logs table
CREATE TABLE IF NOT EXISTS chat_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    filename VARCHAR(255),
    content TEXT NOT NULL,
    content_preview VARCHAR(500),
    file_size INTEGER,
    format VARCHAR(10) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    parsed_data JSONB,
    metadata JSONB DEFAULT '{}',
    file_path VARCHAR(500),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    analyzed_at TIMESTAMPTZ,
    CONSTRAINT fk_team FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
);

-- Analyses table
CREATE TABLE IF NOT EXISTS analyses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    chat_log_id UUID NOT NULL REFERENCES chat_logs(id) ON DELETE CASCADE,
    insights JSONB NOT NULL,
    recommendations TEXT[],
    processing_time_seconds FLOAT,
    model_used VARCHAR(100),
    tokens_used INTEGER,
    cost_usd FLOAT,
    generated_agent JSONB,
    microsite_content JSONB,
    outreach_sequence JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT fk_chat_log FOREIGN KEY (chat_log_id) REFERENCES chat_logs(id) ON DELETE CASCADE
);

-- Agents table
CREATE TABLE IF NOT EXISTS agents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'draft',
    prompt_template TEXT NOT NULL,
    config JSONB NOT NULL,
    performance_metrics JSONB DEFAULT '{}',
    deployment_url VARCHAR(500),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT fk_team FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
);

-- Microsites table
CREATE TABLE IF NOT EXISTS microsites (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    content JSONB NOT NULL,
    url VARCHAR(500),
    is_published BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT fk_team FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
);

-- Outreach sequences table
CREATE TABLE IF NOT EXISTS outreach_sequences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    steps JSONB NOT NULL,
    status VARCHAR(20) DEFAULT 'draft',
    total_emails INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT fk_team FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
);

-- Agent metrics table
CREATE TABLE IF NOT EXISTS agent_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id UUID NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    total_queries INTEGER DEFAULT 0,
    resolved_queries INTEGER DEFAULT 0,
    resolution_rate FLOAT DEFAULT 0.0,
    avg_response_time_ms FLOAT DEFAULT 0.0,
    total_cost_usd FLOAT DEFAULT 0.0,
    user_satisfaction_score FLOAT,
    last_updated TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT fk_agent FOREIGN KEY (agent_id) REFERENCES agents(id) ON DELETE CASCADE
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_chat_logs_team_id ON chat_logs(team_id);
CREATE INDEX IF NOT EXISTS idx_chat_logs_status ON chat_logs(status);
CREATE INDEX IF NOT EXISTS idx_chat_logs_created_at ON chat_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_analyses_chat_log_id ON analyses(chat_log_id);
CREATE INDEX IF NOT EXISTS idx_agents_team_id ON agents(team_id);
CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status);
CREATE INDEX IF NOT EXISTS idx_microsites_team_id ON microsites(team_id);
CREATE INDEX IF NOT EXISTS idx_outreach_sequences_team_id ON outreach_sequences(team_id);
CREATE INDEX IF NOT EXISTS idx_agent_metrics_agent_id ON agent_metrics(agent_id);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Add triggers for updated_at
CREATE TRIGGER update_teams_updated_at BEFORE UPDATE ON teams
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_agents_updated_at BEFORE UPDATE ON agents
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_outreach_sequences_updated_at BEFORE UPDATE ON outreach_sequences
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Row Level Security (RLS) policies
ALTER TABLE teams ENABLE ROW LEVEL SECURITY;
ALTER TABLE chat_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE analyses ENABLE ROW LEVEL SECURITY;
ALTER TABLE agents ENABLE ROW LEVEL SECURITY;
ALTER TABLE microsites ENABLE ROW LEVEL SECURITY;
ALTER TABLE outreach_sequences ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_metrics ENABLE ROW LEVEL SECURITY;

-- Basic RLS policies (users can only access their team's data)
-- Note: In production, implement proper user-based policies

CREATE POLICY "Users can view their own teams" ON teams
    FOR SELECT USING (auth.uid() = owner_id);

CREATE POLICY "Users can view their team's chat logs" ON chat_logs
    FOR SELECT USING (
        team_id IN (SELECT id FROM teams WHERE owner_id = auth.uid())
    );

CREATE POLICY "Users can view their team's analyses" ON analyses
    FOR SELECT USING (
        chat_log_id IN (
            SELECT id FROM chat_logs 
            WHERE team_id IN (SELECT id FROM teams WHERE owner_id = auth.uid())
        )
    );

CREATE POLICY "Users can view their team's agents" ON agents
    FOR SELECT USING (
        team_id IN (SELECT id FROM teams WHERE owner_id = auth.uid())
    );

-- Insert demo team for testing
INSERT INTO teams (id, name, owner_id, plan_tier) 
VALUES ('00000000-0000-0000-0000-000000000001', 'Demo Team', '00000000-0000-0000-0000-000000000000', 'free')
ON CONFLICT (id) DO NOTHING;

