#!/usr/bin/env python3
"""
Telegram bot launcher for AI Bill Generator
"""

import asyncio
import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.bot import main

if __name__ == "__main__":
    asyncio.run(main()) 