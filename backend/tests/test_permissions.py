from app.core.permissions import enforcer


def test_workspace_roles_are_separate_from_enterprise_roles():
    policy = enforcer()
    assert policy.enforce("admin", "tenant:manage")
    assert policy.enforce("editor", "inventory:write")
    assert not policy.enforce("editor", "dep:approve")
    assert policy.enforce("viewer", "dep:read")
    assert not policy.enforce("viewer", "inventory:read")
    assert not policy.enforce("CEO", "inventory:write")
