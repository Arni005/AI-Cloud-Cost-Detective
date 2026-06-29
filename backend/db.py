"""Database Module - Handles PostgreSQL connections and queries"""

import os
from typing import Optional, List, Dict, Any
from datetime import datetime
import asyncpg
from asyncpg import Pool, Record


class Database:
    """PostgreSQL database handler"""

    def __init__(self):
        self.pool: Optional[Pool] = None
        self.database_url = os.getenv("DATABASE_URL")

    async def connect(self):
        """Create connection pool"""
        if not self.database_url:
            raise ValueError("DATABASE_URL environment variable not set")

        import ssl

        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

        # Remove sslmode from URL since we're handling SSL manually
        clean_url = self.database_url.replace("?sslmode=require", "")

        try:
            self.pool = await asyncpg.create_pool(
                clean_url,
                ssl=ssl_context,
                min_size=5,
                max_size=20,
            )
            print("Database connection pool created")
        except Exception as e:
            print(f"Failed to create database pool: {e}")
            raise

        async def disconnect(self):
            """Close connection pool"""
            if self.pool:
                await self.pool.close()
                print("Database connection pool closed")

    async def initialize_tables(self):
            """Create tables if they don't exist"""
            if not self.pool:
                raise RuntimeError("Database not connected")

            async with self.pool.acquire() as conn:
                # Create users table
                await conn.execute(
                    """
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT NOW()
                )
                """
                )

                # Create analyses table
                await conn.execute(
                    """
                CREATE TABLE IF NOT EXISTS analyses (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    region VARCHAR(50) NOT NULL,
                    resources_scanned INTEGER DEFAULT 0,
                    issues_found INTEGER DEFAULT 0,
                    estimated_savings VARCHAR(100),
                    analysis_result JSONB,
                    status VARCHAR(50) DEFAULT 'completed',
                    created_at TIMESTAMP DEFAULT NOW()
                )
                """
                )

                print("Tables initialized successfully")

    async def create_user(self, email: str, password_hash: str) -> Optional[int]:
        """Create a new user"""
        if not self.pool:
            raise RuntimeError("Database not connected")

        async with self.pool.acquire() as conn:
            try:
                user_id = await conn.fetchval(
                    """
                    INSERT INTO users (email, password_hash)
                    VALUES ($1, $2)
                    RETURNING id
                    """,
                    email,
                    password_hash,
                )
                return user_id
            except asyncpg.UniqueViolationError:
                return None

    async def get_user_by_email(self, email: str) -> Optional[Record]:
        """Get user by email"""
        if not self.pool:
            raise RuntimeError("Database not connected")

        async with self.pool.acquire() as conn:
            user = await conn.fetchrow("SELECT * FROM users WHERE email = $1", email)
            return user

    async def get_user_by_id(self, user_id: int) -> Optional[Record]:
        """Get user by ID"""
        if not self.pool:
            raise RuntimeError("Database not connected")

        async with self.pool.acquire() as conn:
            user = await conn.fetchrow("SELECT * FROM users WHERE id = $1", user_id)
            return user

    async def create_analysis(
        self,
        user_id: int,
        region: str,
        resources_scanned: int,
        issues_found: int,
        estimated_savings: str,
        analysis_result: Dict[str, Any],
    ) -> Optional[int]:
        """Create a new analysis record"""
        if not self.pool:
            raise RuntimeError("Database not connected")

        import json

        async with self.pool.acquire() as conn:
            analysis_id = await conn.fetchval(
                """
                INSERT INTO analyses (user_id, region, resources_scanned, issues_found, estimated_savings, analysis_result)
                VALUES ($1, $2, $3, $4, $5, $6)
                RETURNING id
                """,
                user_id,
                region,
                resources_scanned,
                issues_found,
                estimated_savings,
                json.dumps(analysis_result),
            )
            return analysis_id

    async def get_analyses_for_user(self, user_id: int) -> List[Dict[str, Any]]:
        """Get all analyses for a user"""
        if not self.pool:
            raise RuntimeError("Database not connected")

        async with self.pool.acquire() as conn:
            analyses = await conn.fetch(
                """
                SELECT id, region, resources_scanned, issues_found, estimated_savings, created_at
                FROM analyses
                WHERE user_id = $1
                ORDER BY created_at DESC
                """,
                user_id,
            )
            return [dict(record) for record in analyses]

    async def get_analysis(
        self, analysis_id: int, user_id: int
    ) -> Optional[Dict[str, Any]]:
        """Get a specific analysis"""
        if not self.pool:
            raise RuntimeError("Database not connected")

        async with self.pool.acquire() as conn:
            analysis = await conn.fetchrow(
                """
                SELECT * FROM analyses
                WHERE id = $1 AND user_id = $2
                """,
                analysis_id,
                user_id,
            )
            if analysis:
                return dict(analysis)
            return None

    async def update_analysis_status(
        self, analysis_id: int, status: str
    ) -> Optional[bool]:
        """Update analysis status"""
        if not self.pool:
            raise RuntimeError("Database not connected")

        async with self.pool.acquire() as conn:
            result = await conn.execute(
                """
                UPDATE analyses SET status = $1 WHERE id = $2
                """,
                status,
                analysis_id,
            )
            return result is not None


# Global database instance
db = Database()
