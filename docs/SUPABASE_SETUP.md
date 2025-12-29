# Supabase Project Setup ✅

## Project Created Successfully

**Project Name**: agent-forge  
**Project ID**: `blyybbqzgiuqbihmrbsk`  
**Region**: us-east-1  
**Status**: ACTIVE_HEALTHY  
**Created**: December 29, 2025

## Connection Details

### API URL
```
https://blyybbqzgiuqbihmrbsk.supabase.co
```

### Database Host
```
db.blyybbqzgiuqbihmrbsk.supabase.co
```

### API Keys

**Legacy Anon Key** (for compatibility):
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImJseXliYnF6Z2l1cWJpaG1yYnNrIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjY5NzE0MTUsImV4cCI6MjA4MjU0NzQxNX0.lOqvk7d3Unpc02LLX5PzGlNTRk9S3QnKb_WpBACo2wA
```

**Modern Publishable Key** (recommended):
```
sb_publishable_n6ZqIaoPRhV94VeVMsUjkQ_rpVq5P-H
```

**Service Role Key**: 
⚠️ **Get from Supabase Dashboard** - This key has admin privileges and should be kept secret!

## Database Schema

### Migration Applied: `initial_schema`

✅ **Tables Created:**
- `teams` - Team management
- `chat_logs` - Chat log storage
- `analyses` - Analysis results
- `agents` - Generated agents
- `microsites` - Microsite content
- `outreach_sequences` - Outreach sequences
- `agent_metrics` - Agent performance metrics

✅ **Features:**
- UUID extension enabled
- Performance indexes on all foreign keys and common queries
- Row Level Security (RLS) enabled on all tables
- Automatic `updated_at` triggers
- Foreign key constraints with CASCADE deletes
- Demo team inserted for testing

### RLS Policies

Row Level Security is enabled with the following policies:
- Users can view their own teams
- Users can view their team's chat logs
- Users can view their team's analyses
- Users can view their team's agents

**Note**: Additional policies for INSERT, UPDATE, DELETE should be added based on your authentication requirements.

## Next Steps

### 1. Get Service Role Key

1. Go to [Supabase Dashboard](https://supabase.com/dashboard/project/blyybbqzgiuqbihmrbsk)
2. Navigate to **Settings** → **API**
3. Copy the **service_role** key (keep it secret!)

### 2. Configure Environment Variables

Add to your `.env` or `.env.production`:

```bash
SUPABASE_URL=https://blyybbqzgiuqbihmrbsk.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_KEY=your_service_role_key_here
```

### 3. Test Connection

```bash
cd backend
python scripts/production_check.py
```

### 4. View Database

- **Dashboard**: https://supabase.com/dashboard/project/blyybbqzgiuqbihmrbsk
- **SQL Editor**: https://supabase.com/dashboard/project/blyybbqzgiuqbihmrbsk/sql
- **Table Editor**: https://supabase.com/dashboard/project/blyybbqzgiuqbihmrbsk/editor

## Database Schema Details

### Tables Overview

| Table | Purpose | Key Fields |
|-------|---------|------------|
| `teams` | Team/organization management | id, name, owner_id, plan_tier |
| `chat_logs` | Uploaded chat log files | id, team_id, content, status |
| `analyses` | Analysis results | id, chat_log_id, insights, recommendations |
| `agents` | Generated AI agents | id, team_id, name, type, prompt_template |
| `microsites` | Generated microsite content | id, team_id, content, url |
| `outreach_sequences` | Outreach email sequences | id, team_id, steps, status |
| `agent_metrics` | Agent performance tracking | id, agent_id, resolution_rate, avg_response_time_ms |

### Indexes

Performance indexes created on:
- `chat_logs(team_id, status, created_at)`
- `analyses(chat_log_id)`
- `agents(team_id, status)`
- `microsites(team_id)`
- `outreach_sequences(team_id)`
- `agent_metrics(agent_id)`

## Security Notes

1. **Service Role Key**: Never expose in frontend code or commit to git
2. **RLS Policies**: Currently only SELECT policies exist - add INSERT/UPDATE/DELETE as needed
3. **API Keys**: Use publishable key in frontend, service key only in backend
4. **Database Password**: Get from dashboard for direct PostgreSQL connections

## Support

- **Supabase Docs**: https://supabase.com/docs
- **Project Dashboard**: https://supabase.com/dashboard/project/blyybbqzgiuqbihmrbsk
- **API Reference**: https://supabase.com/dashboard/project/blyybbqzgiuqbihmrbsk/api

