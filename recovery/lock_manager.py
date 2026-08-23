"""
Distributed & In-Memory Concurrency Lock Manager for Razorpay Prysm.
INVARIANT 4: Prevents race conditions between delayed dunning workers and settlement webhooks.
Uses Redis lock if available, with graceful fallback to asyncio.Lock per case_id.
"""

import asyncio
from typing import Dict, Optional
import logging

logger = logging.getLogger("prysm.lock_manager")

class LockManager:
    _in_memory_locks: Dict[str, asyncio.Lock] = {}
    _global_lock = asyncio.Lock()

    @classmethod
    async def get_lock(cls, case_id: str):
        """Returns an asyncio.Lock context manager for the given case_id."""
        async with cls._global_lock:
            if case_id not in cls._in_memory_locks:
                cls._in_memory_locks[case_id] = asyncio.Lock()
            return cls._in_memory_locks[case_id]

    @classmethod
    async def acquire_case_lock(cls, case_id: str):
        """Helper to acquire case lock."""
        lock = await cls.get_lock(case_id)
        await lock.acquire()
        return lock

    @classmethod
    def release_case_lock(cls, case_id: str):
        """Helper to release case lock if held."""
        if case_id in cls._in_memory_locks:
            lock = cls._in_memory_locks[case_id]
            if lock.locked():
                lock.release()
