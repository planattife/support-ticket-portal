from unittest.mock import patch

from app.users import seed
from app.users.model import UserRole


def test_seed_skips_existing_account():
    with (
        patch.object(seed, "dotenv_values", return_value={"DEMO_PASSWORD": "test-password"}),
        patch.object(seed, "Session") as session_factory,
        patch.object(seed.PasswordHash, "recommended") as recommended,
    ):
        session = session_factory.return_value.__enter__.return_value
        session.scalar.side_effect = [
            1, 2, None,
            1, 2, 3,
        ]
        hasher = recommended.return_value
        hasher.hash.return_value = "test-hash"

        seed.main()
        seed.main()

    session.add.assert_called_once()
    added_user = session.add.call_args.args[0]
    assert added_user.username == "demo_support"
    assert added_user.role is UserRole.SUPPORT
    assert added_user.password_hash == "test-hash"
    hasher.hash.assert_called_once_with("test-password")
