#!/usr/bin/env python3
"""
Script pour initialiser la base de données PostgreSQL
pour la plateforme QA Sécurité Bancaire
"""

import os
import sys
import asyncio
from pathlib import Path

# Ajouter le backend au path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import asyncpg
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable not set")

async def init_database():
    """Initialise la base de données avec le schéma SQL"""
    
    print("Connecting to PostgreSQL...")
    conn = await asyncpg.connect(DATABASE_URL)
    
    try:
        # Lire le fichier SQL
        sql_file = Path(__file__).parent / "01-init-db.sql"
        if not sql_file.exists():
            raise FileNotFoundError(f"SQL file not found: {sql_file}")
        
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_script = f.read()
        
        print(f"Executing SQL script: {sql_file}")
        await conn.execute(sql_script)
        
        print("✓ Database schema initialized successfully!")
        
        # Vérifier les tables créées
        tables = await conn.fetch("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public'
            ORDER BY table_name
        """)
        
        print("\nTables created:")
        for table in tables:
            print(f"  - {table['table_name']}")
        
    finally:
        await conn.close()

if __name__ == "__main__":
    asyncio.run(init_database())
