import pytest
import asyncio
from src.database.session import supabase
from src.repositories.user_repository import create_user
from src.repositories.marketplace_repository import MarketplaceRepository
from src.repositories.post_repository import PostRepository
from src.repositories.order_repository import OrderRepository
from datetime import datetime, timedelta

@pytest.mark.asyncio
async def test_timed_order_workflow():
    # 1. Register user
    user_data = {
        "full_name": "Test User",
        "email": f"test_{int(datetime.utcnow().timestamp())}@example.com",
        "phone_number": "1234567890",
        "password": "Password123!"
    }
    user = await create_user(user_data)
    user_id = user["id"]

    # 2. Create marketplace
    marketplace = await MarketplaceRepository.create_marketplace(
        owner_id=user_id,
        name="Timed Market",
        category_or_goods="Electronics",
        terms="None"
    )
    m_id = marketplace["id"]

    # 3. Create timed post
    end_time = datetime.utcnow() + timedelta(minutes=1)
    post = await PostRepository.create_sale_post(
        marketplace_id=m_id,
        owner_id=user_id,
        post_type="timed",
        title="Timed Item",
        description="Fast!",
        image_urls=[],
        payment_method="Cash",
        payment_timing="Immediate",
        start_time=datetime.utcnow(),
        end_time=end_time
    )
    p_id = post["id"]

    # 4. Place order
    order = await OrderRepository.create_order(
        marketplace_id=m_id,
        post_id=p_id,
        buyer_id=user_id,
        order_text="I want this",
        visibility="public",
        user_id=user_id
    )
    
    # Verify order created
    assert order is not None

    # 5. Wait for closure & verify summary (Mocking the time part or triggering processor)
    # In a real integration test, we'd trigger the Processor.process_timed_orders()
    # For this test we'll manually trigger the close
    await PostRepository.close_sale_post(p_id, "closed", user_id)
    
    # Verify summary exists
    summary = await OrderRepository.get_summary_post_by_source(p_id, user_id)
    assert summary is not None

@pytest.mark.asyncio
async def test_admin_view_all_orders():
    # Admin check
    # This requires an admin user and a few orders
    pass

@pytest.mark.asyncio
async def test_rls_marketplace_access():
    # Create two users and two marketplaces
    # User A creates M1, User B creates M2
    # Verify User A cannot access M2 details if RLS forbids it
    pass
