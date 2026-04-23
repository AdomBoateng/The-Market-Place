# Quantum Marketplace - Test Suite

This directory contains comprehensive tests for the Quantum Marketplace application.

## Running Tests

```bash
# Install test dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run specific test module
pytest tests/unit/test_auth.py

# Run with coverage
pytest --cov=. --cov-report=term-missing

# Run with verbose output
pytest -v

# Run only unit tests
pytest tests/unit/

# Run only integration tests
pytest tests/integration/
```

## Test Organization

### Unit Tests (`tests/unit/`)

Unit tests focus on individual components in isolation:

- `test_auth.py` - Authentication module tests (register, login, password reset)
- `test_rls_policies.py` - Row-Level Security policy tests
- `test_marketplace_limit.py` - Marketplace creation limit tests (max 5 per user)
- `test_ban_unban.py` - User ban/unban functionality tests
- `test_timed_orders.py` - Timed order closure and auto-closure tests
- `test_summary_generation.py` - Summary generation tests
- `test_marketplace_module.py` - Marketplace CRUD operations tests
- `test_posts_module.py` - Post management tests
- `test_orders_module.py` - Order management tests
- `test_admin_module.py` - Admin module tests

### Integration Tests (`tests/integration/`)

Integration tests test complete user journeys:

- `test_integration.py` - Complete user journey tests

## Test Categories

### 1. RLS Policies Tests
- Verify users cannot access other marketplaces
- Test hidden orders visibility
- Verify phone number privacy
- Test banned user access restrictions

### 2. Timed Order Closure Tests
- Auto-close orders at end_time
- Summary generation after closure
- Manual close by owner
-No orders after closure

### 3. Summary Generation Tests
- Hidden orders show placeholders in public summary
- Owner summary shows full contents
- Closure type recorded

### 4. Marketplace Limit Tests
- User can create exactly 5 marketplaces
- 6th creation fails

### 5. Ban/Unban Tests
- Banned user cannot view marketplace
- Banned user cannot place orders
- Unban restores access

### 6. Auth Module Tests
- Register with unique phone/email
- Login with correct/incorrect credentials
- Password reset flow
- Phone/email verification

### 7. Integration Tests
- Full user journey: register → join → place order
- Full owner journey: register → create → post → close → summary

### 8. Admin Module Tests
- Admin can view all data
- Admin can suspend users
- Admin can deactivate marketplaces

## Database Setup

For tests to run, you need a separate test database:

```sql
CREATE DATABASE test_quantum_marketplace;
```

Update the database URL in `tests/conftest.py` if needed:

```python
"postgresql+psycopg2://postgres:test@localhost:5432/test_quantum_marketplace"
```

## Test Data Fixtures

Fixtures are available in:
- `tests/fixtures/base.py` - Core database fixtures
- `tests/fixtures/domain.py` - Domain object fixtures
- `tests/fixtures/api.py` - API client fixtures

## Coverage Requirements

The test suite aims for >80% code coverage:

```bash
pytest --cov=. --cov-report=term-missing
```

## CI/CD Integration

Tests are run on every commit and pull request:

```yaml
# .github/workflows/test.yml
- name: Run tests
  run: |
    pip install -r requirements-dev.txt
    pytest
```

## Writing New Tests

1. Follow the naming convention: `test_<functionality>_<scenario>`
2. Use fixtures for test data
3. Test both happy paths and edge cases
4. Include error cases
5. Test RLS policies for security
6. Use async/await for async functions

Example:

```python
@pytest.mark.asyncio
async def test_register_user_success(db_session):
    """Test successful user registration."""
    # Arrange
    request = UserRegisterRequest(...)
    
    # Act
    result = await register_user(db_session, request)
    
    # Assert
    assert result is not None
    assert result["user"]["email"] == "..."
```

## Troubleshooting

### Database Connection Issues

Ensure the test database exists and credentials are correct:

```bash
psql -U postgres -c "CREATE DATABASE test_quantum_marketplace;"
```

### Fixtures Not Found

Make sure `tests/conftest.py` is in the project root and fixtures are properly imported.

### Slow Tests

Use `--maxfail=1` to stop on first failure and `--tb=short` for cleaner output:

```bash
pytest --maxfail=1 --tb=short -v
```
