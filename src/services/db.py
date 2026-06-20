import logging
import asyncpg
from src.config import DATABASE_URL

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.pool = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(dsn=DATABASE_URL)
        await self._create_tables()

    async def close(self):
        if self.pool is not None:
            await self.pool.close()

    async def fetch(self, query, *args):
        async with self.pool.acquire() as connection:
            return await connection.fetch(query, *args)

    async def execute(self, query, *args):
        async with self.pool.acquire() as connection:
            return await connection.execute(query, *args)

    async def fetchrow(self, query, *args):
        async with self.pool.acquire() as connection:
            return await connection.fetchrow(query, *args)

    async def fetchval(self, query, *args):
        async with self.pool.acquire() as connection:
            return await connection.fetchval(query, *args)

    async def _create_tables(self):
        query = """
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            tg_id BIGINT UNIQUE NOT NULL,
            username TEXT,
            full_name TEXT,
            city TEXT,
            phone_number TEXT UNIQUE,
            status TEXT DEFAULT 'unverified',
            role TEXT DEFAULT 'user',
            created_at TIMESTAMPTZ DEFAULT NOW()
        );
        """
        await self.execute(query)

        listings_sql = """
        CREATE TABLE IF NOT EXISTS listings (
            id SERIAL PRIMARY KEY,
            tg_id BIGINT NOT NULL,
            game TEXT NOT NULL,
            category TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            price NUMERIC(12,2) NOT NULL,
            delivery TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMPTZ DEFAULT NOW(),
            promoted_until TIMESTAMPTZ
        );
        """
        await self.execute(listings_sql)
        # Ensure promoted_until exists for existing installations
        try:
            await self.execute("ALTER TABLE listings ADD COLUMN IF NOT EXISTS promoted_until TIMESTAMPTZ")
        except Exception as e:
            logger.warning(f"Could not add promoted_until column (may already exist): {e}")

        payments_sql = """
        CREATE TABLE IF NOT EXISTS payments (
            id SERIAL PRIMARY KEY,
            tg_id BIGINT NOT NULL,
            game TEXT NOT NULL,
            amount NUMERIC(12,2) NOT NULL,
            proof_file_id TEXT,
            channel TEXT NOT NULL, -- alyans | b013s
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMPTZ DEFAULT NOW(),
            listing_id INTEGER,
            seller_tg_id BIGINT
        );
        """
        await self.execute(payments_sql)

        chats_sql = """
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id SERIAL PRIMARY KEY,
            buyer_tg_id BIGINT NOT NULL,
            seller_tg_id BIGINT NOT NULL,
            listing_id INTEGER,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMPTZ DEFAULT NOW(),
            closed_at TIMESTAMPTZ
        );
        """
        await self.execute(chats_sql)

        grants_sql = """
        CREATE TABLE IF NOT EXISTS contact_grants (
            id SERIAL PRIMARY KEY,
            buyer_tg_id BIGINT NOT NULL,
            seller_tg_id BIGINT NOT NULL,
            listing_id INTEGER,
            status TEXT DEFAULT 'granted',
            created_at TIMESTAMPTZ DEFAULT NOW()
        );
        """
        await self.execute(grants_sql)

        fav_sql = """
        CREATE TABLE IF NOT EXISTS favorites (
            id SERIAL PRIMARY KEY,
            buyer_tg_id BIGINT NOT NULL,
            listing_id INTEGER NOT NULL,
            created_at TIMESTAMPTZ DEFAULT NOW(),
            UNIQUE(buyer_tg_id, listing_id)
        );
        """
        await self.execute(fav_sql)

        # Referrals
        referrals_sql = """
        CREATE TABLE IF NOT EXISTS referrals (
            id SERIAL PRIMARY KEY,
            referrer_tg_id BIGINT NOT NULL,
            referred_tg_id BIGINT UNIQUE NOT NULL,
            created_at TIMESTAMPTZ DEFAULT NOW()
        );
        """
        await self.execute(referrals_sql)

        # Promotions usage history
        promo_sql = """
        CREATE TABLE IF NOT EXISTS promo_uses (
            id SERIAL PRIMARY KEY,
            tg_id BIGINT NOT NULL,
            listing_id INTEGER NOT NULL,
            used_at TIMESTAMPTZ DEFAULT NOW()
        );
        """
        await self.execute(promo_sql)

        await self.execute("CREATE INDEX IF NOT EXISTS idx_users_tg_id ON users(tg_id)")
        await self.execute("CREATE INDEX IF NOT EXISTS idx_users_status ON users(status)")
        await self.execute("CREATE INDEX IF NOT EXISTS idx_users_created_at ON users(created_at)")

        await self.execute("CREATE INDEX IF NOT EXISTS idx_listings_status ON listings(status)")
        await self.execute("CREATE INDEX IF NOT EXISTS idx_listings_created_at ON listings(created_at)")
        await self.execute("CREATE INDEX IF NOT EXISTS idx_listings_game ON listings(game)")
        await self.execute("CREATE INDEX IF NOT EXISTS idx_listings_category ON listings(category)")
        await self.execute("CREATE INDEX IF NOT EXISTS idx_listings_promoted_until ON listings(promoted_until)")

        await self.execute("CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status)")
        await self.execute("CREATE INDEX IF NOT EXISTS idx_payments_created_at ON payments(created_at)")
        await self.execute("CREATE INDEX IF NOT EXISTS idx_payments_channel ON payments(channel)")

        await self.execute("CREATE INDEX IF NOT EXISTS idx_favorites_buyer ON favorites(buyer_tg_id)")
        await self.execute("CREATE INDEX IF NOT EXISTS idx_referrals_referrer ON referrals(referrer_tg_id)")

    # User helpers for registration flow
    async def upsert_user_basic(self, tg_id: int, username: str | None):
        query = """
        INSERT INTO users (tg_id, username)
        VALUES ($1, $2)
        ON CONFLICT (tg_id) DO UPDATE SET username = EXCLUDED.username
        RETURNING id;
        """
        return await self.fetchval(query, tg_id, username)

    async def update_user_profile(self, tg_id: int, full_name: str | None = None, city: str | None = None, phone_number: str | None = None, status: str | None = None):
        # Build dynamic update
        sets = []
        args = []
        if full_name is not None:
            sets.append("full_name = $%d" % (len(args)+1))
            args.append(full_name)
        if city is not None:
            sets.append("city = $%d" % (len(args)+1))
            args.append(city)
        if phone_number is not None:
            sets.append("phone_number = $%d" % (len(args)+1))
            args.append(phone_number)
        if status is not None:
            sets.append("status = $%d" % (len(args)+1))
            args.append(status)
        if not sets:
            return
        args.extend([tg_id])
        query = f"UPDATE users SET {', '.join(sets)} WHERE tg_id = $%d" % (len(args))
        await self.execute(query, *args)

    async def get_user_by_tg_id(self, tg_id: int):
        return await self.fetchrow("SELECT * FROM users WHERE tg_id = $1", tg_id)

    async def get_user_role(self, tg_id: int) -> str | None:
        row = await self.fetchrow("SELECT role FROM users WHERE tg_id = $1", tg_id)
        return row["role"] if row else None

    async def set_user_status(self, tg_id: int, status: str):
        await self.execute("UPDATE users SET status = $1 WHERE tg_id = $2", status, tg_id)

    async def set_user_role(self, tg_id: int, role: str):
        await self.execute("UPDATE users SET role = $1 WHERE tg_id = $2", role, tg_id)

    async def list_users_by_status(self, status: str, limit: int = 10, offset: int = 0):
        query = "SELECT tg_id, username, full_name, city, phone_number, status, role, created_at FROM users WHERE status = $1 ORDER BY created_at ASC LIMIT $2 OFFSET $3"
        return await self.fetch(query, status, limit, offset)

    # Listings CRUD
    async def create_listing(self, tg_id: int, game: str, category: str, title: str, description: str | None, price: float, delivery: str | None):
        q = (
            "INSERT INTO listings (tg_id, game, category, title, description, price, delivery, status) "
            "VALUES ($1,$2,$3,$4,$5,$6,$7,'pending') RETURNING id"
        )
        return await self.fetchval(q, tg_id, game, category, title, description, price, delivery)

    async def list_listings_by_status(self, status: str, limit: int = 10, offset: int = 0):
        q = "SELECT * FROM listings WHERE status = $1 ORDER BY created_at ASC LIMIT $2 OFFSET $3"
        return await self.fetch(q, status, limit, offset)

    async def set_listing_status(self, listing_id: int, status: str):
        await self.execute("UPDATE listings SET status = $1 WHERE id = $2", status, listing_id)

    async def list_listings_filtered(self, status: str = 'approved', game: str | None = None, category: str | None = None, limit: int = 10, offset: int = 0):
        base = "SELECT * FROM listings WHERE status = $1"
        args = [status]
        if game is not None:
            base += f" AND game = ${len(args)+1}"
            args.append(game)
        if category is not None:
            base += f" AND category = ${len(args)+1}"
            args.append(category)
        # Prioritize promoted listings first, then newest
        base += " ORDER BY (promoted_until IS NOT NULL AND promoted_until > NOW()) DESC, COALESCE(promoted_until, to_timestamp(0)) DESC, created_at DESC LIMIT $%d OFFSET $%d" % (len(args)+1, len(args)+2)
        args.extend([limit, offset])
        return await self.fetch(base, *args)

    async def get_listing_by_id(self, listing_id: int):
        return await self.fetchrow("SELECT * FROM listings WHERE id = $1", listing_id)

    async def list_my_listings(self, tg_id: int, limit: int = 10, offset: int = 0):
        q = (
            "SELECT * FROM listings WHERE tg_id = $1 "
            "ORDER BY (promoted_until IS NOT NULL AND promoted_until > NOW()) DESC, COALESCE(promoted_until, to_timestamp(0)) DESC, created_at DESC "
            "LIMIT $2 OFFSET $3"
        )
        return await self.fetch(q, tg_id, limit, offset)

    # Payments CRUD
    async def create_payment(self, tg_id: int, game: str, amount: float, proof_file_id: str | None, channel: str, listing_id: int | None = None, seller_tg_id: int | None = None):
        q = (
            "INSERT INTO payments (tg_id, game, amount, proof_file_id, channel, status, listing_id, seller_tg_id) "
            "VALUES ($1,$2,$3,$4,$5,'pending',$6,$7) RETURNING id"
        )
        return await self.fetchval(q, tg_id, game, amount, proof_file_id, channel, listing_id, seller_tg_id)

    async def list_payments_by_status(self, status: str, limit: int = 10, offset: int = 0, channel: str | None = None):
        if channel:
            q = "SELECT * FROM payments WHERE status = $1 AND channel = $2 ORDER BY created_at ASC LIMIT $3 OFFSET $4"
            return await self.fetch(q, status, channel, limit, offset)
        q = "SELECT * FROM payments WHERE status = $1 ORDER BY created_at ASC LIMIT $2 OFFSET $3"
        return await self.fetch(q, status, limit, offset)

    async def set_payment_status(self, payment_id: int, status: str):
        await self.execute("UPDATE payments SET status = $1 WHERE id = $2", status, payment_id)

    async def get_payment_by_id(self, payment_id: int):
        return await self.fetchrow("SELECT * FROM payments WHERE id = $1", payment_id)

    # Chat sessions
    async def create_chat_session(self, buyer_tg_id: int, seller_tg_id: int, listing_id: int | None):
        q = "INSERT INTO chat_sessions (buyer_tg_id, seller_tg_id, listing_id, status) VALUES ($1,$2,$3,'active') RETURNING id"
        return await self.fetchval(q, buyer_tg_id, seller_tg_id, listing_id)

    async def close_chat_session(self, session_id: int):
        await self.execute("UPDATE chat_sessions SET status = 'closed', closed_at = NOW() WHERE id = $1", session_id)

    async def get_active_session_by_user(self, tg_id: int):
        q = "SELECT * FROM chat_sessions WHERE status = 'active' AND (buyer_tg_id = $1 OR seller_tg_id = $1) ORDER BY created_at DESC LIMIT 1"
        return await self.fetchrow(q, tg_id)

    # Contacts grants
    async def grant_contact(self, buyer_tg_id: int, seller_tg_id: int, listing_id: int | None):
        q = "INSERT INTO contact_grants (buyer_tg_id, seller_tg_id, listing_id, status) VALUES ($1,$2,$3,'granted') RETURNING id"
        return await self.fetchval(q, buyer_tg_id, seller_tg_id, listing_id)

    async def has_contact_grant(self, buyer_tg_id: int, seller_tg_id: int, listing_id: int | None):
        q = "SELECT 1 FROM contact_grants WHERE buyer_tg_id = $1 AND seller_tg_id = $2 AND (listing_id = $3 OR $3 IS NULL) AND status = 'granted' LIMIT 1"
        row = await self.fetchrow(q, buyer_tg_id, seller_tg_id, listing_id)
        return row is not None

    # Favorites
    async def add_favorite(self, buyer_tg_id: int, listing_id: int):
        q = "INSERT INTO favorites (buyer_tg_id, listing_id) VALUES ($1,$2) ON CONFLICT DO NOTHING"
        await self.execute(q, buyer_tg_id, listing_id)

    async def remove_favorite(self, buyer_tg_id: int, listing_id: int):
        await self.execute("DELETE FROM favorites WHERE buyer_tg_id = $1 AND listing_id = $2", buyer_tg_id, listing_id)

    async def is_favorite(self, buyer_tg_id: int, listing_id: int) -> bool:
        row = await self.fetchrow("SELECT 1 FROM favorites WHERE buyer_tg_id = $1 AND listing_id = $2", buyer_tg_id, listing_id)
        return row is not None

    async def list_favorites(self, buyer_tg_id: int, limit: int = 10, offset: int = 0):
        q = """
        SELECT l.* FROM favorites f
        JOIN listings l ON l.id = f.listing_id
        WHERE f.buyer_tg_id = $1
        ORDER BY f.created_at DESC
        LIMIT $2 OFFSET $3
        """
        return await self.fetch(q, buyer_tg_id, limit, offset)

    # Referrals
    async def add_referral_if_absent(self, referrer_tg_id: int, referred_tg_id: int):
        if referrer_tg_id == referred_tg_id:
            return
        q = (
            "INSERT INTO referrals (referrer_tg_id, referred_tg_id) VALUES ($1,$2) "
            "ON CONFLICT (referred_tg_id) DO NOTHING"
        )
        await self.execute(q, referrer_tg_id, referred_tg_id)

    async def count_referrals(self, referrer_tg_id: int) -> int:
        return int(await self.fetchval("SELECT COUNT(*) FROM referrals WHERE referrer_tg_id = $1", referrer_tg_id) or 0)

    # Promotions helpers
    async def get_referral_allowance(self, tg_id: int) -> int:
        n = await self.count_referrals(tg_id)
        if n >= 50:
            return 15
        if n >= 25:
            return 7
        if n >= 10:
            return 3
        if n >= 3:
            return 1
        return 0

    async def get_used_promos(self, tg_id: int) -> int:
        return int(await self.fetchval("SELECT COUNT(*) FROM promo_uses WHERE tg_id = $1", tg_id) or 0)

    async def promote_listing(self, tg_id: int, listing_id: int, hours: int = 24) -> str | None:
        # Check ownership
        row = await self.fetchrow("SELECT tg_id FROM listings WHERE id = $1", listing_id)
        if not row or row["tg_id"] != tg_id:
            return None
        # Check available promos
        allowance = await self.get_referral_allowance(tg_id)
        used = await self.get_used_promos(tg_id)
        if used >= allowance:
            return "no_quota"
        # Apply promotion
        await self.execute("UPDATE listings SET promoted_until = NOW() + ($1 || ' hours')::interval WHERE id = $2", hours, listing_id)
        await self.execute("INSERT INTO promo_uses (tg_id, listing_id) VALUES ($1,$2)", tg_id, listing_id)
        return "ok"

    async def promote_listing_paid(self, listing_id: int, hours: int = 24):
        await self.execute(
            "UPDATE listings SET promoted_until = NOW() + ($1 || ' hours')::interval WHERE id = $2",
            hours,
            listing_id,
        )

    # ... (rest of the code remains the same)