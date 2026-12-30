import os

class MemoryStore:
    def __init__(self):
        self.tables = {}
    def upsert(self, table, key, row):
        self.tables.setdefault(table, {})[row[key]] = row
    def all(self, table):
        return list(self.tables.get(table, {}).values())

class SupabaseStore:
    def __init__(self, url, key):
        from supabase import create_client
        self.db = create_client(url, key)
    def upsert(self, table, key, row):
        self.db.table(table).upsert(row, on_conflict=key).execute()
    def all(self, table):
        return self.db.table(table).select("*").execute().data

def get_store():
    url, key = os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_SERVICE_KEY")
    return SupabaseStore(url, key) if url and key else MemoryStore()
