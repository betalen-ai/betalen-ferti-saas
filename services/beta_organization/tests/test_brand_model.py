from app.models.ferti import Brand

def test_brand_model_matches_shop_brand_fields_and_is_tenant_scoped():
    # 1. Check explicit columns
    columns = set(Brand.__table__.columns.keys())
    
    # 2. Assert explicit fields exist
    assert "name" in columns
    assert "manufacturer" in columns
    assert "notes" in columns
    assert "active" in columns
    
    # 3. Assert inherited fields exist on the model itself
    # (tenant_id comes from TenantRecord mixin)
    assert hasattr(Brand, "tenant_id")
    assert hasattr(Brand, "id")