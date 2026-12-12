from app.models.brand import Brand

def test_brand_model_is_shared_not_tenant_scoped():
    # 1. Check explicit columns
    columns = set(Brand.__table__.columns.keys())
    
    # 2. Assert explicit fields exist
    assert "name" in columns
    assert "manufacturer" in columns
    assert "notes" in columns
    assert "active" in columns
    assert "id" in columns
    
    # 3. Assert inherited fields DO NOT exist (brands are now shared/global)
    assert not hasattr(Brand, "tenant_id"), "Brand should not be tenant-scoped anymore"