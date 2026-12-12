import uuid
import pytest
from fastapi import HTTPException
from sqlalchemy.dialects import postgresql

from app.deps import CurrentUser
from app.main import app
from app.routes.brands import list_brands 
from app.schemas.brand import BrandCreate, BrandOut, BrandUpdate
from app.services.crud_base import resolve_request_tenant


def test_brand_routes_are_mounted():
    paths = app.openapi()["paths"]
    assert "/api/v1/brands" in paths
    assert "/api/v1/brands/{brand_id}" in paths


def test_brand_create_schema_matches_frontend_fields():
    # Removed tenant_id from expectation
    brand = BrandCreate(
        name="Kisan Gold",
        manufacturer="Kisan Agro",
        notes="",
        active=True,
    )
    
    assert brand.model_dump() == {
        "name": "Kisan Gold",
        "manufacturer": "Kisan Agro",
        "notes": "",
        "active": True,
    }

    # Ensure extra fields are rejected
    with pytest.raises(ValueError):
        BrandCreate(name="Kisan Gold", unexpected="value")


@pytest.mark.asyncio
async def test_brand_list_query_is_global():
    class Result:
        def scalars(self):
            return self

        def all(self):
            return []

    class Session:
        statement = None

        async def execute(self, statement):
            self.statement = statement
            return Result()

    session = Session()
    
    # Note: We no longer pass tenant_id to list_brands
    await list_brands(
        include_inactive=False,
        limit=100,
        offset=0,
        cu=CurrentUser(user_id=uuid.uuid4(), tenant_id=uuid.uuid4(), role="OWNER"),
        db=session,
    )
    
    # Compile the SQL query and ensure NO tenant_id filter is applied
    compiled = session.statement.compile(dialect=postgresql.dialect())
    assert "tenant_id" not in compiled.string, "Query should not filter by tenant_id"
    assert "WHERE ferti.brands.active IS true" in compiled.string


def test_brand_output_does_not_include_tenant_id():
    # Brands are shared, so they should not expose tenant_id
    assert "tenant_id" not in BrandOut.model_fields


def test_brand_write_schemas_reject_tenant_id():
    # Ensure we cannot pass tenant_id to create/update anymore
    with pytest.raises(ValueError):
        BrandCreate(name="Kisan Gold", tenant_id=uuid.uuid4())
    
    with pytest.raises(ValueError):
        BrandUpdate(tenant_id=uuid.uuid4())


def test_brand_write_tenant_id_must_match_authenticated_tenant():
    # (Keep this test if you still use resolve_request_tenant elsewhere, 
    # but it's no longer used for brands)
    tenant_id = uuid.uuid4()
    other_tenant_id = uuid.uuid4()
    user = CurrentUser(user_id=uuid.uuid4(), tenant_id=tenant_id, role="OWNER")

    assert resolve_request_tenant(user, None, tenant_id) == tenant_id
    assert resolve_request_tenant(user, None, None) == tenant_id
    
    with pytest.raises(HTTPException) as error:
        resolve_request_tenant(user, None, other_tenant_id)
        
    assert error.value.status_code == 403