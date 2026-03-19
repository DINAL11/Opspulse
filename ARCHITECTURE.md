# Architecture Decisions

This document explains the key design decisions made in OpsPulse.

## Database Design

### Why SQLite?

- **Simplicity**: No external database server required
- **Local development**: Works out of the box on macOS
- **Sufficient scale**: For internal dashboard, SQLite handles the load easily
- **Easy backup**: Single file database is trivial to backup
- **Tradeoff**: If you need multiple concurrent writers, PostgreSQL would be better

### Schema Decisions

**Three tables: `assets`, `trades`, `price_snapshots`**

- **`assets`**: Denormalized current_price for fast reads (updated by background script)
  - Why: Avoids JOIN on every portfolio query
  - Tradeoff: Slight redundancy, but improves query performance

- **`trades`**: Append-only log (immutable)
  - Why: Historical accuracy - trades never change
  - Tradeoff: Can't edit mistakes, but that's correct for audit trail

- **`price_snapshots`**: Time-series price data
  - Why: Enables historical analysis and exposure change detection
  - Tradeoff: Grows over time, but SQLite handles millions of rows fine

## API Design

### REST over GraphQL

- **Why REST**: Simpler for this use case, easier to document, standard HTTP semantics
- **Tradeoff**: GraphQL would be better for complex nested queries, but not needed here

### Endpoint Structure

```
/api/portfolio      # Portfolio overview
/api/trades         # Trade activity
/api/reports/daily  # Daily reports
/api/reports/export # Export functionality
```

- **Why this structure**: Clear domain separation (portfolio vs trades vs reports)
- **Query parameters**: Used for filtering (symbol, date) rather than separate endpoints

## Background Script Design

### Separate Process

- **Why**: Runs independently of Flask app
- **Design**: Can be cron'd, run as systemd service, or continuously
- **Error handling**: Logs errors but doesn't crash Flask app

### Price Fetching

- **Mock implementation**: No external API dependencies for demo
- **Real implementation**: Easy to swap - just replace `fetch_mock_price()` function
- **Update frequency**: 5 minutes default (configurable)

### Exposure Change Detection

- **Threshold**: 10% price change
- **Flagging**: Sets boolean flag in `price_snapshots` table
- **Why**: Simple alert mechanism without email/Slack setup complexity

## Frontend Design

### React + TypeScript

- **Why React**: Industry standard, good ecosystem
- **Why TypeScript**: Type safety catches errors early
- **No state management**: useState/useEffect sufficient for this app
- **Tradeoff**: Redux would be overkill for this simple dashboard

### Component Structure

- **One component per feature**: Portfolio, TradeLog, Reports
- **API client separation**: `api.ts` centralizes all API calls
- **Types file**: Shared TypeScript definitions

### Styling

- **Inline styles + CSS**: Minimal styling, internal tool doesn't need polish
- **Why**: Faster development, easier to understand
- **Tradeoff**: Less maintainable for large apps, but fine here

## Technology Choices Summary

| Component | Choice | Why | Tradeoff |
|-----------|--------|-----|----------|
| Database | SQLite | Simple, no server | Limited concurrency |
| ORM | SQLAlchemy | Type safety, migrations | Learning curve |
| Backend | Flask | Simple, Pythonic | Less features than FastAPI |
| Frontend | React | Industry standard | Larger bundle than vanilla JS |
| Type Safety | TypeScript | Catches errors | Compile step |
| API Style | REST | Simple, standard | Less flexible than GraphQL |

## File Organization

```
backend/
  models.py       # All database models (easy to see schema)
  app.py          # Flask app entry point
  routes/         # One file per domain
  scripts/        # Standalone utilities

frontend/
  src/
    components/   # One component per feature
    api.ts        # Centralized API client
    types.ts      # Shared types
```

**Why this structure**: 
- Easy to navigate
- Clear separation of concerns
- New developers can understand quickly

## Error Handling

### Backend

- **Try/except blocks**: Catch exceptions, return 500 with error message
- **Database cleanup**: Always close sessions in `finally` blocks
- **No complex error handling**: Keep it simple

### Frontend

- **Basic error states**: Show error message, log to console
- **No retry logic**: Simple refresh button is enough
- **Tradeoff**: Production apps need retry/backoff, but unnecessary for internal tool

## Testing Strategy

**Not included in this version, but considerations:**

- **Backend**: pytest for API endpoints, test database
- **Frontend**: Jest + React Testing Library for components
- **Integration**: Manual testing sufficient for MVP
- **Tradeoff**: Tests add development time, but increase confidence

## Security Considerations

**Current**: No authentication (internal tool assumption)

**For production, add:**
- Basic auth or JWT tokens
- Rate limiting on API endpoints
- Input validation/sanitization
- HTTPS only

## Performance Considerations

### Current Optimizations

- **Database indexes**: On `symbol` and `timestamp` columns
- **Denormalized prices**: Fast reads without JOINs
- **Limit on trades query**: Default 100 rows

### Future Optimizations (if needed)

- **Caching**: Redis for frequently accessed data
- **Pagination**: Already built into trades endpoint
- **Database connection pooling**: Not needed for SQLite (single connection)

## Deployment Considerations

### Current: Local development

**For production deployment:**

1. **Backend**: 
   - Use gunicorn or uWSGI instead of Flask dev server
   - Set up proper logging
   - Environment variables for config

2. **Frontend**:
   - Build production bundle: `npm run build`
   - Serve static files via nginx or CDN
   - Set proper CORS origins

3. **Database**:
   - Regular backups (just copy `.db` file)
   - Consider migration to PostgreSQL for production

4. **Background script**:
   - Systemd service or cron job
   - Logging to file
   - Health check endpoint

## Scalability

**Current design handles:**
- 1000s of assets
- 100,000s of trades
- 1,000,000s of price snapshots

**If you need more:**
- Migrate to PostgreSQL
- Add read replicas
- Implement caching layer
- Archive old price snapshots

## Summary

This architecture prioritizes:
1. **Simplicity**: Easy to understand and explain
2. **Reliability**: Boring, proven technologies
3. **Maintainability**: Clear structure, good separation

It intentionally avoids:
- Over-engineering
- Unnecessary complexity
- Premature optimization

The design can be explained in a 5-10 minute demo because every decision has a clear rationale.

